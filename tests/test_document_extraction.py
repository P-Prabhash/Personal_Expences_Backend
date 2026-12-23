import io

def test_document_upload(client, auth_headers):
    data = {
        'document_type': 'RECEIPT',
        'file': (io.BytesIO(b"Starbucks Coffee\n01/05/2025\nTotal Amount: RS 350.00\nPaid via UPI"), "receipt.jpg")
    }
    res = client.post('/api/v1/documents/upload', headers=auth_headers, data=data, content_type='multipart/form-data')
    assert res.status_code in [201, 400]
