# Deployment Guide

## Server Setup

### 1. System Requirements
- Ubuntu 20.04+ or similar Linux distribution
- 2GB RAM minimum, 4GB recommended
- 20GB storage space
- Python 3.8+
- Node.js (for frontend serving)

### 2. Install Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install system dependencies for OpenCV
sudo apt install libgl1-mesa-glx libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1 -y

# Install Node.js (optional, for serving frontend)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y
```

### 3. Application Setup
```bash
# Clone or upload your project
cd /opt
sudo mkdir bus_attendance
sudo chown $USER:$USER bus_attendance
cd bus_attendance

# Setup backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your actual credentials
nano .env
```

### 4. Database Setup
1. Create Supabase project at https://supabase.com
2. Run the SQL from `database/schema.sql` in Supabase SQL editor
3. Note your project URL and API keys
4. Update `.env` file with Supabase credentials

### 5. Service Configuration
Create systemd service for the backend:

```bash
sudo nano /etc/systemd/system/bus-attendance.service
```

```ini
[Unit]
Description=Bus Attendance API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/bus_attendance/backend
Environment=PATH=/opt/bus_attendance/backend/venv/bin
ExecStart=/opt/bus_attendance/backend/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable bus-attendance
sudo systemctl start bus-attendance
```

### 6. Nginx Configuration
```bash
sudo apt install nginx -y
sudo nano /etc/nginx/sites-available/bus-attendance
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /opt/bus_attendance/frontend;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/bus-attendance /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Raspberry Pi Scanner Setup

### 1. Install Raspberry Pi OS
- Use Raspberry Pi Imager
- Enable SSH and set username/password
- Connect to WiFi

### 2. Setup Scanner
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip python3-venv git -y

# Clone project
git clone <your-repo-url>
cd bus_attendance/qr_scanner

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Test camera
python scanner.py --api-url http://your-server.com/api
```

### 3. Auto-start Scanner
Create systemd service:
```bash
sudo nano /etc/systemd/system/qr-scanner.service
```

```ini
[Unit]
Description=QR Scanner
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/bus_attendance/qr_scanner
Environment=PATH=/home/pi/bus_attendance/qr_scanner/venv/bin
ExecStart=/home/pi/bus_attendance/qr_scanner/venv/bin/python scanner.py --api-url http://your-server.com/api
Restart=always

[Install]
WantedBy=multi-user.target
```

## SSL Certificate Setup

### Using Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

## Monitoring and Maintenance

### 1. Log Monitoring
```bash
# API logs
sudo journalctl -u bus-attendance -f

# Scanner logs
sudo journalctl -u qr-scanner -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 2. Health Checks
Create monitoring script:
```bash
#!/bin/bash
# health_check.sh

API_URL="http://localhost:8000"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" $API_URL)

if [ $RESPONSE -eq 200 ]; then
    echo "API is healthy"
else
    echo "API is down, restarting service"
    sudo systemctl restart bus-attendance
fi
```

Add to crontab:
```bash
crontab -e
# Add: */5 * * * * /path/to/health_check.sh
```

### 3. Backup Strategy
```bash
#!/bin/bash
# backup.sh

# Backup application files
tar -czf /backup/bus_attendance_$(date +%Y%m%d).tar.gz /opt/bus_attendance

# Supabase handles database backups automatically
```

## Troubleshooting

### Common Issues

1. **Camera not detected**
   ```bash
   # Check camera
   lsusb
   v4l2-ctl --list-devices
   
   # Test with different index
   python scanner.py --camera 1
   ```

2. **API connection failed**
   ```bash
   # Check service status
   sudo systemctl status bus-attendance
   
   # Check logs
   sudo journalctl -u bus-attendance -n 50
   ```

3. **Database connection issues**
   - Verify Supabase credentials in .env
   - Check network connectivity
   - Verify RLS policies

4. **Alert delivery issues**
   - Check Twilio/SendGrid credentials
   - Verify phone numbers format (+country code)
   - Check API quotas and billing

### Performance Optimization

1. **Database Indexing**
   - Indexes are included in schema.sql
   - Monitor query performance in Supabase dashboard

2. **API Caching**
   - Consider Redis for session caching
   - Implement response caching for dashboard data

3. **Image Processing**
   - Optimize camera resolution for Pi
   - Consider hardware acceleration

## Security Considerations

1. **Network Security**
   - Use HTTPS in production
   - Configure firewall (ufw)
   - Regular security updates

2. **API Security**
   - Implement rate limiting
   - Use API keys for scanner devices
   - Monitor for suspicious activity

3. **Data Protection**
   - Regular backups
   - Encrypt sensitive data
   - Comply with privacy regulations