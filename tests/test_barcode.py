def test_barcode_lookup_and_expense(client, auth_headers):
    # Validate lookup
    res = client.post('/api/v1/barcode/validate', headers=auth_headers, json={
        "barcode": "8901030386014"
    })
    assert res.status_code == 200
    assert res.get_json()['data']['found'] is True

    # Add Barcode Expense
    res_exp = client.post('/api/v1/barcode/add-expense', headers=auth_headers, json={
        "barcode": "8901030386014",
        "purchase_price": 50.0,
        "quantity": 2
    })
    assert res_exp.status_code == 201
    assert res_exp.get_json()['data']['amount'] == 100.0
