from datetime import timedelta, datetime
from decimal import Decimal as D
from flask_jwt_extended import create_access_token
from services.financial_math import score, change, patterns, anomalies
from utils.date_utils import get_current_time
from models.user import User
from models.transaction import Transaction
from models.category import Category
from models.budget import Budget
from extensions import db

ROOT = '/api/v1/'


def test_math():
    assert score(0, 0, [], [], 0, 0)['score'] is None
    assert score(D(100), D(80), [D(1)], [D(30)]*3, D(25), D(25))['score'] == 100
    assert change(D(10), D(0)) is None
    today = get_current_time().date()
    charges = [(today-timedelta(days=i*7), D(12)) for i in range(5, -1, -1)]
    assert patterns({'Shop': charges})[0]['subscription']
    assert anomalies({'Food': charges + [(today, D(100))]})[0]['baseline'] == 12


def test_planning(client, auth_headers):
    def call(method, url, payload=None, status=200, headers=auth_headers):
        result = client.open(ROOT+url, method=method, headers=headers, json=payload)
        assert result.status_code == status, result.get_json()
        return result.get_json().get('data')

    assert client.get(ROOT+'financial-health').status_code == 401
    assert call('GET', 'financial-health')['score'] is None
    user = User.query.filter_by(email='testuser@example.com').one()
    other = User(full_name='Other', email='other@example.com', password_hash='disabled')
    db.session.add(other)
    db.session.commit()
    outsider = {'Authorization': 'Bearer '+create_access_token(identity=str(other.id))}
    goal = dict(name='Buffer', category='Emergency Fund', target='100.00', monthly='30',
                initial='10.05', start='2025-01-01', deadline='2030-01-01', priority='High')
    item = call('POST', 'savings-goals', goal)
    path = 'savings-goals/'+str(item['id'])
    assert item['months'] == 3
    payment = dict(amount='9.95', request_id='payment-request-123')
    for _ in range(2):
        assert call('POST', path+'/contributions', payment)['saved'] == '20.00'
    assert len(call('GET', path+'/contributions')['items']) == 2
    call('POST', path+'/contributions', dict(amount='81', request_id='payment-request-456'), 422)
    call('GET', path+'/contributions', status=404, headers=outsider)
    call('PUT', path, goal, 404, outsider)
    call('DELETE', path, status=404, headers=outsider)
    assert call('PUT', path, dict(goal, target='120'))['remaining'] == '100.00'
    assert Transaction.query.filter_by(user_id=user.id).count() == 0
    now = get_current_time()
    cat = Category.query.filter_by(transaction_type='EXPENSE').first()
    db.session.add(Transaction(user_id=user.id, category_id=cat.id, transaction_type='EXPENSE',
                               amount=D('25.50'), transaction_date=now.replace(tzinfo=None)))
    db.session.commit()
    assert call('GET', 'spending-insights')['total'] == '25.50'
    assert call('GET', 'spending-insights', headers=outsider)['total'] == '0.00'
    for path2 in ['financial-health/history', 'spending-insights/recurring', 'spending-insights/anomalies']:
        call('GET', path2)
    assert '25.50' in call('POST', 'assistant/query', {'message':'How much did I spend?'})['assistant_response']
    call('DELETE', path)
    assert call('GET', 'savings-goals')['items'] == []


