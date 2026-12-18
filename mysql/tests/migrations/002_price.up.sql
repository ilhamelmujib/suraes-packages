ALTER TABLE items ADD COLUMN price DECIMAL(10,2) NOT NULL DEFAULT 0;
INSERT INTO items (name, price) VALUES ('first', 1.5);
