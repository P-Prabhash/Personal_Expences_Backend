import io
from flask import request, send_file
from flask_jwt_extended import get_jwt_identity
from repositories.document_repository import DocumentRepository
from services.document_service import DocumentService
from services.excel_extraction_service import ExcelExtractionService
from utils.response_utils import success_response, error_response

class DocumentController:
    @staticmethod
    def download_excel_template():
        template_bytes = ExcelExtractionService.generate_sample_template()
        return send_file(
            io.BytesIO(template_bytes),
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='sample_statement_template.xlsx'
        )

    @staticmethod
    def upload_document():
        user_id = int(get_jwt_identity())
        if 'file' not in request.files:
            return error_response(message="No file uploaded", status_code=400)

        file_obj = request.files['file']
        doc_type = request.form.get('document_type', 'EXCEL_STATEMENT')

        result, err = DocumentService.process_uploaded_document(file_obj, user_id, doc_type)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Document processed successfully", status_code=201)

    @staticmethod
    def scan_receipt():
        user_id = int(get_jwt_identity())
        if 'file' not in request.files:
            return error_response(message="No receipt image uploaded", status_code=400)
        file_obj = request.files['file']
        result, err = DocumentService.process_uploaded_document(file_obj, user_id, 'RECEIPT')
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Receipt scanned successfully", status_code=201)

    @staticmethod
    def get_user_documents():
        user_id = int(get_jwt_identity())
        from models.document import Document
        user_docs = Document.query.filter_by(user_id=user_id).order_by(Document.created_at.desc()).all()
        return success_response(data=[d.to_dict() for d in user_docs], status_code=200)

    @staticmethod
    def get_document_status(id: int):
        user_id = int(get_jwt_identity())
        doc = DocumentRepository.get_by_id(id, user_id)
        if not doc:
            return error_response(message="Document not found", status_code=404)
        return success_response(data=doc.to_dict(), status_code=200)

    @staticmethod
    def get_extracted_data(id: int):
        user_id = int(get_jwt_identity())
        doc = DocumentRepository.get_by_id(id, user_id)
        if not doc:
            return error_response(message="Document not found", status_code=404)
        extracted = DocumentRepository.get_extracted_transactions(id)
        return success_response(data={
            "document": doc.to_dict(),
            "extracted_transactions": [et.to_dict() for et in extracted]
        }, status_code=200)

    @staticmethod
    def confirm_document(id: int):
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = DocumentService.confirm_extracted_transactions(id, user_id, data['confirmed_transaction_ids'])
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Extracted transactions confirmed successfully", status_code=200)

    @staticmethod
    def delete_document(id: int):
        user_id = int(get_jwt_identity())
        success, err = DocumentService.delete_document(id, user_id)
        if err:
            return error_response(message=err, status_code=404)
        return success_response(message="Document deleted successfully", status_code=200)
