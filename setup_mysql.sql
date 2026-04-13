-- ============================================================
-- gaav_dms/setup_mysql.sql
-- Run this in MySQL before starting the Django project:
--   mysql -u root -p < setup_mysql.sql
-- ============================================================

-- 1. Create database with UTF-8 full support (for Marathi / Devanagari text)
CREATE DATABASE IF NOT EXISTS gaav_dms
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- 2. Create a dedicated app user (safer than using root)
--    Replace 'strongpassword' with your actual password
CREATE USER IF NOT EXISTS 'gaav_user'@'localhost' IDENTIFIED BY 'strongpassword';

-- 3. Grant all privileges on the app database only
GRANT ALL PRIVILEGES ON gaav_dms.* TO 'gaav_user'@'localhost';

FLUSH PRIVILEGES;

-- 4. Verify
SHOW DATABASES LIKE 'gaav_dms';
SELECT User, Host FROM mysql.user WHERE User = 'gaav_user';
