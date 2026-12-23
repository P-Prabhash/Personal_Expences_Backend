def test_registration_and_login(client):
    # Register
    res = client.post('/api/v1/auth/register', json={
        "full_name": "New User",
        "email": "newuser@example.com",
        "password": "Password123",
        "currency": "INR"
    })
    assert res.status_code == 201
    assert res.get_json()['success'] is True

    # Duplicate registration
    res_dup = client.post('/api/v1/auth/register', json={
        "full_name": "New User",
        "email": "newuser@example.com",
        "password": "Password123"
    })
    assert res_dup.status_code == 409

    # Login
    res_login = client.post('/api/v1/auth/login', json={
        "email": "newuser@example.com",
        "password": "Password123"
    })
    assert res_login.status_code == 200
    assert 'access_token' in res_login.get_json()['data']
