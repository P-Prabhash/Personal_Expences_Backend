def test_budget_creation_and_utilization(client, auth_headers):
    # Create Budget
    res = client.post('/api/v1/budgets', headers=auth_headers, json={
        "category_id": 1,
        "month": 5,
        "year": 2025,
        "budget_amount": 5000.0,
        "alert_threshold": 80.0
    })
    assert res.status_code == 201

    # Utilization
    res_util = client.get('/api/v1/budgets/utilization?month=5&year=2025', headers=auth_headers)
    assert res_util.status_code == 200
