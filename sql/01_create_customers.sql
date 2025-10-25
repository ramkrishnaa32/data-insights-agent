-- Create customers table
-- Note: CREATE OR REPLACE doesn't work for tables in PostgreSQL, using CREATE IF NOT EXISTS

CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    address VARCHAR(200),
    city VARCHAR(50),
    state VARCHAR(50),
    country VARCHAR(50) DEFAULT 'USA',
    postal_code VARCHAR(10),
    date_of_birth DATE,
    registration_date DATE DEFAULT CURRENT_DATE,
    customer_type VARCHAR(20) DEFAULT 'Regular',
    credit_limit DECIMAL(10,2) DEFAULT 5000.00,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
