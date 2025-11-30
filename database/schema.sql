-- Users table for authentication
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'bus_attendant')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Students table
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    class VARCHAR(20) NOT NULL,
    bus_number VARCHAR(20) NOT NULL,
    qr_value VARCHAR(255) NOT NULL,
    photo_url VARCHAR(255),
    parent_phone VARCHAR(10),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Attendance table
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    status VARCHAR(10) NOT NULL CHECK (status IN ('present', 'absent')),
    marked_by VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    UNIQUE(student_id, date)
);

-- Parent alerts table
CREATE TABLE IF NOT EXISTS parent_alerts (
    alert_id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    message TEXT NOT NULL,
    channel VARCHAR(20) DEFAULT 'whatsapp',
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- System logs table
CREATE TABLE IF NOT EXISTS system_logs (
    log_id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    event_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL
);

-- Holidays table
CREATE TABLE IF NOT EXISTS holidays (
    id SERIAL PRIMARY KEY,
    date DATE UNIQUE NOT NULL,
    reason VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_attendance_student_date ON attendance(student_id, date);
CREATE INDEX IF NOT EXISTS idx_parent_alerts_student ON parent_alerts(student_id);
CREATE INDEX IF NOT EXISTS idx_system_logs_timestamp ON system_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_holidays_date ON holidays(date);

-- Function to check if date is holiday or Sunday
CREATE OR REPLACE FUNCTION is_working_day(check_date DATE)
RETURNS BOOLEAN AS $$
BEGIN
    -- Check if Sunday
    IF EXTRACT(DOW FROM check_date) = 0 THEN
        RETURN FALSE;
    END IF;
    
    -- Check if holiday
    IF EXISTS (SELECT 1 FROM holidays WHERE date = check_date) THEN
        RETURN FALSE;
    END IF;
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Function to get daily attendance report
CREATE OR REPLACE FUNCTION get_daily_attendance_report(target_date DATE)
RETURNS TABLE (
    student_id VARCHAR(50),
    name VARCHAR(100),
    class VARCHAR(20),
    bus_number VARCHAR(20),
    status VARCHAR(10)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.student_id,
        s.name,
        s.class,
        s.bus_number,
        COALESCE(a.status, 'absent') as status
    FROM students s
    LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = target_date
    ORDER BY s.bus_number, s.class, s.name;
END;
$$ LANGUAGE plpgsql;

-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE students ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE parent_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE system_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE holidays ENABLE ROW LEVEL SECURITY;

-- Create policies
CREATE POLICY "Allow all operations for service role" ON users FOR ALL USING (true);
CREATE POLICY "Allow all operations for service role" ON students FOR ALL USING (true);
CREATE POLICY "Allow all operations for service role" ON attendance FOR ALL USING (true);
CREATE POLICY "Allow all operations for service role" ON parent_alerts FOR ALL USING (true);
CREATE POLICY "Allow all operations for service role" ON system_logs FOR ALL USING (true);
CREATE POLICY "Allow all operations for service role" ON holidays FOR ALL USING (true);

-- Insert default admin user (password: admin123)
INSERT INTO users (username, password_hash, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3QJflLxQjm', 'admin')
ON CONFLICT (username) DO NOTHING;

-- Sample data
INSERT INTO students (student_id, name, class, bus_number, qr_value, parent_phone) VALUES
('STU001', 'Rahul Sharma', '10A', 'BUS001', 'QR001', '9876543210'),
('STU002', 'Priya Patel', '9B', 'BUS001', 'QR002', '8765432109'),
('STU003', 'Amit Kumar', '11A', 'BUS002', 'QR003', '7654321098')
ON CONFLICT (student_id) DO NOTHING;