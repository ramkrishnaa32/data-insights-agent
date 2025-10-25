-- Create employees table
-- Note: CREATE OR REPLACE doesn't work for tables in PostgreSQL, using CREATE IF NOT EXISTS

CREATE TABLE IF NOT EXISTS employees (
    employee_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(50) DEFAULT 'Sales',
    job_title VARCHAR(50),
    hire_date DATE NOT NULL,
    salary DECIMAL(10,2),
    commission_rate DECIMAL(4,2) DEFAULT 0.05,
    manager_id INTEGER REFERENCES employees(employee_id),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
