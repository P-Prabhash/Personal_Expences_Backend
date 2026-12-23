# Constants for Transaction Types
TRANSACTION_TYPE_EXPENSE = 'EXPENSE'
TRANSACTION_TYPE_INCOME = 'INCOME'
TRANSACTION_TYPES = [TRANSACTION_TYPE_EXPENSE, TRANSACTION_TYPE_INCOME]

# Payment Modes
PAYMENT_MODE_CASH = 'CASH'
PAYMENT_MODE_UPI = 'UPI'
PAYMENT_MODE_CARD = 'CARD'
PAYMENT_MODE_NET_BANKING = 'NET_BANKING'
PAYMENT_MODE_OTHER = 'OTHER'
PAYMENT_MODES = [
    PAYMENT_MODE_CASH,
    PAYMENT_MODE_UPI,
    PAYMENT_MODE_CARD,
    PAYMENT_MODE_NET_BANKING,
    PAYMENT_MODE_OTHER
]

# Entry Sources
ENTRY_SOURCE_MANUAL = 'MANUAL'
ENTRY_SOURCE_BARCODE = 'BARCODE'
ENTRY_SOURCE_BANK_STATEMENT = 'BANK_STATEMENT'
ENTRY_SOURCE_TRANSACTION_PDF = 'TRANSACTION_PDF'
ENTRY_SOURCE_E_RECEIPT = 'E_RECEIPT'
ENTRY_SOURCE_RECEIPT_IMAGE = 'RECEIPT_IMAGE'
ENTRY_SOURCES = [
    ENTRY_SOURCE_MANUAL,
    ENTRY_SOURCE_BARCODE,
    ENTRY_SOURCE_BANK_STATEMENT,
    ENTRY_SOURCE_TRANSACTION_PDF,
    ENTRY_SOURCE_E_RECEIPT,
    ENTRY_SOURCE_RECEIPT_IMAGE
]

# Default Categories
DEFAULT_EXPENSE_CATEGORIES = [
    {'name': 'Food', 'icon': 'fastfood', 'color': '#FF5722'},
    {'name': 'Transportation', 'icon': 'directions_car', 'color': '#2196F3'},
    {'name': 'Education', 'icon': 'school', 'color': '#9C27B0'},
    {'name': 'Healthcare', 'icon': 'local_hospital', 'color': '#E91E63'},
    {'name': 'Shopping', 'icon': 'shopping_bag', 'color': '#FF9800'},
    {'name': 'Entertainment', 'icon': 'movie', 'color': '#3F51B5'},
    {'name': 'Utilities', 'icon': 'power', 'color': '#607D8B'},
]

DEFAULT_INCOME_CATEGORIES = [
    {'name': 'Salary', 'icon': 'account_balance_wallet', 'color': '#4CAF50'},
    {'name': 'Business', 'icon': 'store', 'color': '#009688'},
    {'name': 'Freelance', 'icon': 'work', 'color': '#00BCD4'},
    {'name': 'Other Income', 'icon': 'attach_money', 'color': '#8BC34A'},
]

# Document Status
DOCUMENT_STATUS_PENDING = 'PENDING'
DOCUMENT_STATUS_PROCESSING = 'PROCESSING'
DOCUMENT_STATUS_COMPLETED = 'COMPLETED'
DOCUMENT_STATUS_FAILED = 'FAILED'
DOCUMENT_STATUS_CONFIRMED = 'CONFIRMED'

# SocketIO Events
EVENT_TRANSACTION_CREATED = 'transaction_created'
EVENT_TRANSACTION_UPDATED = 'transaction_updated'
EVENT_TRANSACTION_DELETED = 'transaction_deleted'
EVENT_DASHBOARD_UPDATED = 'dashboard_updated'
EVENT_BUDGET_UPDATED = 'budget_updated'
EVENT_BUDGET_ALERT = 'budget_alert'
EVENT_DOCUMENT_PROCESSED = 'document_processed'
EVENT_PREDICTION_UPDATED = 'prediction_updated'
EVENT_NOTIFICATION_CREATED = 'notification_created'
