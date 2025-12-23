# Data Dictionary

This document defines all data entities, their attributes, and relationships.

## Core Entities

### Customer

Business entity representing a fintech customer.

| Column            | Type         | Nullable | Description                         |
| ----------------- | ------------ | -------- | ----------------------------------- |
| `id`              | UUID         | No       | Primary key                         |
| `name`            | VARCHAR(255) | No       | Customer full name                  |
| `email`           | VARCHAR(255) | No       | Unique email address                |
| `document_number` | VARCHAR(18)  | No       | CPF (11 digits) or CNPJ (14 digits) |
| `phone`           | VARCHAR(20)  | Yes      | Contact phone number                |
| `birth_date`      | DATE         | Yes      | Date of birth (for individuals)     |
| `address`         | JSONB        | Yes      | Address details                     |
| `is_active`       | BOOLEAN      | No       | Account active status               |
| `metadata`        | JSONB        | Yes      | Additional metadata                 |
| `created_at`      | TIMESTAMP    | No       | Record creation time                |
| `updated_at`      | TIMESTAMP    | No       | Last modification time              |

**Indexes:**

- `idx_customers_email` (UNIQUE)
- `idx_customers_document_number` (UNIQUE)

---

### Transaction

Financial transaction record.

| Column             | Type          | Nullable | Description                            |
| ------------------ | ------------- | -------- | -------------------------------------- |
| `id`               | UUID          | No       | Primary key                            |
| `customer_id`      | UUID          | No       | FK to customers                        |
| `type`             | VARCHAR(50)   | No       | Transaction type (CREDIT, DEBIT, etc.) |
| `amount`           | DECIMAL(15,2) | No       | Transaction amount                     |
| `currency`         | VARCHAR(3)    | No       | ISO currency code (default: BRL)       |
| `description`      | TEXT          | Yes      | Transaction description                |
| `category`         | VARCHAR(100)  | Yes      | Expense/income category                |
| `merchant`         | VARCHAR(255)  | Yes      | Merchant or payee name                 |
| `reference_id`     | VARCHAR(100)  | Yes      | External reference                     |
| `transaction_date` | TIMESTAMP     | No       | When transaction occurred              |
| `metadata`         | JSONB         | Yes      | Additional metadata                    |
| `created_at`       | TIMESTAMP     | No       | Record creation time                   |

**Indexes:**

- `idx_transactions_customer_id`
- `idx_transactions_date` (BRIN)
- `idx_transactions_type`

**Transaction Types:**

- `CREDIT` - Money received
- `DEBIT` - Money spent
- `TRANSFER_IN` - Incoming transfer
- `TRANSFER_OUT` - Outgoing transfer
- `PAYMENT` - Bill/service payment
- `REFUND` - Refund received

---

### Document

Uploaded financial document.

| Column           | Type         | Nullable | Description             |
| ---------------- | ------------ | -------- | ----------------------- |
| `id`             | UUID         | No       | Primary key             |
| `customer_id`    | UUID         | No       | FK to customers         |
| `type`           | VARCHAR(50)  | No       | Document type           |
| `filename`       | VARCHAR(255) | No       | Original filename       |
| `file_path`      | VARCHAR(500) | No       | Storage path (MinIO/S3) |
| `file_size`      | INTEGER      | No       | Size in bytes           |
| `mime_type`      | VARCHAR(100) | No       | MIME type               |
| `status`         | VARCHAR(50)  | No       | Processing status       |
| `extracted_data` | JSONB        | Yes      | Parsed document content |
| `embedding_id`   | VARCHAR(100) | Yes      | ChromaDB reference      |
| `metadata`       | JSONB        | Yes      | Additional metadata     |
| `created_at`     | TIMESTAMP    | No       | Upload time             |
| `updated_at`     | TIMESTAMP    | No       | Last processing time    |

**Document Types:**

- `BANK_STATEMENT`
- `INCOME_PROOF`
- `TAX_RETURN`
- `INVOICE`
- `CONTRACT`
- `ID_DOCUMENT`
- `OTHER`

**Processing Status:**

- `pending` - Awaiting processing
- `processing` - Currently being processed
- `processed` - Successfully processed
- `failed` - Processing failed

---

### CreditScore

Credit score calculation result.

| Column                  | Type         | Nullable | Description                  |
| ----------------------- | ------------ | -------- | ---------------------------- |
| `id`                    | UUID         | No       | Primary key                  |
| `customer_id`           | UUID         | No       | FK to customers              |
| `score`                 | INTEGER      | No       | Score value (0-1000)         |
| `risk_level`            | VARCHAR(20)  | No       | Risk classification          |
| `income_score`          | DECIMAL(5,2) | No       | Income sub-score (0-100)     |
| `payment_history_score` | DECIMAL(5,2) | No       | Payment sub-score (0-100)    |
| `debt_ratio_score`      | DECIMAL(5,2) | No       | Debt ratio sub-score (0-100) |
| `document_score`        | DECIMAL(5,2) | No       | Document sub-score (0-100)   |
| `analysis_summary`      | TEXT         | Yes      | AI-generated summary         |
| `recommendations`       | JSONB        | Yes      | List of recommendations      |
| `calculated_at`         | TIMESTAMP    | No       | Calculation time             |
| `expires_at`            | TIMESTAMP    | Yes      | Score expiration             |
| `metadata`              | JSONB        | Yes      | Additional metadata          |
| `created_at`            | TIMESTAMP    | No       | Record creation time         |

**Risk Levels:**

- `very_low` - Score >= 800
- `low` - Score 600-799
- `medium` - Score 400-599
- `high` - Score 200-399
- `very_high` - Score < 200

---

## dbt Models

### Staging (Bronze)

| Model              | Source           | Description               |
| ------------------ | ---------------- | ------------------------- |
| `stg_customers`    | raw.customers    | Cleaned customer data     |
| `stg_transactions` | raw.transactions | Standardized transactions |
| `stg_documents`    | raw.documents    | Normalized documents      |

### Marts (Gold)

| Model               | Type      | Description                      |
| ------------------- | --------- | -------------------------------- |
| `dim_customers`     | Dimension | Customer with aggregated metrics |
| `fct_transactions`  | Fact      | Enriched transaction data        |
| `fct_credit_scores` | Fact      | Credit score history with trends |
