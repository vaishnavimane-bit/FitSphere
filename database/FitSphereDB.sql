-- FitSphere Database Schema
CREATE DATABASE IF NOT EXISTS FitSphereDB;
USE FitSphereDB;

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS trainer_assignment;
DROP TABLE IF EXISTS plans;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS members;

CREATE TABLE members (
  member_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL,
  age INT NOT NULL,
  gender VARCHAR(10) NOT NULL,
  phone VARCHAR(15) NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL,
  password VARCHAR(120) NOT NULL,
  batch ENUM('Morning','Evening') NOT NULL DEFAULT 'Morning',
  join_date DATE NOT NULL,
  status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active'
);

CREATE TABLE trainers (
  trainer_id INT AUTO_INCREMENT PRIMARY KEY,
  trainer_name VARCHAR(80) NOT NULL,
  specialization VARCHAR(80),
  salary DECIMAL(10,2),
  phone VARCHAR(15)
);

CREATE TABLE trainer_assignment (
  assign_id INT AUTO_INCREMENT PRIMARY KEY,
  member_id INT NOT NULL,
  trainer_id INT NOT NULL,
  batch ENUM('Morning','Evening') NOT NULL,
  session_time VARCHAR(20),
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
  FOREIGN KEY (trainer_id) REFERENCES trainers(trainer_id) ON DELETE CASCADE
);

CREATE TABLE attendance (
  att_id INT AUTO_INCREMENT PRIMARY KEY,
  member_id INT NOT NULL,
  date DATE NOT NULL,
  session VARCHAR(20),
  status ENUM('Present','Absent') NOT NULL,
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);

CREATE TABLE plans (
  plan_id INT AUTO_INCREMENT PRIMARY KEY,
  plan_name VARCHAR(40) NOT NULL,
  duration VARCHAR(20),
  fee DECIMAL(10,2)
);

CREATE TABLE payments (
  payment_id INT AUTO_INCREMENT PRIMARY KEY,
  member_id INT NOT NULL,
  amount DECIMAL(10,2) NOT NULL,
  date DATE NOT NULL,
  payment_mode VARCHAR(20),
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);

-- Sample data
INSERT INTO members (name,age,gender,phone,email,password,batch,join_date,status) VALUES
('Rahul Sharma',22,'Male','9876500001','rahul@fit.com','1234','Morning','2025-01-10','Active'),
('Priya Verma',24,'Female','9876500002','priya@fit.com','1234','Evening','2025-02-05','Active'),
('Aman Singh',28,'Male','9876500003','aman@fit.com','1234','Morning','2025-03-12','Active'),
('Neha Gupta',21,'Female','9876500004','neha@fit.com','1234','Evening','2025-04-01','Inactive');

INSERT INTO trainers (trainer_name,specialization,salary,phone) VALUES
('Arjun Mehta','Strength & Conditioning',35000,'9000011111'),
('Sneha Kapoor','Yoga & Flexibility',28000,'9000022222'),
('Vikram Rao','Cardio & HIIT',32000,'9000033333');

INSERT INTO trainer_assignment (member_id,trainer_id,batch,session_time) VALUES
(1,1,'Morning','7:00 AM'),
(2,2,'Evening','6:00 PM'),
(3,3,'Morning','6:30 AM');

INSERT INTO plans (plan_name,duration,fee) VALUES
('Monthly','1 Month',1500),
('Quarterly','3 Months',4000),
('Annual','12 Months',12000);

INSERT INTO attendance (member_id,date,session,status) VALUES
(1,'2025-05-01','Morning','Present'),
(1,'2025-05-02','Morning','Present'),
(1,'2025-05-03','Morning','Absent'),
(2,'2025-05-01','Evening','Present'),
(3,'2025-05-01','Morning','Present'),
(4,'2025-05-01','Evening','Absent'),
(4,'2025-05-02','Evening','Absent');

INSERT INTO payments (member_id,amount,date,payment_mode) VALUES
(1,1500,'2025-05-01','UPI'),
(2,4000,'2025-04-15','Card'),
(3,12000,'2025-03-12','Cash');
