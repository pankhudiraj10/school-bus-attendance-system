from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from datetime import datetime, date
import uuid
from dotenv import load_dotenv

from database import SupabaseClient
from alerts import AlertManager
from auth import AuthManager, get_current_user, require_admin, require_auth
from validation import validate_phone_or_raise

load_dotenv()

app = FastAPI(title="School Bus Attendance System", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = SupabaseClient()
alert_manager = AlertManager()
auth_manager = AuthManager()

class LoginRequest(BaseModel):
    username: str
    password: str

class StudentCreate(BaseModel):
    student_id: str
    name: str
    class_name: str
    bus_number: str
    parent_phone: Optional[str] = None
    photo_url: Optional[str] = None

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    class_name: Optional[str] = None
    bus_number: Optional[str] = None
    parent_phone: Optional[str] = None
    photo_url: Optional[str] = None

class AttendanceRequest(BaseModel):
    student_id: str
    qr_value: str

class HolidayRequest(BaseModel):
    date: str
    reason: str

@app.get("/")
async def root():
    return {"message": "School Bus Attendance System API", "status": "running"}

@app.post("/auth/login")
async def login(request: LoginRequest):
    """User login"""
    user = auth_manager.authenticate_user(request.username, request.password)
    if not user:
        db.log_event("LOGIN_FAILED", f"Failed login attempt for {request.username}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = auth_manager.create_access_token({"sub": user["username"], "role": user["role"]})
    db.log_event("LOGIN_SUCCESS", f"User {request.username} logged in")
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"username": user["username"], "role": user["role"]}
    }

@app.get("/dashboard")
async def get_dashboard():
    """Get dashboard data"""
    try:
        today = date.today()
        print(f"Dashboard requested for date: {today}")
        
        # Get real attendance data from database
        attendance = db.get_daily_attendance(today)
        print(f"Attendance data: {attendance}")
        
        bus_summary = db.get_bus_summary(today)
        print(f"Bus summary: {bus_summary}")
        
        absent_students = db.get_absent_students(today)
        print(f"Absent students: {absent_students}")
        
        return {
            "attendance": attendance,
            "bus_summary": bus_summary,
            "absent_students": absent_students,
            "is_working_day": True,
            "debug_date": today.isoformat()
        }
    except Exception as e:
        print(f"Dashboard error: {e}")
        return {
            "attendance": [],
            "bus_summary": [],
            "absent_students": [],
            "is_working_day": True,
            "error": str(e)
        }

@app.post("/attendance/mark")
async def mark_attendance(request: AttendanceRequest):
    """Mark student attendance via QR scan"""
    try:
        today = date.today()
        print(f"Marking attendance for {request.student_id} on {today}")
        
        # Get student details
        student = db.get_student(request.student_id)
        if not student:
            print(f"Student not found: {request.student_id}")
            raise HTTPException(status_code=404, detail="Student not found")
        
        print(f"Student found: {student['name']}")
        
        # Verify QR code
        if student["qr_value"] != request.qr_value:
            print(f"QR mismatch: expected {student['qr_value']}, got {request.qr_value}")
            raise HTTPException(status_code=400, detail="Invalid QR code")
        
        # Mark attendance in database
        result = db.mark_attendance(request.student_id, today, "present", "scanner")
        print(f"Attendance marked: {result}")
        
        return {
            "success": True,
            "message": f"Attendance marked for {student['name']}",
            "student_id": request.student_id,
            "student_name": student["name"],
            "date": today.isoformat()
        }
        
    except Exception as e:
        print(f"Attendance marking error: {e}")
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}")

