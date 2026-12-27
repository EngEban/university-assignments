
-- إنشاء قاعدة البيانات إذا لم تكن موجودة
CREATE DATABASE IF NOT EXISTS student_db;
USE student_db;

-- إنشاء جدول الطلاب
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    major VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- إضافة بيانات تجريبية لتظهر فوراً عند تشغيل المشروع
INSERT INTO students (name, email, major) VALUES 
('nada ayoute', 'nada@example.com', 'Computer Engineering'),
('moaad osama', 'moaad@example.com', 'Artificial Intelligence'),
('Khaled eban', 'khaled@example.com', 'Information Technology');