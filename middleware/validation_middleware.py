from functools import wraps
from flask import request
from marshmallow import ValidationError
from utils.response_utils import error_response

def validate_schema(schema_class):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            schema = schema_class()
            json_data = request.get_json(silent=True)
            if json_data is None:
                json_data = {}
            try:
                validated_data = schema.load(json_data)
                request.validated_data = validated_data
            except ValidationError as err:
                return error_response(
                    message="Validation failed",
                    errors=err.messages,
                    status_code=422
                )
            return fn(*args, **kwargs)
        return wrapper
    return decorator
