-- Active: 1786521089932@@127.0.0.1@3306@job_portal
CREATE DATABASE IF NOT EXISTS job_portal
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE job_portal;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    website VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    location VARCHAR(120) NOT NULL,
    job_type VARCHAR(50) NOT NULL DEFAULT 'Full-time',
    experience VARCHAR(50) NOT NULL DEFAULT 'Fresher',
    salary VARCHAR(80),
    description TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    CONSTRAINT fk_jobs_company FOREIGN KEY (company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    job_id INT NOT NULL,
    status ENUM('Applied', 'In Review', 'Interview', 'Rejected', 'Offer') DEFAULT 'Applied',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_user_job (user_id, job_id),
    CONSTRAINT fk_app_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_app_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
);

INSERT INTO companies (name, website)
SELECT 'Northstar Digital', 'https://example.com'
WHERE NOT EXISTS (SELECT 1 FROM companies WHERE name = 'Northstar Digital');

INSERT INTO companies (name, website)
SELECT 'PixelCraft Studio', 'https://example.com'
WHERE NOT EXISTS (SELECT 1 FROM companies WHERE name = 'PixelCraft Studio');

INSERT INTO companies (name, website)
SELECT 'BrightPath Labs', 'https://example.com'
WHERE NOT EXISTS (SELECT 1 FROM companies WHERE name = 'BrightPath Labs');

INSERT INTO jobs (company_id, title, category, location, job_type, experience, salary, description)
SELECT c.id, 'Junior Frontend Developer', 'Engineering', 'Mumbai, India', 'Full-time', '0–1 years', '₹3–5 LPA',
       'Build responsive interfaces using HTML, CSS and JavaScript. Work with designers and backend developers to deliver polished web experiences.'
FROM companies c WHERE c.name = 'Northstar Digital'
AND NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'Junior Frontend Developer');

INSERT INTO jobs (company_id, title, category, location, job_type, experience, salary, description)
SELECT c.id, 'Python Developer Intern', 'Engineering', 'Remote, India', 'Internship', 'Fresher', '₹15k–20k / month',
       'Support Flask application development, REST API integration and MySQL database tasks.'
FROM companies c WHERE c.name = 'BrightPath Labs'
AND NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'Python Developer Intern');

INSERT INTO jobs (company_id, title, category, location, job_type, experience, salary, description)
SELECT c.id, 'UI Developer', 'Design', 'Bengaluru, India', 'Full-time', '0–2 years', '₹4–6 LPA',
       'Translate product requirements into accessible, responsive pages. Strong HTML and CSS fundamentals are important.'
FROM companies c WHERE c.name = 'PixelCraft Studio'
AND NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'UI Developer');
