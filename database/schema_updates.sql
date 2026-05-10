-- Add subscription columns to clinics table
ALTER TABLE clinics 
ADD COLUMN IF NOT EXISTS subscription_plan VARCHAR(50) DEFAULT 'free' COMMENT 'free, monthly, annual',
ADD COLUMN IF NOT EXISTS subscription_start_date DATETIME,
ADD COLUMN IF NOT EXISTS subscription_end_date DATETIME,
ADD COLUMN IF NOT EXISTS description TEXT,
ADD COLUMN IF NOT EXISTS services TEXT COMMENT 'JSON array of services',
ADD COLUMN IF NOT EXISTS logo_url VARCHAR(255),
ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;

-- Create subscription plans table
CREATE TABLE IF NOT EXISTS subscription_plans (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    price DECIMAL(10, 2) NOT NULL,
    duration_days INT NOT NULL COMMENT '30 for monthly, 365 for annual',
    features TEXT COMMENT 'JSON array of features',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default plans
INSERT IGNORE INTO subscription_plans (name, price, duration_days, features) VALUES
('Monthly', 29.99, 30, '["Unlimited Appointments", "5 Doctors", "Patient Portal", "Analytics"]'),
('Annual', 299.99, 365, '["Unlimited Appointments", "Unlimited Doctors", "Patient Portal", "Advanced Analytics", "Priority Support"]'),
('Free', 0, 0, '["Limited Appointments", "2 Doctors", "Basic Portal"]');

-- Create clinic services table
CREATE TABLE IF NOT EXISTS clinic_services (
    id INT PRIMARY KEY AUTO_INCREMENT,
    clinic_id INT NOT NULL,
    service_name VARCHAR(100) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (clinic_id) REFERENCES clinics(id) ON DELETE CASCADE
);

-- Clinic approval workflow
ALTER TABLE clinics
  ADD COLUMN IF NOT EXISTS approval_status ENUM('pending','approved','rejected') DEFAULT 'pending',
  ADD COLUMN IF NOT EXISTS certificate_path VARCHAR(500) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS approval_note TEXT DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS approved_at DATETIME DEFAULT NULL;
