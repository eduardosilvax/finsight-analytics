-- FinSight Analytics - Database Schema
-- Execute with: psql "DATABASE_URL" -f scripts/init_db.sql

CREATE TABLE IF NOT EXISTS customers (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    document_number VARCHAR(20) NOT NULL,
    phone VARCHAR(30),
    birth_date DATE,
    address JSONB,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transactions (
    id UUID PRIMARY KEY,
    customer_id UUID REFERENCES customers(id),
    type VARCHAR(50) NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'BRL',
    description TEXT,
    category VARCHAR(100),
    merchant VARCHAR(255),
    transaction_date TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS credit_scores (
    id UUID PRIMARY KEY,
    customer_id UUID REFERENCES customers(id),
    score INTEGER NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    income_score DECIMAL(5,2),
    payment_history_score DECIMAL(5,2),
    debt_ratio_score DECIMAL(5,2),
    document_score DECIMAL(5,2),
    analysis_summary TEXT,
    recommendations JSONB,
    calculated_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY,
    customer_id UUID REFERENCES customers(id),
    type VARCHAR(50) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500),
    file_size INTEGER,
    mime_type VARCHAR(100),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_credit_scores_customer ON credit_scores(customer_id);
CREATE INDEX IF NOT EXISTS idx_documents_customer ON documents(customer_id);

-- Done
SELECT 'Tables created successfully!' as status;
