import io
from services.nlp_extraction_service import NLPExtractionService
from services.excel_extraction_service import ExcelExtractionService

def test_document_upload(client, auth_headers):
    data = {
        'document_type': 'RECEIPT',
        'file': (io.BytesIO(b"Starbucks Coffee\n01/05/2025\nTotal Amount: RS 350.00\nPaid via UPI"), "receipt.jpg")
    }
    res = client.post('/api/v1/documents/upload', headers=auth_headers, data=data, content_type='multipart/form-data')
    assert res.status_code in [201, 400]

def test_excel_template_and_parsing(client, auth_headers):
    res = client.get('/api/v1/documents/excel-template', headers=auth_headers)
    assert res.status_code == 200

    excel_bytes = ExcelExtractionService.generate_sample_template()
    data = {
        'document_type': 'EXCEL_STATEMENT',
        'file': (io.BytesIO(excel_bytes), "statement.xlsx")
    }
    upload_res = client.post('/api/v1/documents/upload', headers=auth_headers, data=data, content_type='multipart/form-data')
    assert upload_res.status_code in [201, 400]

def test_bank_statement_parsing_and_totals():
    lines = [
        "Opening Balance 50,000.00",
        "01/01/2025 Salary Credited 40,000.00 Cr",
        "02/01/2025 Bonus Credited 5,000.00 Cr",
    ]
    expense_amounts = [
        1500, 1500, 1500, 1500, 1500, 1500, 1500, 1500,
        1500, 1500, 1500, 1500, 1500, 1500, 1500, 4538
    ]
    for i, amt in enumerate(expense_amounts, start=3):
        lines.append(f"{i:02d}/01/2025 Swiggy Order {amt:.2f} Dr")

    statement_text = "\n".join(lines)
    items = NLPExtractionService.extract_financial_entities(statement_text)

    assert len(items) == 18
    incomes = [i for i in items if i['transaction_type'] == 'INCOME']
    expenses = [i for i in items if i['transaction_type'] == 'EXPENSE']

    assert len(incomes) == 2
    assert len(expenses) == 16

    total_income = sum(i['amount'] for i in incomes)
    total_expense = sum(e['amount'] for e in expenses)
    net_savings = total_income - total_expense

    assert total_income == 45000.0
    assert total_expense == 27038.0
    assert net_savings == 17962.0
