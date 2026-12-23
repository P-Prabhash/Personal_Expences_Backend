from marshmallow import Schema, fields, validate, validates, ValidationError
from utils.constants import TRANSACTION_TYPES, PAYMENT_MODES, ENTRY_SOURCES

class TransactionItemSchema(Schema):
    product_id = fields.Integer(required=False, allow_none=True)
    product_name = fields.String(required=True, validate=validate.Length(min=1, max=150))
    quantity = fields.Integer(required=False, load_default=1, validate=validate.Range(min=1))
    unit_price = fields.Float(required=True, validate=validate.Range(min=0.01))
    total_amount = fields.Float(required=False)

class TransactionSchema(Schema):
    id = fields.Integer(dump_only=True)
    category_id = fields.Integer(required=False, allow_none=True)
    transaction_type = fields.String(required=True, validate=validate.OneOf(TRANSACTION_TYPES))
    amount = fields.Float(required=True, validate=validate.Range(min=0.01))
    merchant_name = fields.String(required=False, allow_none=True, validate=validate.Length(max=150))
    description = fields.String(required=False, allow_none=True)
    transaction_date = fields.String(required=False)  # ISO or YYYY-MM-DD
    payment_mode = fields.String(required=False, load_default='CASH', validate=validate.OneOf(PAYMENT_MODES))
    entry_source = fields.String(required=False, load_default='MANUAL', validate=validate.OneOf(ENTRY_SOURCES))
    document_id = fields.Integer(required=False, allow_none=True)
    items = fields.List(fields.Nested(TransactionItemSchema), required=False)

class TransactionFilterSchema(Schema):
    start_date = fields.String(required=False)
    end_date = fields.String(required=False)
    category_id = fields.Integer(required=False)
    payment_mode = fields.String(required=False)
    transaction_type = fields.String(required=False)
    search = fields.String(required=False)
    page = fields.Integer(required=False, load_default=1)
    per_page = fields.Integer(required=False, load_default=20)
