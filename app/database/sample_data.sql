
-- ==========================================
-- QueryMind AI - Synthetic E-commerce Dataset
-- ==========================================

BEGIN;

-- 1. Insert 100 customers
INSERT INTO customers (name, email, city, signup_date)
SELECT
    'Customer ' || LPAD(g::TEXT, 3, '0'),
    'customer' || g || '@example.com',
    (ARRAY[
        'Pune', 'Mumbai', 'Sangli', 'Kolhapur',
        'Delhi', 'Bengaluru', 'Hyderabad', 'Chennai',
        'Nashik', 'Nagpur'
    ])[((g - 1) % 10) + 1],
    DATE '2023-01-01' + ((g * 11) % 1000)
FROM generate_series(1, 100) AS g;


-- 2. Insert 30 products
INSERT INTO products
(product_name, category, price, stock)
SELECT
    (ARRAY[
        'Laptop', 'Smartphone', 'Headphones', 'Keyboard',
        'Mouse', 'Monitor', 'Tablet', 'Smart Watch',
        'Camera', 'Speaker'
    ])[((g - 1) % 10) + 1]
    || ' Model ' || g,
    (ARRAY[
        'Electronics', 'Accessories', 'Computers',
        'Mobile', 'Wearables'
    ])[((g - 1) % 5) + 1],
    (500 + ((g * 137) % 45000))::NUMERIC(10,2),
    (10 + ((g * 17) % 200))
FROM generate_series(1, 30) AS g;


-- 3. Insert 300 orders
INSERT INTO orders
(customer_id, order_date, status, total_amount)
SELECT
    ((g - 1) % 100) + 1,
    DATE '2024-01-01' + ((g * 7) % 1000),
    (ARRAY[
        'Delivered', 'Shipped', 'Processing',
        'Cancelled', 'Returned'
    ])[((g - 1) % 5) + 1],
    0
FROM generate_series(1, 300) AS g;


-- 4. Insert order items
-- Each order contains between 1 and 3 items.

INSERT INTO order_items
(order_id, product_id, quantity, unit_price)
SELECT
    o.order_id,
    p.product_id,
    ((o.order_id + item_no) % 4) + 1,
    p.price
FROM orders o
CROSS JOIN LATERAL
    generate_series(1, 1 + (o.order_id % 3)) AS item_no
JOIN products p
    ON p.product_id =
       ((o.order_id * 7 + item_no * 3) % 30) + 1;


-- 5. Calculate order totals from order items
UPDATE orders o
SET total_amount = totals.order_total
FROM (
    SELECT
        order_id,
        SUM(quantity * unit_price) AS order_total
    FROM order_items
    GROUP BY order_id
) AS totals
WHERE o.order_id = totals.order_id;


-- 6. Insert one payment per order
INSERT INTO payments
(order_id, payment_date, amount, payment_status)
SELECT
    o.order_id,
    o.order_date + ((o.order_id % 4)),
    o.total_amount,
    CASE
        WHEN o.status = 'Cancelled' THEN 'Failed'
        WHEN o.status = 'Returned' THEN 'Refunded'
        WHEN o.status = 'Processing' THEN 'Pending'
        ELSE 'Paid'
    END
FROM orders o;


COMMIT;


-- ==========================================
-- DATA GENERATION COMPLETED
-- ==========================================
