CREATE DATABASE IF NOT EXISTS vehicle_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE vehicle_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(50),
    phone VARCHAR(20),
    role ENUM('admin','dispatcher','driver','finance') DEFAULT 'driver',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plate_no VARCHAR(20) NOT NULL UNIQUE,
    brand VARCHAR(50),
    model VARCHAR(50),
    color VARCHAR(20),
    vin VARCHAR(30),
    engine_no VARCHAR(30),
    displacement VARCHAR(10),
    fuel_type VARCHAR(20) DEFAULT '汽油',
    fuel_consumption_std DECIMAL(5,2) DEFAULT 0,
    purchase_date DATETIME,
    initial_mileage INT DEFAULT 0,
    current_mileage INT DEFAULT 0,
    annual_inspection_date DATETIME,
    insurance_date DATETIME,
    status ENUM('available','on_duty','in_repair','scrapped') DEFAULT 'available',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS drivers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    license_no VARCHAR(30) UNIQUE,
    license_type VARCHAR(20),
    issue_date DATETIME,
    expiry_date DATETIME,
    entry_date DATETIME,
    safety_score INT DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dispatch_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    vehicle_id INT,
    driver_id INT,
    applicant_name VARCHAR(50),
    applicant_dept VARCHAR(50),
    destination VARCHAR(200) NOT NULL,
    purpose VARCHAR(200),
    planned_start DATETIME,
    planned_end DATETIME,
    actual_start DATETIME,
    actual_end DATETIME,
    start_mileage INT,
    end_mileage INT,
    fuel_cost DECIMAL(10,2) DEFAULT 0,
    toll_cost DECIMAL(10,2) DEFAULT 0,
    parking_cost DECIMAL(10,2) DEFAULT 0,
    status ENUM('pending','assigned','in_progress','completed','cancelled') DEFAULT 'pending',
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (driver_id) REFERENCES drivers(id)
);

CREATE TABLE IF NOT EXISTS maintenance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    maintenance_type ENUM('maintenance','repair','annual_inspection','insurance') NOT NULL,
    scheduled_date DATETIME,
    actual_date DATETIME,
    mileage INT,
    cost DECIMAL(10,2) DEFAULT 0,
    content TEXT,
    provider VARCHAR(100),
    status ENUM('scheduled','completed','overdue') DEFAULT 'scheduled',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    expense_type ENUM('fuel','repair','toll','parking','insurance','other') NOT NULL,
    amount DECIMAL(10,2) DEFAULT 0,
    date DATETIME,
    mileage INT,
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

INSERT INTO users (username, password_hash, real_name, phone, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '系统管理员', '13800138000', 'admin'),
('dispatcher1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '调度员张', '13800138001', 'dispatcher'),
('driver1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '司机李', '13800138002', 'driver');

INSERT INTO vehicles (plate_no, brand, model, color, displacement, fuel_type, fuel_consumption_std, purchase_date, initial_mileage, current_mileage, annual_inspection_date, insurance_date) VALUES
('京A12345', '大众', '帕萨特', '黑色', '2.0T', '汽油', 8.5, '2022-03-15', 0, 45200, '2025-03-15', '2025-03-15'),
('京A67890', '丰田', '凯美瑞', '白色', '2.5L', '汽油', 7.8, '2021-06-20', 0, 68900, '2025-06-20', '2025-06-20'),
('京B11111', '别克', 'GL8', '银色', '2.0T', '汽油', 10.2, '2023-01-10', 0, 28500, '2025-01-10', '2025-01-10'),
('京B22222', '比亚迪', '汉EV', '灰色', '纯电动', '电', 15.0, '2023-08-05', 0, 15200, '2025-08-05', '2025-08-05'),
('京C33333', '福特', '全顺', '白色', '2.2T', '柴油', 9.5, '2020-11-18', 0, 98500, '2024-11-18', '2024-11-18');

INSERT INTO drivers (name, phone, license_no, license_type, issue_date, expiry_date, entry_date, safety_score) VALUES
('王师傅', '13900000001', '110101199001011234', 'C1', '2015-03-10', '2025-03-10', '2020-05-01', 98),
('赵师傅', '13900000002', '110101198505056789', 'A2', '2010-08-20', '2025-08-20', '2019-03-15', 95),
('刘师傅', '13900000003', '110101199212123456', 'C1', '2018-06-15', '2028-06-15', '2022-01-10', 100),
('陈师傅', '13900000004', '110101198808084321', 'B2', '2012-04-05', '2025-04-05', '2018-07-20', 92);

INSERT INTO dispatch_orders (order_no, vehicle_id, driver_id, applicant_name, applicant_dept, destination, purpose, planned_start, planned_end, actual_start, actual_end, start_mileage, end_mileage, fuel_cost, toll_cost, status) VALUES
('CC202406010001', 1, 1, '张三', '市场部', '首都机场', '客户接待', '2024-06-01 08:00:00', '2024-06-01 12:00:00', '2024-06-01 08:05:00', '2024-06-01 11:30:00', 45200, 45450, 180.00, 25.00, 'completed'),
('CC202406010002', 2, 2, '李四', '销售部', '天津分公司', '商务洽谈', '2024-06-01 09:00:00', '2024-06-01 18:00:00', '2024-06-01 09:00:00', '2024-06-01 17:45:00', 68900, 69480, 280.00, 85.00, 'completed'),
('CC202406020001', NULL, NULL, '王五', '行政部', '会展中心', '展会运输', '2024-06-02 07:00:00', '2024-06-02 19:00:00', NULL, NULL, NULL, NULL, 0, 0, 'pending'),
('CC202406020002', 3, 3, '赵六', '人力资源部', '大学城', '校园招聘', '2024-06-02 13:00:00', '2024-06-02 17:00:00', '2024-06-02 13:10:00', NULL, 28500, NULL, 0, 0, 'in_progress');

INSERT INTO maintenance_records (vehicle_id, maintenance_type, scheduled_date, actual_date, mileage, cost, content, provider, status) VALUES
(1, 'maintenance', '2024-06-10', NULL, 46000, 1200.00, '常规保养：机油、机滤、空滤更换', '4S店', 'scheduled'),
(2, 'annual_inspection', '2024-06-20', NULL, 70000, 300.00, '车辆年检', '检测站', 'scheduled'),
(5, 'insurance', '2024-06-15', NULL, 100000, 4500.00, '交强险+商业险续保', '保险公司', 'scheduled'),
(3, 'maintenance', '2024-05-15', '2024-05-15', 28000, 800.00, '常规保养', '4S店', 'completed');

INSERT INTO expenses (vehicle_id, expense_type, amount, date, mileage, remark) VALUES
(1, 'fuel', 380.00, '2024-06-01', 45450, '客户接待往返'),
(2, 'fuel', 520.00, '2024-06-01', 69480, '天津出差往返'),
(1, 'toll', 25.00, '2024-06-01', 45450, '机场高速'),
(2, 'toll', 85.00, '2024-06-01', 69480, '京津高速往返'),
(1, 'parking', 45.00, '2024-06-01', 45450, '机场停车'),
(3, 'fuel', 280.00, '2024-06-02', 28500, '校园招聘');
