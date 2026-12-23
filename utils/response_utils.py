from flask import jsonify

def success_response(data=None, message="Operation successful", status_code=200):
    response = {
        "success": True,
        "message": message,
        "data": data,
        "errors": None
    }
    return jsonify(response), status_code

def error_response(message="An error occurred", errors=None, status_code=400):
    response = {
        "success": False,
        "message": message,
        "data": None,
        "errors": errors
    }
    return jsonify(response), status_code
