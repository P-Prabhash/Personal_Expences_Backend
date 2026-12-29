from flask import Blueprint
from flask_jwt_extended import jwt_required
from controllers.document_controller import DocumentController
from middleware.validation_middleware import validate_schema
from schemas.document_schema import DocumentConfirmSchema

document_bp = Blueprint('document', __name__, url_prefix='/documents')

@document_bp.route('/excel-template', methods=['GET'])
@jwt_required()
def download_excel_template():
    return DocumentController.download_excel_template()

@document_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_document():
    return DocumentController.upload_document()

@document_bp.route('/scan-receipt', methods=['POST'])
@jwt_required()
def scan_receipt():
    return DocumentController.scan_receipt()

@document_bp.route('', methods=['GET'])
@jwt_required()
def get_user_documents():
    return DocumentController.get_user_documents()

@document_bp.route('/<int:id>/status', methods=['GET'])
@jwt_required()
def get_document_status(id):
    return DocumentController.get_document_status(id)

@document_bp.route('/<int:id>/extracted-data', methods=['GET'])
@jwt_required()
def get_extracted_data(id):
    return DocumentController.get_extracted_data(id)

@document_bp.route('/<int:id>/confirm', methods=['POST'])
@jwt_required()
@validate_schema(DocumentConfirmSchema)
def confirm_document(id):
    return DocumentController.confirm_document(id)

@document_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_document(id):
    return DocumentController.delete_document(id)
