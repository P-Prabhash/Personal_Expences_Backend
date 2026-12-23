def test_chatbot_query(client, auth_headers):
    res = client.post('/api/v1/chatbot/message', headers=auth_headers, json={
        "message": "How much did I spend this month?"
    })
    assert res.status_code == 200
    assert 'assistant_response' in res.get_json()['data']