def test_finance_results(client, auth_headers):
    from services.financial_math import shift
    from models.savings import Goal, Contribution
    uid = User.query.filter_by(email='testuser@example.com').one().id
    now = get_current_time().date()
    food = Category.query.filter_by(name='Food').one()
    for i in range(4):
        db.session.add(Transaction(user_id=uid, category_id=food.id, transaction_type='EXPENSE',
            amount=D('200.00'), transaction_date=datetime.combine(shift(now.replace(day=1), -i), datetime.min.time())))
    db.session.add(Transaction(user_id=uid, transaction_type='INCOME', amount=D('1000'),
        transaction_date=datetime.combine(now, datetime.min.time())))
    db.session.add(Budget(user_id=uid, category_id=food.id, month=now.month, year=now.year, budget_amount=D('500')))
    db.session.add(Goal(user_id=uid, name='Emergency', category='Emergency Fund', target=D(100),
        monthly=D(10), start=now, deadline=shift(now, 12), priority='High',
        contributions=[Contribution(amount=D(50), request_id='initial')]))
    db.session.commit()
    for question, intent in [('What if I reduce food expenses by 15%?', 'SCENARIO'),
                             ('Which category consumes most of my income?', 'CATEGORY'),
                             ('Compare this month and last month', 'COMPARISON'),
                             ('What are my monthly savings?', 'SAVINGS'),
                             ('When can I reach my goal?', 'GOAL_ESTIMATE'),
                             ('How much budget is remaining?', 'BUDGET')]:
        result = client.post(ROOT+'assistant/query', json={'message':question}, headers=auth_headers).get_json()['data']
        assert result['detected_intent'] == intent
        if intent == 'COMPARISON':
            assert len(result['bars']) == 2
    result = client.get(ROOT+'financial-health', headers=auth_headers).get_json()['data']
    assert result['score'] == 90
    assert result['history'][-1]['score'] == 90
    assert len(result['factors']) == 4
    for period in ('week','month','last','three','six'):
        assert client.get(ROOT+'spending-insights?period='+period, headers=auth_headers).status_code == 200
    assert client.get(ROOT+'spending-insights?period=custom&start=bad', headers=auth_headers).status_code == 422


def test_commit_notifications(app, client, auth_headers):
    from extensions import socketio
    from services.synchronization_service import SynchronizationService
    from importlib import import_module
    migration = import_module('database.migrations.001_savings')
    migration.upgrade()
    migration.upgrade()
    other = User(full_name='Visitor', email='visitor@example.com', password_hash='disabled')
    db.session.add(other)
    db.session.commit()
    owner = socketio.test_client(app, auth={'token': auth_headers['Authorization']})
    visitor = socketio.test_client(app, auth={'token': create_access_token(identity=str(other.id))})
    assert owner.is_connected() and visitor.is_connected()
    owner.get_received()
    visitor.get_received()
    plan = dict(name='Holiday', category='Travel', target='1000.00', monthly='50',
                start='2026-01-01', deadline='2030-01-01', priority='Medium')
    result = client.post(ROOT+'savings-goals', headers=auth_headers, json=plan)
    assert result.status_code == 200
    assert [event['name'] for event in owner.get_received()] == ['savings_updated']
    assert visitor.get_received() == []
    result = client.post(ROOT+'savings-goals', headers=auth_headers, json=dict(plan, target='-1'))
    assert result.status_code == 422
    assert owner.get_received() == []
    uid = User.query.filter_by(email='testuser@example.com').one().id
    SynchronizationService.notify_transaction_change(uid, 'delete', {})
    assert 'transaction_deleted' in [event['name'] for event in owner.get_received()]
    assert visitor.get_received() == []
    owner.disconnect()
    visitor.disconnect()


def test_browser_preflight(client):
    for path, method in [('financial-health', 'GET'), ('financial-health/history', 'GET'),
                         ('savings-goals', 'POST'), ('savings-goals/1', 'PUT'),
                         ('savings-goals/1', 'DELETE'), ('savings-goals/1/contributions', 'POST'),
                         ('spending-insights', 'GET'), ('spending-insights/recurring', 'GET'),
                         ('spending-insights/anomalies', 'GET'), ('assistant/query', 'POST')]:
        result = client.options(ROOT+path, headers={'Origin': 'http://localhost:8080',
            'Access-Control-Request-Method': method, 'Access-Control-Request-Headers':'authorization,content-type'})
        assert result.status_code == 200
        assert method in result.headers['Allow']
        assert client.open(ROOT+path, method=method).status_code == 401
