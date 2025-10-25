-- Insert sample data into employees table (15 records)
-- Using INSERT ... ON CONFLICT DO NOTHING for idempotency

INSERT INTO employees (first_name, last_name, email, phone, department, job_title, hire_date, salary, commission_rate, manager_id) VALUES
('Alice', 'Johnson', 'alice.johnson@company.com', '555-1001', 'Sales', 'Sales Director', '2020-01-15', 95000.00, 0.08, NULL),
('Bob', 'Smith', 'bob.smith@company.com', '555-1002', 'Sales', 'Senior Sales Manager', '2020-03-20', 75000.00, 0.07, 1),
('Charlie', 'Brown', 'charlie.brown@company.com', '555-1003', 'Sales', 'Sales Manager', '2020-06-10', 65000.00, 0.06, 2),
('Diana', 'Williams', 'diana.williams@company.com', '555-1004', 'Sales', 'Sales Manager', '2020-09-05', 65000.00, 0.06, 2),
('Eve', 'Davis', 'eve.davis@company.com', '555-1005', 'Sales', 'Senior Sales Rep', '2021-01-10', 55000.00, 0.05, 3),
('Frank', 'Miller', 'frank.miller@company.com', '555-1006', 'Sales', 'Senior Sales Rep', '2021-02-15', 55000.00, 0.05, 3),
('Grace', 'Wilson', 'grace.wilson@company.com', '555-1007', 'Sales', 'Sales Representative', '2021-04-01', 45000.00, 0.04, 4),
('Henry', 'Moore', 'henry.moore@company.com', '555-1008', 'Sales', 'Sales Representative', '2021-06-15', 45000.00, 0.04, 4),
('Iris', 'Taylor', 'iris.taylor@company.com', '555-1009', 'Sales', 'Sales Representative', '2021-09-01', 45000.00, 0.04, 3),
('Jack', 'Anderson', 'jack.anderson@company.com', '555-1010', 'Sales', 'Junior Sales Rep', '2022-01-10', 38000.00, 0.03, 5),
('Kelly', 'Thomas', 'kelly.thomas@company.com', '555-1011', 'Sales', 'Junior Sales Rep', '2022-03-15', 38000.00, 0.03, 6),
('Leo', 'Jackson', 'leo.jackson@company.com', '555-1012', 'Sales', 'Sales Coordinator', '2022-05-20', 35000.00, 0.02, 4),
('Maria', 'White', 'maria.white@company.com', '555-1013', 'Customer Service', 'Customer Service Manager', '2021-07-01', 52000.00, 0.00, 1),
('Nathan', 'Harris', 'nathan.harris@company.com', '555-1014', 'Customer Service', 'Customer Service Rep', '2022-08-15', 32000.00, 0.00, 13),
('Olivia', 'Martin', 'olivia.martin@company.com', '555-1015', 'Customer Service', 'Customer Service Rep', '2023-01-05', 32000.00, 0.00, 13)
ON CONFLICT (email) DO NOTHING;