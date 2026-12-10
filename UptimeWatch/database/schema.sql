CREATE DATABASE IF NOT EXISTS uptimewatch;

USE uptimewatch;

CREATE TABLE IF NOT EXISTS websites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    url VARCHAR(500) NOT NULL UNIQUE,
    status VARCHAR(10) NOT NULL,
    response_time DECIMAL(10,2) DEFAULT 0,
    status_code VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS monitoring_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    website_id INT NOT NULL,
    status VARCHAR(10) NOT NULL,
    response_time DECIMAL(10,2) DEFAULT 0,
    status_code VARCHAR(20),
    FOREIGN KEY (website_id)
        REFERENCES websites(id)
        ON DELETE CASCADE
);
