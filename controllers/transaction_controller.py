from flask import request
from flask_jwt_extended import get_jwt_identity
from repositories.transaction_repository import TransactionRepository
from models.category import Category
from services.transaction_service import TransactionService
from utils.response_utils import success_response, error_response
from utils.date_utils import parse_date

class TransactionController:
    @staticmethod
    def get_transactions():
        user_id = int(get_jwt_identity())
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        category_id = request.args.get('category_id', type=int)
        payment_mode = request.args.get('payment_mode')
        transaction_type = request.args.get('transaction_type')
        search_query = request.args.get('search')
        page = request.args.get('page', default=1, type=int)
        per_page = request.args.get('per_page', default=20, type=int)

        start_dt = parse_date(start_date_str) if start_date_str else None
        end_dt = parse_date(end_date_str) if end_date_str else None

        paginated = TransactionRepository.get_user_transactions(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
            category_id=category_id,
            payment_mode=payment_mode,
            transaction_type=transaction_type,
            search_query=search_query,
            page=page,
            per_page=per_page
        )

        return success_response(data={
            "transactions": [t.to_dict() for t in paginated.items],
            "total": paginated.total,
            "page": paginated.page,
            "pages": paginated.pages,
            "per_page": paginated.per_page
        }, status_code=200)

    @staticmethod
    def create_transaction():
        user_id = int(get_jwt_identity())
        data = request.validated_data
        result, err = TransactionService.create_transaction(
            user_id=user_id,
            transaction_type=data['transaction_type'],
            amount=data['amount'],
            category_id=data.get('category_id'),
            merchant_name=data.get('merchant_name'),
            description=data.get('description'),
            transaction_date_str=data.get('transaction_date'),
            payment_mode=data.get('payment_mode', 'CASH'),
            entry_source=data.get('entry_source', 'MANUAL'),
            document_id=data.get('document_id'),
            items_data=data.get('items')
        )
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Transaction created successfully", status_code=201)

    @staticmethod
    def get_transaction_by_id(id: int):
        user_id = int(get_jwt_identity())
        txn = TransactionRepository.get_by_id(id, user_id)
        if not txn:
            return error_response(message="Transaction not found", status_code=404)
        return success_response(data=txn.to_dict(), status_code=200)

    @staticmethod
    def update_transaction(id: int):
        user_id = int(get_jwt_identity())
        data = request.get_json() or {}
        result, err = TransactionService.update_transaction(id, user_id, data)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, message="Transaction updated successfully", status_code=200)

    @staticmethod
    def delete_transaction(id: int):
        user_id = int(get_jwt_identity())
        success, err = TransactionService.delete_transaction(id, user_id)
        if err:
            return error_response(message=err, status_code=404)
        return success_response(message="Transaction deleted successfully", status_code=200)

    @staticmethod
    def classify_transaction():
        data = request.get_json() or {}
        merchant = data.get('merchant_name', '')
        desc = data.get('description', '')
        result, err = TransactionService.classify_transaction_input(merchant, desc)
        if err:
            return error_response(message=err, status_code=400)
        return success_response(data=result, status_code=200)

    @staticmethod
    def get_categories():
        categories = Category.query.all()
        return success_response(data=[c.to_dict() for c in categories], status_code=200)
