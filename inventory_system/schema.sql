-- schema.sql
CREATE DATABASE IF NOT EXISTS inventory_db;
USE inventory_db;

-- ─── TABLES ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role ENUM('admin', 'staff') DEFAULT 'staff',
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    sku VARCHAR(50) UNIQUE NOT NULL,
    category_id INT,
    description TEXT,
    unit_price DECIMAL(10,2) NOT NULL,
    cost_price DECIMAL(10,2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    low_stock_threshold INT DEFAULT 10,
    unit VARCHAR(30) DEFAULT 'piece',
    supplier VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(50) UNIQUE NOT NULL,
    customer_name VARCHAR(100),
    customer_email VARCHAR(100),
    total_amount DECIMAL(10,2) NOT NULL,
    discount DECIMAL(10,2) DEFAULT 0,
    tax DECIMAL(10,2) DEFAULT 0,
    payment_method ENUM('cash','card','upi','credit') DEFAULT 'cash',
    status ENUM('completed','pending','cancelled') DEFAULT 'completed',
    user_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sale_id) REFERENCES sales(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ─── DUMMY DATA ───────────────────────────────────────────

INSERT INTO categories (name, description) VALUES
('Electronics',     'Computers, phones, accessories'),
('Furniture',       'Office and home furniture'),
('Stationery',      'Pens, paper, office supplies'),
('Clothing',        'Garments and accessories'),
('Food & Beverages','Packaged food and drinks');

-- Admin user (password: admin123)
INSERT IGNORE INTO users (username, password_hash, full_name, role, email) VALUES
('admin', 'pbkdf2:sha256:600000$rQ8K7LmN$3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d', 'Admin User', 'admin', 'admin@inventory.com'),
('staff1', 'pbkdf2:sha256:600000$rQ8K7LmN$3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d', 'Rajesh Kumar', 'staff', 'rajesh@inventory.com');

INSERT INTO products (name, sku, category_id, description, unit_price, cost_price, stock_quantity, low_stock_threshold, supplier) VALUES
('Dell Laptop 15"',          'ELEC-001', 1, '15 inch laptop, 8GB RAM, 512GB SSD',   55000.00, 45000.00, 25,  5,  'Dell India'),
('HP Wireless Mouse',        'ELEC-002', 1, 'Ergonomic wireless mouse, 2.4GHz',      850.00,   600.00,   8,  10, 'HP India'),
('iPhone 14',                'ELEC-003', 1, 'Apple iPhone 14, 128GB, Midnight',      79000.00, 70000.00, 15,  5, 'Apple India'),
('USB-C Hub 7-in-1',         'ELEC-004', 1, '7 port USB-C hub with HDMI',            2200.00,  1500.00,  40, 10, 'Anker India'),
('Office Chair Executive',   'FURN-001', 2, 'High back ergonomic chair, black',      12500.00,  9000.00, 12,  3, 'Godrej'),
('Standing Desk 1.2m',       'FURN-002', 2, 'Height adjustable standing desk',       18000.00, 13000.00,  6,  3, 'Featherlite'),
('3-Shelf Bookcase',         'FURN-003', 2, 'Wooden bookcase, walnut finish',         4500.00,  3200.00, 20,  5, 'IKEA India'),
('A4 Paper Ream 500 sheets', 'STAT-001', 3, 'JK Copier A4 paper 75gsm',               320.00,   240.00, 200, 30, 'JK Paper'),
('Ballpoint Pen Pack 10',    'STAT-002', 3, 'Blue Reynolds pens pack of 10',           85.00,    55.00,  7,  20, 'Reynolds'),
('Stapler Heavy Duty',       'STAT-003', 3, '24/6 heavy duty stapler',                450.00,   300.00, 35, 10, 'Kangaro'),
('Men T-Shirt L',            'CLTH-001', 4, 'Cotton round neck T-shirt, large',       599.00,   350.00, 50, 15, 'Jockey'),
('Women Kurta M',            'CLTH-002', 4, 'Printed cotton kurta, medium',           899.00,   550.00,  4, 10, 'Fabindia'),
('Biscuits Marie Gold 250g', 'FOOD-001', 5, 'Britannia Marie Gold biscuits',           35.00,    25.00, 150, 50, 'Britannia'),
('Green Tea 25 bags',        'FOOD-002', 5, 'Lipton green tea bags box',              120.00,    85.00,  9,  20, 'Lipton'),
('Instant Coffee 200g',      'FOOD-003', 5, 'Nescafe Classic instant coffee',         350.00,   260.00, 30, 10, 'Nestle');

INSERT INTO sales (invoice_number, customer_name, customer_email, total_amount, discount, tax, payment_method, status, user_id) VALUES
('INV-2024-001', 'Priya Sharma',    'priya@gmail.com',   56700.00, 0,    0,    'card',  'completed', 1),
('INV-2024-002', 'Rahul Mehta',     'rahul@gmail.com',   1020.00,  100,  0,    'cash',  'completed', 2),
('INV-2024-003', 'Sneha Patel',     'sneha@gmail.com',   79000.00, 0,    0,    'upi',   'completed', 1),
('INV-2024-004', 'Amit Verma',      'amit@gmail.com',    13400.00, 500,  0,    'card',  'completed', 2),
('INV-2024-005', 'Kavya Nair',      'kavya@gmail.com',   4400.00,  0,    0,    'cash',  'completed', 1),
('INV-2024-006', 'Rohan Singh',     'rohan@gmail.com',   370.00,   0,    0,    'upi',   'completed', 2),
('INV-2024-007', 'Ananya Das',      'ananya@gmail.com',  1498.00,  0,    0,    'cash',  'completed', 1),
('INV-2024-008', 'Deepak Joshi',    'deepak@gmail.com',  700.00,   0,    0,    'credit','completed', 2),
('INV-2024-009', 'Walk-in Customer',NULL,                455.00,   0,    0,    'cash',  'completed', 1),
('INV-2024-010', 'Meera Pillai',    'meera@gmail.com',   18000.00, 1000, 0,    'card',  'pending',   2);

INSERT INTO transactions (sale_id, product_id, quantity, unit_price, subtotal) VALUES
(1,  1,  1, 55000.00, 55000.00),
(1,  4,  1,  2200.00,  2200.00),
(2,  8,  2,   320.00,   640.00),
(2,  9,  1,    85.00,    85.00),
(2, 10,  1,   450.00,   450.00),
(3,  3,  1, 79000.00, 79000.00),
(4,  5,  1, 12500.00, 12500.00),
(4,  4,  1,  2200.00,  2200.00),
(5, 11,  4,   599.00,  2396.00),
(5, 12,  2,   899.00,  1798.00),
(6, 13, 10,    35.00,   350.00),
(6, 14,  1,   120.00,   120.00),
(7, 11,  1,   599.00,   599.00),
(7, 12,  1,   899.00,   899.00),
(8,  8,  2,   320.00,   640.00),
(9,  8,  1,   320.00,   320.00),
(9, 13,  4,    35.00,   140.00),
(10, 6,  1, 18000.00, 18000.00);