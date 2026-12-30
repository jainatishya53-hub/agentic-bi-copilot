CREATE TABLE regions (
    region_id INT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    region_id INT NOT NULL,
    name VARCHAR(120) NOT NULL,
    segment VARCHAR(30) NOT NULL CHECK (segment IN ('Consumer', 'Corporate', 'Small Business')),
    created_at DATE NOT NULL,
    FOREIGN KEY (region_id) REFERENCES regions(region_id)
);
CREATE TABLE products (
    product_id INT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_price DECIMAL(12, 2) NOT NULL CHECK (unit_price > 0),
    INDEX (category)
);
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('completed', 'cancelled')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX (order_date)
);
CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(12, 2) NOT NULL CHECK (unit_price > 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
CREATE TABLE monthly_targets (
    target_id INT PRIMARY KEY,
    region_id INT NOT NULL,
    month DATE NOT NULL,
    revenue_target DECIMAL(14, 2) NOT NULL CHECK (revenue_target >= 0),
    FOREIGN KEY (region_id) REFERENCES regions(region_id),
    UNIQUE (region_id, month)
);
