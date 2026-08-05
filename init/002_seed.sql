-- 002_seed.sql
-- Sample data so you have something to extract right away.

INSERT INTO customers (full_name, email, country) VALUES
    ('Ana Silva', 'ana.silva@example.com', 'BR'),
    ('Bruno Costa', 'bruno.costa@example.com', 'BR'),
    ('Carla Mendes', 'carla.mendes@example.com', 'BR'),
    ('David Lee', 'david.lee@example.com', 'US'),
    ('Elena Petrov', 'elena.petrov@example.com', 'PT')
ON CONFLICT DO NOTHING;

INSERT INTO products (product_name, category, unit_price) VALUES
    ('Wireless Mouse', 'Electronics', 79.90),
    ('Mechanical Keyboard', 'Electronics', 349.90),
    ('Notebook Stand', 'Accessories', 129.50),
    ('USB-C Hub', 'Electronics', 159.00),
    ('Desk Lamp', 'Home Office', 99.90)
ON CONFLICT DO NOTHING;

INSERT INTO orders (customer_id, order_status, order_date) VALUES
    (1, 'completed', now() - interval '5 days'),
    (2, 'completed', now() - interval '4 days'),
    (1, 'pending',   now() - interval '2 days'),
    (3, 'completed', now() - interval '1 day'),
    (4, 'cancelled', now() - interval '3 days'),
    (5, 'completed', now())
ON CONFLICT DO NOTHING;

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 2, 79.90),
    (1, 3, 1, 129.50),
    (2, 2, 1, 349.90),
    (3, 4, 1, 159.00),
    (4, 5, 3, 99.90),
    (5, 1, 1, 79.90),
    (6, 2, 1, 349.90),
    (6, 4, 2, 159.00)
ON CONFLICT DO NOTHING;