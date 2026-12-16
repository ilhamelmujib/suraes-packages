ALTER TABLE items ADD COLUMN price numeric NOT NULL DEFAULT 0;
INSERT INTO items (name, price) VALUES ('first', 1.5);
