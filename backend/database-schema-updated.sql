-- Updated Database schema for XAI-MedTrack

-- Doctors table
CREATE TABLE IF NOT EXISTS Doctors (
  doctor_id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  name VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Patients table (updated)
CREATE TABLE IF NOT EXISTS Patients (
  patient_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_name VARCHAR(255) NOT NULL,
  age INT,
  gender ENUM('male', 'female'),
  initial_diagnosis ENUM('CN', 'MCI', 'AD') DEFAULT 'CN',
  doctor_id INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id)
);

-- MRI Scans table (updated)
CREATE TABLE IF NOT EXISTS MRI_Scans (
  scan_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_size BIGINT,
  file_type VARCHAR(50),
  data_type ENUM('Single Point', 'Longitudinal') DEFAULT 'Single Point',
  mmse_score DECIMAL(4,2),
  scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  upload_status ENUM('uploaded', 'processing', 'completed', 'failed') DEFAULT 'uploaded',
  FOREIGN KEY (patient_id) REFERENCES Patients(patient_id)
);

-- Analysis Results table (updated)
CREATE TABLE IF NOT EXISTS Analysis_Results (
  result_id INT AUTO_INCREMENT PRIMARY KEY,
  scan_id INT NOT NULL,
  predicted_diagnosis ENUM('AD', 'Normal', 'MCI'),
  confidence_score DECIMAL(5,4),
  class_probabilities JSON,
  analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  processing_time INT, -- in seconds
  FOREIGN KEY (scan_id) REFERENCES MRI_Scans(scan_id)
);

-- Hippocampal Volumes table (new)
CREATE TABLE IF NOT EXISTS Hippocampal_Volumes (
  volume_id INT AUTO_INCREMENT PRIMARY KEY,
  scan_id INT NOT NULL,
  left_hippocampus DECIMAL(10,3),
  right_hippocampus DECIMAL(10,3),
  total_volume DECIMAL(10,3) GENERATED ALWAYS AS (left_hippocampus + right_hippocampus) STORED,
  FOREIGN KEY (scan_id) REFERENCES MRI_Scans(scan_id)
);

-- XAI Visualizations table (new)
CREATE TABLE IF NOT EXISTS XAI_Visualizations (
  visualization_id INT AUTO_INCREMENT PRIMARY KEY,
  scan_id INT NOT NULL,
  visualization_path VARCHAR(500),
  explanation_text TEXT,
  feature_importance JSON,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (scan_id) REFERENCES MRI_Scans(scan_id)
);

-- Reports table (updated)
CREATE TABLE IF NOT EXISTS Reports (
  report_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  scan_id INT NOT NULL,
  report_text LONGTEXT,
  generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
  FOREIGN KEY (scan_id) REFERENCES MRI_Scans(scan_id)
);

-- Disease Progression table (new)
CREATE TABLE IF NOT EXISTS Disease_Progression (
  progression_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  scan_id_1 INT NOT NULL, -- baseline scan
  scan_id_2 INT NOT NULL, -- follow-up scan
  progression_status ENUM('Improved', 'No Change', 'Worsened'),
  volume_change_percent DECIMAL(5,2),
  time_interval_months INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
  FOREIGN KEY (scan_id_1) REFERENCES MRI_Scans(scan_id),
  FOREIGN KEY (scan_id_2) REFERENCES MRI_Scans(scan_id)
);
