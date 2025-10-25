-- Create orders table
-- Note: CREATE OR REPLACE doesn't work for tables in PostgreSQL, using CREATE IF NOT EXISTS

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    employee_id INTEGER REFERENCES employees(employee_id),
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    required_date DATE,
    shipped_date DATE,
    ship_address VARCHAR(200),
    ship_city VARCHAR(50),
    ship_state VARCHAR(50),
    ship_country VARCHAR(50) DEFAULT 'USA',
    ship_postal_code VARCHAR(10),
    shipping_fee DECIMAL(10,2) DEFAULT 0.00,
    payment_method VARCHAR(30),
    order_status VARCHAR(20) DEFAULT 'Pending',
    order_total DECIMAL(12,2),
    discount_amount DECIMAL(10,2) DEFAULT 0.00,
    tax_amount DECIMAL(10,2) DEFAULT 0.00,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_order_status CHECK (order_status IN ('Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled', 'Returned'))
);
