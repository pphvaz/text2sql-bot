CREATE DATABASE demo_db;

USE demo_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    age INT
);

CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    product VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

INSERT INTO users (name, age) VALUES
('Pedro', 28),
('Ana', 32),
('Carlos', 40);

INSERT INTO orders (user_id, product) VALUES
(1, 'Livro'),
(1, 'Notebook'),
(2, 'Celular'),
(3, 'Cadeira');