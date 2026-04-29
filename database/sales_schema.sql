CREATE TABLE IF NOT EXISTS sales (
    order_id INTEGER PRIMARY KEY,
    product TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price NUMERIC(12, 2) NOT NULL,
    customer_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    date DATE NOT NULL,
    loaded_at TIMESTAMP NOT NULL DEFAULT NOW()
);
