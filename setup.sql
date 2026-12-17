-- Blood Donor Registry database setup
-- All sample records below are fictional. Run this script in MySQL Workbench.
-- This script does NOT drop or erase an existing database.

CREATE DATABASE IF NOT EXISTS blood_donor_db;
USE blood_donor_db;

CREATE TABLE IF NOT EXISTS donors (
    donor_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(40) NOT NULL,
    age INT NOT NULL,
    blood_group VARCHAR(3) NOT NULL,
    city VARCHAR(25) NOT NULL,
    phone CHAR(10) NOT NULL,
    last_donation DATE NULL,
    available CHAR(1) NOT NULL DEFAULT 'Y'
);

CREATE TABLE IF NOT EXISTS donations (
    donation_id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT NOT NULL,
    donation_date DATE NOT NULL,
    place VARCHAR(40) NOT NULL,
    CONSTRAINT fk_donations_donor
        FOREIGN KEY (donor_id) REFERENCES donors(donor_id)
);

-- Insert fictional demo data only when the donors table is empty.
INSERT INTO donors
    (name, age, blood_group, city, phone, last_donation, available)
SELECT * FROM (
    SELECT 'Arjun Patra' AS name, 24 AS age, 'O+' AS blood_group,
           'Indore' AS city, '9000000301' AS phone,
           DATE_SUB(CURDATE(), INTERVAL 150 DAY) AS last_donation, 'Y' AS available
    UNION ALL
    SELECT 'Kavya Rao', 29, 'B+', 'Indore', '9000000302', NULL, 'Y'
    UNION ALL
    SELECT 'Imran Khan', 35, 'O+', 'Bhopal', '9000000303',
           DATE_SUB(CURDATE(), INTERVAL 20 DAY), 'Y'
    UNION ALL
    SELECT 'Neha Mishra', 22, 'A+', 'Dewas', '9000000304',
           DATE_SUB(CURDATE(), INTERVAL 120 DAY), 'Y'
) AS sample_donors
WHERE NOT EXISTS (SELECT 1 FROM donors);