@app.post("/students")
async def create_student(student: StudentCreate):
    """Create new student"""
    validate_phone_or_raise(student.parent_phone)
    
    qr_value = f"QR_{student.student_id}_{uuid.uuid4().hex[:8]}"
    
    # Generate QR code image
    from generate_qr import generate_qr_image
    qr_filename = generate_qr_image(student.student_id, qr_value)
    
    student_data = {
        "student_id": student.student_id,
        "name": student.name,
        "class": student.class_name,
        "bus_number": student.bus_number,
        "qr_value": qr_value,
        "parent_phone": student.parent_phone,
        "photo_url": student.photo_url
    }
    
    try:
        result = db.insert_student(student_data)
        return {
            "success": True,
            "message": "Student created successfully",
            "student": result,
            "qr_value": qr_value,
            "qr_image": qr_filename
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/students/{student_id}")
async def update_student(student_id: str, student: StudentUpdate, current_user: dict = Depends(require_admin)):
    """Update student (Admin only)"""
    validate_phone_or_raise(student.parent_phone)
    
    update_data = {k: v for k, v in student.dict().items() if v is not None}
    if "class_name" in update_data:
        update_data["class"] = update_data.pop("class_name")
    
    try:
        result = db.update_student(student_id, update_data)
        if not result:
            raise HTTPException(status_code=404, detail="Student not found")
        return {"success": True, "message": "Student updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/students/{student_id}")
async def delete_student(student_id: str, current_user: dict = Depends(require_admin)):
    """Delete student (Admin only)"""
    success = db.delete_student(student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"success": True, "message": "Student deleted successfully"}

@app.get("/students")
async def get_all_students():
    """Get all students"""
    try:
        students = db.get_all_students()
        return {"students": students}
    except Exception as e:
        return {"students": [], "error": str(e)}

@app.get("/students/{student_id}")
async def get_student(student_id: str, current_user: dict = Depends(require_auth)):
    """Get student details"""
    student = db.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.post("/students/{student_id}/regenerate-qr")
async def regenerate_qr(student_id: str, current_user: dict = Depends(require_admin)):
    """Regenerate QR code (Admin only)"""
    student = db.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    new_qr = f"QR_{student_id}_{uuid.uuid4().hex[:8]}"
    db.update_student(student_id, {"qr_value": new_qr})
    
    return {
        "success": True,
        "message": "QR code regenerated",
        "new_qr_value": new_qr
    }

@app.post("/holidays")
async def add_holiday(holiday: HolidayRequest, current_user: dict = Depends(require_admin)):
    """Add holiday (Admin only)"""
    try:
        holiday_date = datetime.strptime(holiday.date, "%Y-%m-%d").date()
        result = db.add_holiday(holiday_date, holiday.reason)
        return {"success": True, "message": "Holiday added successfully"}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/holidays")
async def get_holidays(current_user: dict = Depends(require_auth)):
    """Get all holidays"""
    holidays = db.get_holidays()
    return {"holidays": holidays}

@app.get("/reports/daily/{date}")
async def get_daily_report(date: str, current_user: dict = Depends(require_admin)):
    """Get daily attendance report (Admin only)"""
    try:
        report_date = datetime.strptime(date, "%Y-%m-%d").date()
        report = db.get_daily_attendance(report_date)
        return {"date": date, "report": report}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

@app.get("/reports/monthly/{year}/{month}")
async def get_monthly_report(year: int, month: int, current_user: dict = Depends(require_admin)):
    """Get monthly missing student report (Admin only)"""
    report = db.get_monthly_missing_report(year, month)
    return {"year": year, "month": month, "missing_students": report}

@app.get("/reports/alerts")
async def get_alert_history(student_id: str = None, current_user: dict = Depends(require_admin)):
    """Get parent alert history (Admin only)"""
    alerts = db.get_parent_alert_history(student_id)
    return {"alerts": alerts}

@app.post("/alerts/send-missing")
async def send_missing_alerts(background_tasks: BackgroundTasks, current_user: dict = Depends(require_auth)):
    """Send alerts for absent students"""
    background_tasks.add_task(check_and_send_alerts)
    return {"message": "Alert process started"}

async def check_and_send_alerts():
    """Background task to send alerts for absent students"""
    try:
        today = date.today()
        absent_students = db.get_absent_students(today)
        
        for record in absent_students:
            student = record["students"]
            if student["parent_phone"]:
                message = f"Your child {student['name']} was marked absent from school bus today. Please contact school if this is incorrect."
                
                success = alert_manager.send_whatsapp(f"+91{student['parent_phone']}", message)
                if success:
                    db.insert_parent_alert(record["student_id"], message)
                
    except Exception as e:
        db.log_event("ALERT_ERROR", f"Error sending alerts: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)