import re
from datetime import datetime
from utils.date_utils import parse_date
from utils.logger import logger

class NLPExtractionService:
    @staticmethod
    def extract_financial_entities(raw_text: str) -> list[dict]:
        """Extracts structured financial transactions (date, merchant, amount, type, payment mode) from raw document text."""
        transactions = []
        if not raw_text:
            return transactions

        lines = raw_text.split('\n')

        # Regex Patterns
        date_pattern = r'\b(\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4}|\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4})\b'
        amount_pattern = r'(?:₹|Rs\.?|INR|\$)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})|[0-9]+(?:\.[0-9]{2}))'

        ignore_terms = [
            'opening balance', 'closing balance', 'running balance', 'available balance',
            'ledger balance', 'statement period', 'account statement', 'statement of account',
            'branch:', 'ifsc:', 'micr:', 'account no', 'customer id', 'page ', 'statement summary',
            'total withdrawals', 'total deposits', 'total debit', 'total credit', 'grand total',
            'date', 'description', 'particulars', 'ref no', 'cheque no', 'withdrawal', 'deposit',
            'debit', 'credit', 'balance'
        ]

        merchant_keywords = [
            'swiggy', 'zomato', 'uber', 'ola', 'amazon', 'flipkart', 'myntra', 'bescom', 'airtel', 'jio',
            'starbucks', 'kfc', 'mcdonalds', 'd-mart', 'reliancemart', 'apollo pharmacy', 'hpcl', 'bpcl',
            'salary', 'atm', 'upi', 'neft', 'rtgs', 'imps'
        ]

        payment_mode_keywords = {
            'UPI': ['upi', 'gpay', 'phonepe', 'paytm', 'bhim'],
            'CARD': ['card', 'visa', 'mastercard', 'pos', 'debit card', 'credit card'],
            'NET_BANKING': ['neft', 'rtgs', 'imps', 'net banking', 'transfer'],
            'CASH': ['cash', 'atm withdrawal']
        }

        for line in lines:
            line_clean = line.strip()
            if not line_clean or len(line_clean) < 4:
                continue

            line_lower = line_clean.lower()
            if any(term in line_lower for term in ignore_terms):
                if any(hdr in line_lower for hdr in ['opening balance', 'closing balance', 'running balance', 'available balance', 'total']):
                    continue
                if all(w in line_lower for w in ['date', 'amount']) or all(w in line_lower for w in ['particulars', 'balance']):
                    continue

            # Look for amounts
            amounts = re.findall(amount_pattern, line_clean, re.IGNORECASE)
            if not amounts:
                continue

            parsed_amounts = []
            for amt in amounts:
                try:
                    val = float(amt.replace(',', ''))
                    if 0.01 <= val <= 10000000.0:
                        parsed_amounts.append(val)
                except ValueError:
                    pass

            if not parsed_amounts:
                continue

            target_amount = parsed_amounts[0]

            # Date Extraction
            dates = re.findall(date_pattern, line_clean, re.IGNORECASE)
            txn_date = parse_date(dates[0]) if dates else datetime.utcnow()

            # Determine Income vs Expense (Debit vs Credit)
            tx_type = 'EXPENSE'
            if any(term in line_lower for term in ['credit', 'cr.', 'deposit', 'refund', 'received', 'salary', 'inflow', 'cashback']):
                tx_type = 'INCOME'
            elif any(term in line_lower for term in ['debit', 'dr.', 'withdrawal', 'paid', 'spent', 'pos', 'upi', 'atm', 'purchase']):
                tx_type = 'EXPENSE'

            # Merchant Extraction
            merchant = "Unknown Merchant"
            for kw in merchant_keywords:
                if kw in line_lower:
                    merchant = kw.title()
                    break

            if merchant == "Unknown Merchant":
                words = [w for w in line_clean.split() if w.isalpha() and len(w) > 3]
                if words:
                    merchant = " ".join(words[:2]).title()
                else:
                    merchant = "Bank Transaction"

            # Payment Mode
            payment_mode = 'OTHER'
            for p_mode, kws in payment_mode_keywords.items():
                if any(kw in line_lower for kw in kws):
                    payment_mode = p_mode
                    break

            transactions.append({
                'transaction_date': txn_date,
                'merchant_name': merchant,
                'description': line_clean[:200],
                'amount': target_amount,
                'transaction_type': tx_type,
                'payment_mode': payment_mode
            })

        return transactions
