import os

from flask import current_app
from extensions import db

from models.document import Document
from models.extracted_transaction import ExtractedTransaction
from models.category import Category

from repositories.document_repository import DocumentRepository

from services.pdf_extraction_service import PDFExtractionService
from services.receipt_ocr_service import ReceiptOCRService
from services.nlp_extraction_service import NLPExtractionService
from services.excel_extraction_service import ExcelExtractionService
from services.duplicate_detection_service import DuplicateDetectionService
from services.classification_service import ClassificationService
from services.transaction_service import TransactionService
from services.synchronization_service import SynchronizationService

from utils.file_utils import (
    allowed_file,
    generate_safe_filename,
    compute_file_hash
)

from utils.logger import logger


class DocumentService:

    @staticmethod
    def process_uploaded_document(
        file_obj,
        user_id: int,
        document_type: str = 'EXCEL_STATEMENT'
    ):

        # Validate file
        if not file_obj or not allowed_file(file_obj.filename):
            return None, (
                "Invalid file format. "
                "Allowed formats: XLSX, PDF, PNG, JPG, JPEG."
            )

        orig_filename = file_obj.filename

        stored_filename = generate_safe_filename(
            orig_filename,
            user_id
        )

        ext = orig_filename.rsplit('.', 1)[1].lower()

        # Select storage folder
        if ext in ['xlsx', 'xls']:

            document_type = 'EXCEL_STATEMENT'

            folder = current_app.config.get(
                'BANK_STATEMENTS_FOLDER',
                'storage/bank_statements'
            )

        elif ext == 'pdf':

            folder = current_app.config.get(
                'BANK_STATEMENTS_FOLDER',
                'storage/bank_statements'
            )

        else:

            document_type = 'RECEIPT'

            folder = current_app.config.get(
                'RECEIPTS_FOLDER',
                'storage/receipts'
            )

        os.makedirs(folder, exist_ok=True)

        file_path = os.path.join(
            folder,
            stored_filename
        )

        file_obj.save(file_path)

        file_size = os.path.getsize(file_path)
        file_hash = compute_file_hash(file_path)

        # Prevent duplicate document uploads
        if DuplicateDetectionService.is_duplicate_document(
            user_id,
            file_hash
        ):
            os.remove(file_path)

            return None, (
                "Duplicate document upload detected. "
                "This document has already been processed."
            )

        # Create document record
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

        document_id = doc.id

        try:

            extracted_items = []

            # Excel extraction
            if ext in ['xlsx', 'xls']:

                extracted_items, err = (
                    ExcelExtractionService
                    .extract_transactions_from_excel(file_path)
                )

                if err:

                    doc.processing_status = 'FAILED'
                    doc.error_message = err

                    db.session.commit()

                    return doc.to_dict(), err

            # PDF extraction
            elif ext == 'pdf':

                raw_text = (
                    PDFExtractionService
                    .extract_text_from_pdf(file_path)
                )

                if raw_text and len(raw_text.strip()) > 5:

                    extracted_items = (
                        NLPExtractionService
                        .extract_financial_entities(raw_text)
                    )

            # Receipt image OCR
            else:

                raw_text = (
                    ReceiptOCRService
                    .extract_text_from_image(file_path)
                )

                if raw_text and len(raw_text.strip()) > 5:

                    extracted_items = (
                        NLPExtractionService
                        .extract_financial_entities(raw_text)
                    )

            # Validate extracted records
            if not extracted_items:

                doc.processing_status = 'FAILED'

                doc.error_message = (
                    "No financial transaction patterns "
                    "found in document."
                )

                db.session.commit()

                return (
                    doc.to_dict(),
                    "No financial transactions found in document."
                )

            extracted_records = []

            # Process extracted transactions
            for item in extracted_items:

                cat_id = None
                conf = 0.95

                transaction_type = str(
                    item['transaction_type']
                ).strip().upper()

                # Correct category mapping
                category_name = str(
                    item.get('category_name') or ''
                ).strip()

                if category_name:

                    cat = Category.query.filter_by(
                        name=category_name,
                        transaction_type=transaction_type
                    ).first()

                    if cat:
                        cat_id = cat.id

                # Automatic category classification
                if cat_id is None:

                    cat, conf = (
                        ClassificationService.predict_category(
                            item['merchant_name'],
                            item['description']
                        )
                    )

                    cat_id = cat.id if cat else None

                # Check duplicate transactions
                is_dup = (
                    DuplicateDetectionService
                    .check_duplicate_transaction(
                        user_id=user_id,
                        amount=item['amount'],
                        transaction_date=item['transaction_date'],
                        merchant_name=item['merchant_name']
                    )
                )

                # Create extracted transaction
                ext_tx = ExtractedTransaction(
                    document_id=doc.id,
                    transaction_date=item['transaction_date'],
                    merchant_name=item['merchant_name'],
                    description=item['description'],
                    amount=item['amount'],
                    transaction_type=transaction_type,
                    payment_mode=item['payment_mode'],
                    predicted_category_id=cat_id,
                    confidence_score=conf,
                    duplicate_status=is_dup,
                    confirmation_status='PENDING'
                )

                db.session.add(ext_tx)
                extracted_records.append(ext_tx)

            # Complete extraction
            doc.processing_status = 'COMPLETED'

            db.session.commit()

            # Notify frontend
            SynchronizationService.notify_document_processed(
                user_id,
                doc.to_dict()
            )

            return {
                "document": doc.to_dict(),

                "extracted_count": len(
                    extracted_records
                ),

                "extracted_transactions": [
                    transaction.to_dict()
                    for transaction in extracted_records
                ]
            }, None

        except Exception as e:

            # Roll back incomplete extracted records
            db.session.rollback()

            logger.error(
                f"Document processing failed: {str(e)}",
                exc_info=True
            )

            failed_doc = db.session.get(
                Document,
                document_id
            )

            if failed_doc:

                failed_doc.processing_status = 'FAILED'
                failed_doc.error_message = str(e)

                db.session.commit()

                return (
                    failed_doc.to_dict(),
                    f"Document processing error: {str(e)}"
                )

            return None, f"Document processing error: {str(e)}"

    @staticmethod
    def confirm_extracted_transactions(
        document_id: int,
        user_id: int,
        confirmed_ids: list
    ):

        # Verify document ownership
        doc = DocumentRepository.get_by_id(
            document_id,
            user_id
        )

        if not doc:
            return None, "Document not found."

        if not confirmed_ids:
            return None, "No transactions selected."

        # Retrieve selected extracted transactions
        extracted_list = ExtractedTransaction.query.filter(
            ExtractedTransaction.document_id == document_id,

            ExtractedTransaction.id.in_(
                confirmed_ids
            )

        ).all()

        if not extracted_list:

            return None, (
                "No valid pending extracted transactions "
                "found for confirmation."
            )

        imported_count = 0
        skipped_count = 0
        failed_count = 0

        created_txns = []

        for ext_tx in extracted_list:

            # Ignore previously confirmed transactions
            if ext_tx.confirmation_status == 'CONFIRMED':

                skipped_count += 1

                continue

            try:

                # Check duplicate transaction
                is_dup = (
                    DuplicateDetectionService
                    .check_duplicate_transaction(
                        user_id=user_id,
                        amount=ext_tx.amount,
                        transaction_date=ext_tx.transaction_date,
                        merchant_name=ext_tx.merchant_name
                    )
                )

                if is_dup:

                    skipped_count += 1

                    ext_tx.confirmation_status = 'SKIPPED'

                    continue

                # Save transaction
                txn_dict, err = (
                    TransactionService.create_transaction(
                        user_id=user_id,

                        transaction_type=(
                            ext_tx.transaction_type
                        ),

                        amount=float(ext_tx.amount),

                        category_id=(
                            ext_tx.predicted_category_id
                        ),

                        merchant_name=ext_tx.merchant_name,

                        description=ext_tx.description,

                        transaction_date_str=(
                            ext_tx.transaction_date.strftime(
                                '%Y-%m-%d'
                            )
                            if ext_tx.transaction_date
                            else None
                        ),

                        payment_mode=ext_tx.payment_mode,

                        entry_source=doc.document_type,

                        document_id=doc.id
                    )
                )

                if txn_dict:

                    ext_tx.confirmation_status = 'CONFIRMED'

                    imported_count += 1

                    created_txns.append(txn_dict)

                else:

                    failed_count += 1

                    logger.error(
                        f"Transaction import failed: {err}"
                    )

            except Exception as e:

                logger.error(
                    f"Failed to import extracted transaction "
                    f"{ext_tx.id}: {str(e)}"
                )

                failed_count += 1

        # Mark document confirmed only if no imports failed
        if failed_count == 0:
            doc.processing_status = 'CONFIRMED'

        db.session.commit()

        # Refresh financial dashboard
        SynchronizationService.notify_dashboard_updated(
            user_id
        )

        if created_txns:

            SynchronizationService.notify_transaction_created(
                user_id,
                created_txns
            )

        return {

            "document_id": document_id,

            "imported_count": imported_count,

            "skipped_count": skipped_count,

            "failed_count": failed_count,

            "created_transactions": created_txns

        }, None

    @staticmethod
    def delete_document(
        document_id: int,
        user_id: int
    ):

        doc = DocumentRepository.get_by_id(
            document_id,
            user_id
        )

        if not doc:
            return None, "Document not found."

        DocumentRepository.delete(doc)

        return True, None