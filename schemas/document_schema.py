from marshmallow import Schema, fields

class DocumentConfirmSchema(Schema):
    confirmed_transaction_ids = fields.List(fields.Integer(), required=True)

class SingleTransactionConfirmSchema(Schema):
    extracted_id = fields.Integer(required=True)
    transaction_date = fields.String(required=False)
    merchant_name = fields.String(required=False)
    description = fields.String(required=False)
    amount = fields.Float(required=True)
    transaction_type = fields.String(required=True)
    payment_mode = fields.String(required=False)
    category_id = fields.Integer(required=True)
