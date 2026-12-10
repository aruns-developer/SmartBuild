
USE buildsmart;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(100),
    phone VARCHAR(15),
    password VARCHAR(100)
);
SHOW TABLES;
ALTER TABLE users ADD UNIQUE (phone);
DELETE FROM users WHERE id=2;
SELECT * FROM users;
SELECT * FROM users;




SELECT * FROM users;
