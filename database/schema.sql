-- Horizon Express Ltd - Fleet Monitoring System
-- Database schema for MySQL 8.0+

CREATE DATABASE IF NOT EXISTS horizon_fleet
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE horizon_fleet;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    role ENUM('admin', 'user', 'driver') NOT NULL DEFAULT 'user',
    phone VARCHAR(20),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Vehicles table
CREATE TABLE IF NOT EXISTS vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plate_number VARCHAR(20) NOT NULL UNIQUE,
    make VARCHAR(60) NOT NULL,
    model VARCHAR(60) NOT NULL,
    year INT NOT NULL,
    vehicle_type ENUM('truck', 'van', 'bus', 'motorcycle', 'car') NOT NULL DEFAULT 'truck',
    fuel_type ENUM('diesel', 'petrol', 'electric', 'hybrid') NOT NULL DEFAULT 'diesel',
    capacity_kg DECIMAL(10,2),
    status ENUM('active', 'maintenance', 'inactive', 'on_trip') NOT NULL DEFAULT 'active',
    current_lat DECIMAL(10,7),
    current_lng DECIMAL(10,7),
    current_location VARCHAR(255),
    odometer_km DECIMAL(12,2) NOT NULL DEFAULT 0,
    fuel_level_pct DECIMAL(5,2) DEFAULT 100,
    last_service_date DATE,
    next_service_km DECIMAL(12,2),
    insurance_expiry DATE,
    registration_expiry DATE,
    assigned_user_id INT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (assigned_user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Drivers table
CREATE TABLE IF NOT EXISTS drivers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    license_number VARCHAR(40) NOT NULL UNIQUE,
    license_expiry DATE NOT NULL,
    license_category VARCHAR(20) NOT NULL,
    status ENUM('available', 'on_trip', 'off_duty', 'suspended') NOT NULL DEFAULT 'available',
    rating DECIMAL(3,2) DEFAULT 5.00,
    total_trips INT NOT NULL DEFAULT 0,
    emergency_contact VARCHAR(120),
    emergency_phone VARCHAR(20),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Trips table
CREATE TABLE IF NOT EXISTS trips (
    id INT AUTO_INCREMENT PRIMARY KEY,
    trip_code VARCHAR(20) NOT NULL UNIQUE,
    vehicle_id INT NOT NULL,
    driver_id INT NOT NULL,
    origin VARCHAR(255) NOT NULL,
    destination VARCHAR(255) NOT NULL,
    origin_lat DECIMAL(10,7),
    origin_lng DECIMAL(10,7),
    dest_lat DECIMAL(10,7),
    dest_lng DECIMAL(10,7),
    cargo_description VARCHAR(255),
    cargo_weight_kg DECIMAL(10,2),
    status ENUM('scheduled', 'in_progress', 'completed', 'cancelled') NOT NULL DEFAULT 'scheduled',
    scheduled_start DATETIME,
    actual_start DATETIME,
    actual_end DATETIME,
    distance_km DECIMAL(10,2),
    fuel_used_liters DECIMAL(10,2),
    notes TEXT,
    created_by INT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Maintenance records
CREATE TABLE IF NOT EXISTS maintenance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    maintenance_type ENUM('routine', 'repair', 'inspection', 'tire', 'oil_change', 'brake', 'other') NOT NULL,
    description TEXT NOT NULL,
    cost_rwf DECIMAL(12,2) NOT NULL DEFAULT 0,
    odometer_at_service DECIMAL(12,2),
    service_date DATE NOT NULL,
    next_service_date DATE,
    service_provider VARCHAR(120),
    status ENUM('scheduled', 'in_progress', 'completed') NOT NULL DEFAULT 'scheduled',
    created_by INT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Fuel logs
CREATE TABLE IF NOT EXISTS fuel_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    driver_id INT,
    liters DECIMAL(10,2) NOT NULL,
    cost_rwf DECIMAL(12,2) NOT NULL,
    odometer_km DECIMAL(12,2) NOT NULL,
    fuel_station VARCHAR(120),
    location VARCHAR(255),
    logged_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by INT,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Alerts
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alert_type ENUM('maintenance', 'fuel', 'insurance', 'license', 'speed', 'geofence', 'ai_prediction', 'system') NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical') NOT NULL DEFAULT 'medium',
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    vehicle_id INT,
    driver_id INT,
    trip_id INT,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    resolved_by INT,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE,
    FOREIGN KEY (resolved_by) REFERENCES users(id) ON DELETE SET NULL
);

-- AI insights
CREATE TABLE IF NOT EXISTS ai_insights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    insight_type ENUM('maintenance_prediction', 'fuel_anomaly', 'route_optimization', 'driver_behavior', 'fleet_health', 'cost_saving') NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    confidence_score DECIMAL(5,2) NOT NULL,
    impact_level ENUM('low', 'medium', 'high') NOT NULL DEFAULT 'medium',
    vehicle_id INT,
    driver_id INT,
    recommendation TEXT,
    is_actioned BOOLEAN NOT NULL DEFAULT FALSE,
    generated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE
);

-- GPS tracking history
CREATE TABLE IF NOT EXISTS gps_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    trip_id INT,
    latitude DECIMAL(10,7) NOT NULL,
    longitude DECIMAL(10,7) NOT NULL,
    speed_kmh DECIMAL(6,2) DEFAULT 0,
    heading DECIMAL(5,2),
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE SET NULL,
    INDEX idx_vehicle_time (vehicle_id, recorded_at)
);

-- Activity log for audit
CREATE TABLE IF NOT EXISTS activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INT,
    details TEXT,
    ip_address VARCHAR(45),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Indexes for performance
CREATE INDEX idx_vehicles_status ON vehicles(status);
CREATE INDEX idx_trips_status ON trips(status);
CREATE INDEX idx_alerts_unread ON alerts(is_read, is_resolved);
CREATE INDEX idx_ai_insights_type ON ai_insights(insight_type);
