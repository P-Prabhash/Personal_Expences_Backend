from marshmallow import Schema, fields, validate

class ProductSchema(Schema):
    id = fields.Integer(dump_only=True)
    barcode = fields.String(required=True, validate=validate.Length(min=8, max=50))
    product_name = fields.String(required=True, validate=validate.Length(min=1, max=150))
    brand = fields.String(required=False, allow_none=True, validate=validate.Length(max=100))
    category_id = fields.Integer(required=False, allow_none=True)
    reference_price = fields.Float(required=False, allow_none=True, validate=validate.Range(min=0.0))
    data_source = fields.String(required=False, load_default='USER_REGISTERED')

class BarcodeValidateSchema(Schema):
    barcode = fields.String(required=True, validate=validate.Length(min=8, max=50))

class BarcodeExpenseSchema(Schema):
    barcode = fields.String(required=True, validate=validate.Length(min=8, max=50))
    purchase_price = fields.Float(required=True, validate=validate.Range(min=0.01))
    quantity = fields.Integer(required=False, load_default=1, validate=validate.Range(min=1))
    merchant_name = fields.String(required=False, allow_none=True)
    payment_mode = fields.String(required=False, load_default='CASH')
    transaction_date = fields.String(required=False)
