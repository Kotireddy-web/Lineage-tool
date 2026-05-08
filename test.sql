CREATE TABLE users (id INT, name STRING);
CREATE TABLE orders (id INT, user_id INT);
INSERT INTO orders SELECT * FROM users;
