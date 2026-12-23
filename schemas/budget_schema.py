from marshmallow import Schema, fields, validate

class BudgetSchema(Schema):
    id = fields.Integer(dump_only=True)
    category_id = fields.Integer(required=True)
    month = fields.Integer(required=True, validate=validate.Range(min=1, max=12))
    year = fields.Integer(required=True, validate=validate.Range(min=2020, max=2100))
    budget_amount = fields.Float(required=True, validate=validate.Range(min=0.01))
    alert_threshold = fields.Float(required=False, load_default=80.0, validate=validate.Range(min=1.0, max=100.0))
