# Database Schema Specification

Database Engine: MySQL 8.0+
ORM: Flask-SQLAlchemy

## Tables

### 1. `users`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `full_name` VARCHAR(100) NOT NULL
- `email` VARCHAR(120) UNIQUE NOT NULL INDEX
- `password_hash` VARCHAR(255) NOT NULL
- `currency` VARCHAR(10) DEFAULT 'INR'
- `is_active` BOOLEAN DEFAULT TRUE
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME NOT NULL

### 2. `categories`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `name` VARCHAR(50) UNIQUE NOT NULL
- `transaction_type` VARCHAR(20) NOT NULL (EXPENSE / INCOME)
- `icon` VARCHAR(50)
- `color` VARCHAR(20)
- `created_at` DATETIME NOT NULL

### 3. `transactions`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `category_id` INT FOREIGN KEY -> categories(id) ON DELETE SET NULL INDEX
- `transaction_type` VARCHAR(20) NOT NULL INDEX (EXPENSE / INCOME)
- `amount` DECIMAL(12,2) NOT NULL
- `merchant_name` VARCHAR(150) INDEX
- `description` TEXT
- `transaction_date` DATETIME NOT NULL INDEX
- `payment_mode` VARCHAR(50) DEFAULT 'CASH'
- `entry_source` VARCHAR(50) DEFAULT 'MANUAL'
- `document_id` INT FOREIGN KEY -> documents(id) ON DELETE SET NULL
- `classification_confidence` FLOAT
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME NOT NULL

### 4. `products`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `owner_user_id` INT FOREIGN KEY -> users(id) ON DELETE CASCADE NULL INDEX
- `barcode` VARCHAR(50) NOT NULL INDEX
- `product_name` VARCHAR(150) NOT NULL
- `brand` VARCHAR(100)
- `category_id` INT FOREIGN KEY -> categories(id) ON DELETE SET NULL
- `reference_price` DECIMAL(12,2)
- `data_source` VARCHAR(50) DEFAULT 'USER_REGISTERED'
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME NOT NULL

### 5. `transaction_items`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `transaction_id` INT NOT NULL FOREIGN KEY -> transactions(id) ON DELETE CASCADE INDEX
- `product_id` INT FOREIGN KEY -> products(id) ON DELETE SET NULL
- `product_name` VARCHAR(150) NOT NULL
- `quantity` INT DEFAULT 1 NOT NULL
- `unit_price` DECIMAL(12,2) NOT NULL
- `total_amount` DECIMAL(12,2) NOT NULL

### 6. `budgets`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `category_id` INT NOT NULL FOREIGN KEY -> categories(id) ON DELETE CASCADE INDEX
- `month` INT NOT NULL
- `year` INT NOT NULL
- `budget_amount` DECIMAL(12,2) NOT NULL
- `alert_threshold` FLOAT DEFAULT 80.0
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME NOT NULL
- UNIQUE KEY (`user_id`, `category_id`, `month`, `year`)

### 7. `documents`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `original_filename` VARCHAR(255) NOT NULL
- `stored_filename` VARCHAR(255) NOT NULL
- `document_type` VARCHAR(50) NOT NULL
- `file_hash` VARCHAR(64) NOT NULL INDEX
- `file_size` INT NOT NULL
- `processing_status` VARCHAR(30) DEFAULT 'PENDING'
- `error_message` TEXT
- `created_at` DATETIME NOT NULL

### 8. `extracted_transactions`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `document_id` INT NOT NULL FOREIGN KEY -> documents(id) ON DELETE CASCADE INDEX
- `transaction_date` DATETIME
- `merchant_name` VARCHAR(150)
- `description` TEXT
- `amount` DECIMAL(12,2) NOT NULL
- `transaction_type` VARCHAR(20) DEFAULT 'EXPENSE'
- `payment_mode` VARCHAR(50) DEFAULT 'OTHER'
- `predicted_category_id` INT FOREIGN KEY -> categories(id) ON DELETE SET NULL
- `confidence_score` FLOAT
- `duplicate_status` BOOLEAN DEFAULT FALSE
- `confirmation_status` VARCHAR(20) DEFAULT 'PENDING'

### 9. `predictions`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `prediction_month` INT NOT NULL
- `prediction_year` INT NOT NULL
- `predicted_amount` DECIMAL(12,2) NOT NULL
- `model_name` VARCHAR(50) NOT NULL
- `model_version` VARCHAR(20) NOT NULL
- `created_at` DATETIME NOT NULL

### 10. `notifications`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `notification_type` VARCHAR(50) NOT NULL
- `title` VARCHAR(150) NOT NULL
- `message` TEXT NOT NULL
- `is_read` BOOLEAN DEFAULT FALSE
- `created_at` DATETIME NOT NULL

### 11. `chat_histories`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `user_message` TEXT NOT NULL
- `assistant_response` TEXT NOT NULL
- `detected_intent` VARCHAR(50)
- `created_at` DATETIME NOT NULL

### 12. `revoked_tokens`
- `id` INT AUTO_INCREMENT PRIMARY KEY
- `user_id` INT NOT NULL FOREIGN KEY -> users(id) ON DELETE CASCADE INDEX
- `token_identifier` VARCHAR(255) UNIQUE NOT NULL INDEX
- `expires_at` DATETIME NOT NULL
- `revoked_at` DATETIME NOT NULL
