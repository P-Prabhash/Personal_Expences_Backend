from datetime import date, datetime
from decimal import Decimal
from flask import Blueprint, request, current_app, g
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload
from extensions import db, socketio
from models.savings import Goal
from models.user import User
from services import savings
from services.financial_analysis import health, insights
from services.chatbot_service import ChatbotService
from utils.response_utils import success_response, error_response

planner = Blueprint('planner', __name__)


@planner.before_request
@jwt_required()
def authenticate():
    # Flask handles CORS preflight before the browser sends credentials.
    if request.method == 'OPTIONS':
        return None
    g.uid = int(get_jwt_identity())
    account = db.session.get(User, g.uid)
    if not account or not account.is_active:
        return error_response('Account unavailable.', status_code=401)
    g.currency = account.currency


def encode(value):
    if isinstance(value, Decimal):
        return format(value, '.2f')
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [encode(x) for x in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    return value


def ok(data):
    return success_response(data=encode(dict(data, currency=g.currency)))


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError('A JSON object is required.')
    return data


@planner.errorhandler(ValueError)
def invalid(error):
    db.session.rollback()
    return error_response(str(error), status_code=422)


@planner.errorhandler(SQLAlchemyError)
def database_error(error):
    db.session.rollback()
    current_app.logger.error('Planner database error %s', type(error).__name__)
    return error_response('Database service unavailable.', status_code=503)


def commit():
    db.session.commit()
    try:
        socketio.emit('savings_updated', {}, room=f'user_{g.uid}')
    except Exception:
        current_app.logger.warning('Savings update notification unavailable.')


@planner.get('/financial-health')
def current_health():
    return ok(health(g.uid))


@planner.get('/financial-health/history')
def history():
    return ok({'history': health(g.uid)['history']})


@planner.route('/savings-goals', methods=['GET', 'POST'])
def goals():
    if request.method == 'GET':
        return ok(savings.summary(g.uid))
    goal = savings.create(g.uid, body())
    db.session.flush()
    result = savings.describe(goal)
    commit()
    return ok(result)


@planner.route('/savings-goals/<int:key>', methods=['PUT', 'DELETE'])
@planner.route('/savings-goals/<int:key>/contributions', methods=['GET', 'POST'])
def manage(key):
    query = Goal.query.filter_by(id=key, user_id=g.uid, archived_at=None)
    if request.method != 'GET':
        query = query.options(joinedload(Goal.contributions)).with_for_update().populate_existing()
    goal = query.one_or_none()
    if not goal:
        return error_response('Goal not found.', status_code=404)
    if request.method == 'GET':
        return ok(dict(items=[dict(date=c.created_at.isoformat()+'Z', amount=c.amount)
                              for c in reversed(goal.contributions)]))
    if request.method == 'DELETE':
        goal.archived_at = datetime.utcnow()
    elif request.method == 'PUT':
        savings.amend(goal, body())
    elif not savings.contribute(goal, body()):
        return ok(savings.describe(goal))
    result = savings.describe(goal)
    commit()
    return ok(result)


@planner.get('/spending-insights')
@planner.get('/spending-insights/<section>')
def spending(section=None):
    if section not in (None, 'recurring', 'anomalies'):
        return error_response('Unknown insight.', status_code=404)
    report = insights(g.uid, request.args)
    return ok({section: report[section]} if section else report)


@planner.post('/assistant/query')
def assistant():
    message = body().get('message')
    if not isinstance(message, str) or not 1 <= len(message.strip()) <= 600:
        raise ValueError('Please ask a question of up to 600 characters.')
    return ok(ChatbotService.process_message(g.uid, message.strip()))
