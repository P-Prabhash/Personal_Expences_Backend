import os
from flask import current_app
from extensions import db
from models.document import Document
from models.extracted_transaction import ExtractedTransaction
from models.transaction import Transaction
from repositories.document_repository import DocumentRepository
from services.pdf_extraction_service import PDFExtractionService
from services.receipt_ocr_service import ReceiptOCRService
from services.nlp_extraction_service import NLPExtractionService
from services.duplicate_detection_service import DuplicateDetectionService
from services.classification_service import ClassificationService
from services.transaction_service import TransactionService
from services.synchronization_service import SynchronizationService
from utils.file_utils import allowed_file, generate_safe_filename, compute_file_hash
from utils.logger import logger

class DocumentService:
    @staticmethod
    def process_uploaded_document(file_obj, user_id: int, document_type: str = 'RECEIPT'):
        if not file_obj or not allowed_file(file_obj.filename):
            return None, "Invalid file format. Allowed formats: PDF, PNG, JPG, JPEG."

        orig_filename = file_obj.filename
        stored_filename = generate_safe_filename(orig_filename, user_id)

        ext = orig_filename.rsplit('.', 1)[1].lower()
        if ext == 'pdf':
            folder = current_app.config['BANK_STATEMENTS_FOLDER'] if document_type == 'BANK_STATEMENT' else current_app.config['TRANSACTION_PDFS_FOLDER']
        else:
            folder = current_app.config['RECEIPTS_FOLDER']

        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        file_path = os.path.join(folder, stored_filename)
        file_obj.save(file_path)

        file_size = os.path.getsize(file_path)
        file_hash = compute_file_hash(file_path)

        # Duplicate document check
        if DuplicateDetectionService.is_duplicate_document(user_id, file_hash):
            os.remove(file_path)
            return None, "Duplicate document upload detected. This document has already been processed."

        doc = Document(
            user_id=user_id,
            original_filename=orig_filename,
            stored_filename=stored_filename,
            document_type=document_type,
            file_hash=file_hash,
            file_size=file_size,
            processing_status='PROCESSING'
        )
        db.session.add(doc)
        db.session.commit()

        try:
            if ext == 'pdf':
                raw_text = PDFExtractionService.extract_text_from_pdf(file_path)
            else:
                raw_text = ReceiptOCRService.extract_text_from_image(file_path)

            if not raw_text or len(raw_text.strip()) < 5:
                doc.processing_status = 'FAILED'
                doc.error_message = "Could not extract legible text from document."
                db.session.commit()
                return doc.to_dict(), "No legible financial text could be extracted from document."

            extracted_items = NLPExtractionService.extract_financial_entities(raw_text)
            if not extracted_items:
                doc.processing_status = 'FAILED'
                doc.error_message = "No financial transaction patterns found in document."
                db.session.commit()
                return doc.to_dict(), "No financial transactions found in document text."

            extracted_records = []
            for item in extracted_items:
                cat, conf = ClassificationService.predict_category(item['merchant_name'], item['description'])

                is_dup = DuplicateDetectionService.check_duplicate_transaction(
                    user_id=user_id,
                    amount=item['amount'],
                    transaction_date=item['transaction_date'],
                    merchant_name=item['merchant_name']
                )

                ext_tx = ExtractedTransaction(
                    document_id=doc.id,
                    transaction_date=item['transaction_date'],
                    merchant_name=item['merchant_name'],
                    description=item['description'],
                    amount=item['amount'],
                    transaction_type=item['transaction_type'],
                    payment_mode=item['payment_mode'],
                    predicted_category_id=cat.id if cat else None,
                    confidence_score=conf,
                    duplicate_status=is_dup,
                    confirmation_status='PENDING'
                )
                db.session.add(ext_tx)
                extracted_records.append(ext_tx)

            doc.processing_status = 'COMPLETED'
            db.session.commit()

            SynchronizationService.notify_document_processed(user_id, doc.to_dict())

            return {
                "document": doc.to_dict(),
                "extracted_count": len(extracted_records),
                "extracted_transactions": [et.to_dict() for et in extracted_records]
            }, None

        except Exception as e:
            logger.error(f"Document processing failed: {str(e)}", exc_info=True)
            doc.processing_status = 'FAILED'
            doc.error_message = str(e)
            db.session.commit()
            return doc.to_dict(), f"Document processing error: {str(e)}"

    @staticmethod
    def confirm_extracted_transactions(document_id: int, user_id: int, confirmed_ids: list):
        doc = DocumentRepository.get_by_id(document_id, user_id)
        if not doc:
            return None, "Document not found."

        extracted_list = ExtractedTransaction.query.filter(
            ExtractedTransaction.document_id == document_id,
            ExtractedTransaction.id.in_(confirmed_ids)
        ).all()

        if not extracted_list:
            return None, "No valid pending extracted transactions found for confirmation."

        imported_count = 0
        skipped_count = 0
        failed_count = 0
        created_txns = []

        for ext_tx in extracted_list:
            if ext_tx.confirmation_status == 'CONFIRMED':
                skipped_count += 1
                continue

            try:
                is_dup = DuplicateDetectionService.check_duplicate_transaction(
                    user_id=user_id,
                    amount=ext_tx.amount,
                    transaction_date=ext_tx.transaction_date,
                    merchant_name=ext_tx.merchant_name
                )
                if is_dup:
                    skipped_count += 1
                    ext_tx.confirmation_status = 'SKIPPED'
                    continue

                txn_dict, err = TransactionService.create_transaction(
                    user_id=user_id,
                    transaction_type=ext_tx.transaction_type,
                    amount=float(ext_tx.amount),
                    category_id=ext_tx.predicted_category_id,
                    merchant_name=ext_tx.merchant_name,
                    description=ext_tx.description,
                    transaction_date_str=ext_tx.transaction_date.strftime('%Y-%m-%d') if ext_tx.transaction_date else None,
                    payment_mode=ext_tx.payment_mode,
                    entry_source=doc.document_type,
                    document_id=doc.id
                )
                if txn_dict:
                    ext_tx.confirmation_status = 'CONFIRMED'
                    imported_count += 1
                    created_txns.append(txn_dict)
                else:
                    failed_count += 1
            except Exception as e:
                logger.error(f"Failed to import extracted transaction {ext_tx.id}: {str(e)}")
                failed_count += 1

        doc.processing_status = 'CONFIRMED'
        db.session.commit()

        SynchronizationService.notify_dashboard_updated(user_id)
        SynchronizationService.notify_transaction_created(user_id, created_txns)

        return {
            "document_id": document_id,
            "imported_count": imported_count,
            "skipped_count": skipped_count,
            "failed_count": failed_count,
            "created_transactions": created_txns
        }, None

    @staticmethod
    def delete_document(document_id: int, user_id: int):
        doc = DocumentRepository.get_by_id(document_id, user_id)
        if not doc:
            return None, "Document not found."

        DocumentRepository.delete(doc)
        return True, None
