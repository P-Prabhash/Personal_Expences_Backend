from marshmallow import Schema, fields, validate

class RegisterSchema(Schema):
    full_name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6))
    currency = fields.String(required=False, validate=validate.Length(min=3, max=10), dump_default='INR')

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)

class ProfileUpdateSchema(Schema):
    full_name = fields.String(required=False, validate=validate.Length(min=2, max=100))
    currency = fields.String(required=False, validate=validate.Length(min=3, max=10))

class ChangePasswordSchema(Schema):
    current_password = fields.String(required=True)
    new_password = fields.String(required=True, validate=validate.Length(min=6))
