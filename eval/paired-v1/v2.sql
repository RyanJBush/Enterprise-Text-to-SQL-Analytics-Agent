-- Deterministic second version of the bundled synthetic sales fixture.
BEGIN;
INSERT INTO products VALUES (5,'Ruler','Stationery');
UPDATE orders SET quantity=4 WHERE order_id=101;
INSERT INTO orders (order_id, order_date, product_id, quantity, unit_price_cents, status) VALUES
 (201,'2025-01-30',5,7,300,'paid'),
 (202,'2025-01-31',5,4,325,'paid'),
 (203,'2025-02-01',5,3,375,'paid'),
 (204,'2025-02-02',5,9,400,'paid'),
 (205,'2025-02-01',5,8,950,'cancelled');
COMMIT;
