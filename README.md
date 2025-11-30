# School Bus Round-Trip Attendance & Safety Alert System

A comprehensive system to ensure student safety by tracking bus boarding in the morning and return in the evening, with automatic alerts for missing students.

## 🔶 SYSTEM OVERVIEW

This system ensures that any student who boards a school bus in the morning must also return by the same bus in the evening. If a student boards in the morning but doesn't board in the evening, the system automatically alerts parents and school authorities.

### Key Features
- **QR Code Based Tracking**: Each student has a unique QR code
- **Real-time Scanning**: Morning and evening boarding scans
- **Automatic Alerts**: SMS/Email/WhatsApp notifications for missing students
- **Admin Dashboard**: Real-time monitoring and reporting
- **Multi-device Support**: Web scanner and dedicated hardware scanner

## 🔶 TECHNOLOGY STACK

- **Database**: Supabase (PostgreSQL with RLS)
- **Backend**: Python FastAPI
- **Frontend**: HTML/JavaScript with Bootstrap
- **QR Scanning**: OpenCV + PyZbar (Python) / ZXing (JavaScript)
- **Alerts**: Twilio (SMS/WhatsApp) + SendGrid (Email)
- **Hardware**: Raspberry Pi or laptop with webcam

## 🔶 PROJECT STRUCTURE

```
bus_attendance/
├── backend/                    # Python FastAPI backend
│   ├── main.py                # Main API application
│   ├── database.py            # Supabase client
│   ├── alerts.py              # Alert management
│   ├── qr_generator.py        # QR code generation
│   ├── scheduler.py           # Alert scheduler
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/                   # Web interface
│   ├── index.html             # Main dashboard
│   └── app.js                 # JavaScript application
├── qr_scanner/                # Hardware QR scanner
│   ├── scanner.py             # OpenCV QR scanner
│   └── requirements.txt       # Scanner dependencies
├── database/                   # Database setup
│   └── schema.sql             # Complete database schema
├── docs/                      # Documentation
│   └── deployment_guide.md    # Deployment instructions
└── README.md                  # This file
```

## 🔶 QUICK START

### 1. Database Setup
1. Create Supabase project at [supabase.com](https://supabase.com)
2. Run the SQL schema from `database/schema.sql`
3. Note your project URL and API keys

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase and alert service credentials
python main.py
```

### 3. Frontend Setup
```bash
cd frontend
# Open index.html in browser or serve with HTTP server
python -m http.server 8080
```

### 4. QR Scanner Setup
```bash
cd qr_scanner
pip install -r requirements.txt
python scanner.py --api-url http://localhost:8000
```

## 🔶 SYSTEM WORKFLOW

1. **Student Registration**: Students are registered with QR codes generated
2. **Morning Boarding**: Students scan QR codes when boarding the bus
3. **Evening Boarding**: Students scan QR codes when boarding return bus
4. **Missing Student Detection**: System compares morning vs evening scans
5. **Alert Generation**: Automatic alerts sent to parents and school admin
6. **Dashboard Monitoring**: Real-time view of all activities

## 🔶 API ENDPOINTS

- `POST /scan` - Process QR code scan
- `GET /dashboard` - Get dashboard data
- `POST /students` - Create new student
- `GET /students/{id}` - Get student details
- `POST /generate-alerts` - Manually trigger alerts

## 🔶 CONFIGURATION

### Environment Variables (.env)
```env
# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SUPABASE_SERVICE_KEY=your_service_key

# Alerts
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
SENDGRID_API_KEY=your_sendgrid_key

# System
EVENING_CUTOFF_TIME=17:00
SCHOOL_NAME=Your School Name
ADMIN_PHONE=+1234567890
```

## 🔶 DEPLOYMENT

See `docs/deployment_guide.md` for complete deployment instructions including:
- Server setup and configuration
- Raspberry Pi scanner setup
- SSL certificate installation
- Monitoring and maintenance

## 🔶 FEATURES IN DETAIL

### QR Code Generation
- Unique QR codes for each student
- Contains student ID, name, class, section, bus number
- Printable bus pass format with school branding

### Real-time Scanning
- OpenCV-based scanner for hardware devices
- Web-based scanner using device camera
- Duplicate scan prevention
- Visual and audio feedback

### Alert System
- SMS alerts via Twilio
- Email alerts via SendGrid
- WhatsApp messaging support
- Customizable alert messages
- Admin notifications

### Dashboard Features
- Morning/evening scan lists
- Missing student alerts
- Bus-wise summary
- Real-time updates
- Export capabilities

## 🔶 SECURITY FEATURES

- Row Level Security (RLS) in Supabase
- API key authentication
- HTTPS encryption
- Input validation and sanitization
- Audit logging

## 🔶 HARDWARE REQUIREMENTS

### Bus Scanner Device
- Raspberry Pi 4 (recommended) or laptop
- USB webcam or Pi camera module
- Stable internet connection
- Power supply and mounting hardware

### Server Requirements
- 2GB RAM minimum
- 20GB storage
- Linux server (Ubuntu recommended)
- Public IP or domain name

## 🔶 SUPPORT & MAINTENANCE

### Monitoring
- System health checks
- Alert delivery monitoring
- Database performance tracking
- Error logging and reporting

### Backup Strategy
- Automated database backups via Supabase
- Application code backups
- Configuration file backups
- Recovery procedures

## 🔶 TROUBLESHOOTING

### Common Issues
1. **Camera not detected**: Check camera permissions and drivers
2. **QR codes not scanning**: Verify lighting and focus
3. **Alerts not sending**: Check API credentials and network
4. **Database connection**: Verify Supabase configuration

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export DEBUG=1
```

## 🔶 CONTRIBUTING

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## 🔶 LICENSE

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔶 CONTACT

For support or questions:
- Email: support@yourschool.com
- Phone: +1234567890
- Documentation: See `docs/` folder

---

**⚠️ IMPORTANT SAFETY NOTE**: This system is designed to enhance student safety but should not replace proper supervision and safety protocols. Always have backup procedures in place.