def test_transaction_crud(client, auth_headers):
    # Create Expense
    res = client.post('/api/v1/transactions', headers=auth_headers, json={
        "transaction_type": "EXPENSE",
        "amount": 250.0,
        "merchant_name": "Starbucks Coffee",
        "description": "Morning coffee",
        "payment_mode": "UPI"
    })
    assert res.status_code == 201
    txn_id = res.get_json()['data']['id']

    # Get List
    res_list = client.get('/api/v1/transactions', headers=auth_headers)
    assert res_list.status_code == 200
    assert len(res_list.get_json()['data']['transactions']) > 0

    # Delete
    res_del = client.delete(f'/api/v1/transactions/{txn_id}', headers=auth_headers)
    assert res_del.status_code == 200
