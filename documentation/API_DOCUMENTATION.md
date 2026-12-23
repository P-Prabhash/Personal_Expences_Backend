# REST API Documentation

Base URL: `http://localhost:5000/api/v1`

## Standard Response Format

### Success Response (HTTP 200 / 201)
```json
{
  "success": true,
  "message": "Operation successful",
  "data": {},
  "errors": null
}
```

### Error Response (HTTP 4xx / 5xx)
```json
{
  "success": false,
  "message": "Validation failed",
  "data": null,
  "errors": {
    "email": "Email address is already registered."
  }
}
```

## Endpoints

### 1. Authentication (`/auth`)
- `POST /auth/register` - Register a new user.
- `POST /auth/login` - User login; returns JWT access & refresh tokens.
- `POST /auth/refresh` - Refresh access token using refresh token.
- `POST /auth/logout` - Revoke JWT access token.
- `GET /auth/profile` - Fetch current user profile.
- `PUT /auth/profile` - Update profile details.
- `PUT /auth/change-password` - Change user password.

### 2. Transactions (`/transactions`)
- `GET /transactions` - Paginated transaction history with filters (date range, category, payment mode, search).
- `POST /transactions` - Create manual or scanned expense/income transaction.
- `GET /transactions/{id}` - Get transaction by ID.
- `PUT /transactions/{id}` - Update transaction details.
- `DELETE /transactions/{id}` - Delete transaction.
- `POST /transactions/classify` - Predict category for merchant/description.
- `GET /categories` - List all default expense and income categories.

### 3. Barcode and Products (`/barcode` & `/products`)
- `POST /barcode/validate` - Search product by barcode (User DB -> Shared DB -> Open Food Facts API).
- `GET /products/barcode/{code}` - Lookup product details.
- `POST /products` - Register a new product in user's catalogue.
- `GET /products` - List all registered user products.
- `PUT /products/{id}` - Update product information.
- `POST /barcode/add-expense` - Record expense directly from barcode scan with confirmed user price.

### 4. Documents (`/documents`)
- `POST /documents/upload` - Upload Bank Statement PDF or Transaction PDF.
- `POST /documents/scan-receipt` - Upload receipt image for OCR parsing.
- `GET /documents` - List uploaded documents.
- `GET /documents/{id}/status` - Get document processing status.
- `GET /documents/{id}/extracted-data` - View extracted transactions before confirmation.
- `POST /documents/{id}/confirm` - Confirm extracted transactions for database insertion.
- `DELETE /documents/{id}` - Delete document record.

### 5. Analytics (`/analytics`)
- `GET /analytics/summary` - Financial overview.
- `GET /analytics/income-expense` - Monthly income vs expense chart data.
- `GET /analytics/category-wise` - Category spending breakdown pie chart data.
- `GET /analytics/spending-trends` - Daily expense line chart data.
- `GET /analytics/savings` - Savings trend comparison.
- `GET /analytics/recurring-expenses` - Detect subscriptions and recurring bills.

### 6. Budgets (`/budgets`)
- `GET /budgets` - Get monthly budgets.
- `POST /budgets` - Set monthly/category budget amount and alert threshold.
- `PUT /budgets/{id}` - Update budget.
- `DELETE /budgets/{id}` - Delete budget.
- `GET /budgets/utilization` - Calculate budget spending vs limits.
- `GET /budgets/recommendations` - Adaptive spending reduction recommendations.

### 7. Predictions (`/predictions`)
- `GET /predictions/next-month` - Forecast next month expenses.
- `GET /predictions/category-wise` - Category-wise forecasted amounts.
- `GET /predictions/history` - Historical forecast records.
- `POST /predictions/generate` - Trigger new prediction calculation.

### 8. Chatbot (`/chatbot`)
- `POST /chatbot/message` - Natural language financial query assistance.
- `GET /chatbot/history` - Retrieve conversation history.
- `DELETE /chatbot/history` - Clear conversation history.

### 9. Reports & Notifications (`/reports` & `/notifications`)
- `GET /reports/monthly` - Monthly financial summary data.
- `GET /reports/download-pdf` - Download generated ReportLab PDF summary report.
- `GET /notifications` - Retrieve user notifications.
- `PUT /notifications/{id}/read` - Mark notification as read.
- `PUT /notifications/read-all` - Mark all notifications as read.
