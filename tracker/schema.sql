CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(190) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('student', 'admin') NOT NULL DEFAULT 'student',
    branch        VARCHAR(10),
    cgpa          DECIMAL(4, 2),
    backlogs      INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS drives (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    company      VARCHAR(100) NOT NULL,
    job_role     VARCHAR(100) NOT NULL,
    ctc_lpa      DECIMAL(5, 2) NOT NULL,
    min_cgpa     DECIMAL(4, 2) NOT NULL,
    max_backlogs INT NOT NULL DEFAULT 0,
    branches     VARCHAR(100) NOT NULL,
    deadline     DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS applications (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    drive_id   INT NOT NULL,
    status     ENUM('applied', 'shortlisted', 'selected', 'rejected') NOT NULL DEFAULT 'applied',
    applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY one_application_per_drive (student_id, drive_id),
    FOREIGN KEY (student_id) REFERENCES users (id),
    FOREIGN KEY (drive_id) REFERENCES drives (id)
);
