from models.user import User
from models.transaction import Transaction
from extensions import db

def test_user_data_isolation(client, auth_headers, app):
    # Create transaction for User A via API
    res = client.post('/api/v1/transactions', headers=auth_headers, json={
        "transaction_type": "EXPENSE",
        "amount": 1000.0,
        "merchant_name": "Private Merchant"
    })
    txn_id = res.get_json()['data']['id']

    # Login as User B
    client.post('/api/v1/auth/register', json={
        "full_name": "User B",
        "email": "userb@example.com",
        "password": "Password123"
    })
    login_b = client.post('/api/v1/auth/login', json={
        "email": "userb@example.com",
        "password": "Password123"
    })
    token_b = login_b.get_json()['data']['access_token']
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User B tries to fetch User A's transaction
    res_get = client.get(f'/api/v1/transactions/{txn_id}', headers=headers_b)
    assert res_get.status_code == 404
