def test_analytics_endpoints(client, auth_headers):
    res = client.get('/api/v1/analytics/income-expense', headers=auth_headers)
    assert res.status_code == 200
    assert len(res.get_json()['data']) > 0
