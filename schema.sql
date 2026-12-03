CREATE DATABASE IF NOT EXISTS expense_tracker;
USE expense_tracker;

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(10, 2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    expense_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS budgets (
    month_year VARCHAR(7) PRIMARY KEY,
    monthly_limit DECIMAL(10, 2) NOT NULL
);

-- Optional Sample Data
INSERT INTO budgets (month_year, monthly_limit) VALUES
('2025-11', 15000.00),
('2026-11', 10000.00),
('2026-12', 12000.00)
ON DUPLICATE KEY UPDATE monthly_limit = VALUES(monthly_limit);

INSERT INTO expenses (amount, category, description, expense_date) VALUES
(2500.00, 'Food', 'Monthly groceries', '2025-11-05'),
(1200.00, 'Travel', 'Local train pass & cab', '2025-11-12'),
(4500.00, 'Shopping', 'Festive clothes', '2026-11-08'),
(3800.00, 'Food', 'Dinner & groceries', '2026-11-15'),
(2500.00, 'Travel', 'Weekend bus tickets', '2026-11-24'),
(5000.00, 'Bills', 'Rent & internet bill', '2026-12-01'),
(3200.00, 'Food', 'Supermarket groceries', '2026-12-02');
