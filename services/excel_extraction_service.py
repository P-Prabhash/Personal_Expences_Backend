import io
import pandas as pd
from openpyxl import Workbook
from utils.date_utils import parse_date
from utils.logger import logger

class ExcelExtractionService:
    @staticmethod
    def generate_sample_template() -> bytes:
        """Generates a downloadable sample Excel template for statement import."""
        data = {
            'date': ['2025-01-01', '2025-01-02', '2025-01-03', '2025-01-04'],
            'merchant': ['Salary Corp', 'Swiggy', 'Amazon', 'Electric Bill'],
            'category': ['Income', 'Food & Dining', 'Shopping', 'Utilities'],
            'payment_mode': ['NET_BANKING', 'UPI', 'CARD', 'NET_BANKING'],
            'type': ['INCOME', 'EXPENSE', 'EXPENSE', 'EXPENSE'],
            'amount': [50000.00, 450.05, 1299.00, 1500.00],
            'description': ['Monthly Salary', 'Lunch order', 'Online shopping', 'Electricity utility bill']
        }
        df = pd.DataFrame(data)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Transactions')
        output.seek(0)
        return output.getvalue()

    @staticmethod
    def extract_transactions_from_excel(file_path: str) -> tuple[list[dict], str | None]:
        """Extracts and validates transaction records from an uploaded .xlsx file."""
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            df.columns = [str(c).strip().lower() for c in df.columns]

            required_cols = ['date', 'merchant', 'amount', 'type']
            for col in required_cols:
                if col not in df.columns:
                    return [], f"Missing required column in Excel: '{col}'. Required columns: date, merchant, category, payment_mode, type, amount, description."

            transactions = []
            for idx, row in df.iterrows():
                try:
                    raw_date = row['date']
                    if pd.isna(raw_date):
                        continue
                    if isinstance(raw_date, pd.Timestamp):
                        txn_date = raw_date.to_pydatetime()
                    else:
                        txn_date = parse_date(str(raw_date))

                    merchant = str(row.get('merchant', 'Unknown Merchant')).strip()
                    if not merchant or merchant.lower() == 'nan':
                        merchant = 'Unknown Merchant'

                    amount_val = row.get('amount', 0)
                    if pd.isna(amount_val):
                        continue
                    amount = float(str(amount_val).replace(',', ''))
                    if amount <= 0:
                        continue

                    tx_type = str(row.get('type', 'EXPENSE')).strip().upper()
                    if tx_type not in ['INCOME', 'EXPENSE']:
                        tx_type = 'EXPENSE'

                    payment_mode = str(row.get('payment_mode', 'UPI')).strip().upper()
                    if not payment_mode or payment_mode.lower() == 'nan':
                        payment_mode = 'UPI'

                    description = str(row.get('description', merchant)).strip()
                    if not description or description.lower() == 'nan':
                        description = merchant

                    category_name = str(row.get('category', 'General')).strip()

                    transactions.append({
                        'transaction_date': txn_date,
                        'merchant_name': merchant,
                        'description': description,
                        'amount': amount,
                        'transaction_type': tx_type,
                        'payment_mode': payment_mode,
                        'category_name': category_name
                    })
                except Exception as row_err:
                    logger.warning(f"Skipping invalid Excel row {idx}: {str(row_err)}")
                    continue

            if not transactions:
                return [], "No valid transaction records found in the Excel file."

            return transactions, None
        except Exception as e:
            logger.error(f"Failed to parse Excel file {file_path}: {str(e)}", exc_info=True)
            return [], f"Excel parsing error: {str(e)}"
