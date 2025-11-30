from supabase import create_client, Client
import os
from datetime import date, datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SupabaseClient:
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        self.supabase: Client = create_client(url, key)
    
    def log_event(self, event_type: str, description: str):
        """Log system event"""
        try:
            self.supabase.table("system_logs").insert({
                "event_type": event_type,
                "description": description
            }).execute()
        except Exception as e:
            print(f"Failed to log event: {e}")
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        result = self.supabase.table("users").select("*").eq("username", username).execute()
        return result.data[0] if result.data else None
    
    def is_working_day(self, check_date: date) -> bool:
        """Check if date is working day (not Sunday or holiday)"""
        result = self.supabase.rpc("is_working_day", {"check_date": check_date.isoformat()}).execute()
        return result.data if result.data is not None else True
    
    def insert_student(self, student_data: Dict) -> Dict:
        """Insert a new student"""
        result = self.supabase.table("students").insert(student_data).execute()
        self.log_event("STUDENT_CREATED", f"Student {student_data['student_id']} created")
        return result.data[0] if result.data else None
    
    def update_student(self, student_id: str, student_data: Dict) -> Dict:
        """Update student"""
        result = self.supabase.table("students").update(student_data).eq("student_id", student_id).execute()
        self.log_event("STUDENT_UPDATED", f"Student {student_id} updated")
        return result.data[0] if result.data else None
    
    def delete_student(self, student_id: str) -> bool:
        """Delete student"""
        result = self.supabase.table("students").delete().eq("student_id", student_id).execute()
        self.log_event("STUDENT_DELETED", f"Student {student_id} deleted")
        return len(result.data) > 0
    
    def get_all_students(self) -> List[Dict]:
        """Get all students"""
        result = self.supabase.table("students").select("*").order("name").execute()
        return result.data or []
    
    def get_student(self, student_id: str) -> Optional[Dict]:
        """Get student by ID"""
        result = self.supabase.table("students").select("*").eq("student_id", student_id).execute()
        return result.data[0] if result.data else None
    
    def mark_attendance(self, student_id: str, attendance_date: date, status: str, marked_by: str) -> Dict:
        """Mark student attendance"""
        attendance_data = {
            "student_id": student_id,
            "date": attendance_date.isoformat(),
            "status": status,
            "marked_by": marked_by
        }
        result = self.supabase.table("attendance").upsert(attendance_data).execute()
        self.log_event("ATTENDANCE_MARKED", f"Student {student_id} marked {status} by {marked_by}")
        return result.data[0] if result.data else None
    
    def get_daily_attendance(self, attendance_date: date) -> List[Dict]:
        """Get daily attendance report"""
        try:
            result = self.supabase.table("attendance")\
                .select("*, students(name, class, bus_number)")\
                .eq("date", attendance_date.isoformat())\
                .execute()
            
            attendance_list = []
            for record in result.data or []:
                attendance_list.append({
                    "student_id": record["student_id"],
                    "name": record["students"]["name"],
                    "class": record["students"]["class"],
                    "bus_number": record["students"]["bus_number"],
                    "status": record["status"]
                })
            
            return attendance_list
        except Exception as e:
            print(f"Error getting daily attendance: {e}")
            return []
    
    def get_absent_students(self, attendance_date: date) -> List[Dict]:
        """Get students marked absent"""
        result = self.supabase.table("attendance")\
            .select("*, students(name, class, bus_number, parent_phone)")\
            .eq("date", attendance_date.isoformat())\
            .eq("status", "absent")\
            .execute()
        return result.data or []
    
    def get_bus_summary(self, attendance_date: date) -> List[Dict]:
        """Get attendance summary by bus"""
        result = self.supabase.table("students")\
            .select("bus_number, attendance!inner(status)")\
            .eq("attendance.date", attendance_date.isoformat())\
            .execute()
        
        bus_summary = {}
        for record in result.data or []:
            bus = record["bus_number"]
            if bus not in bus_summary:
                bus_summary[bus] = {"bus_number": bus, "present": 0, "absent": 0}
            
            if record["attendance"]["status"] == "present":
                bus_summary[bus]["present"] += 1
            else:
                bus_summary[bus]["absent"] += 1
        
        return list(bus_summary.values())
    
    def insert_parent_alert(self, student_id: str, message: str) -> Dict:
        """Insert parent alert"""
        alert_data = {
            "student_id": student_id,
            "message": message,
            "channel": "whatsapp"
        }
        result = self.supabase.table("parent_alerts").insert(alert_data).execute()
        self.log_event("ALERT_SENT", f"Alert sent for student {student_id}")
        return result.data[0] if result.data else None
    
    def add_holiday(self, holiday_date: date, reason: str) -> Dict:
        """Add holiday"""
        holiday_data = {
            "date": holiday_date.isoformat(),
            "reason": reason
        }
        result = self.supabase.table("holidays").insert(holiday_data).execute()
        self.log_event("HOLIDAY_ADDED", f"Holiday added for {holiday_date}: {reason}")
        return result.data[0] if result.data else None
    
    def get_holidays(self) -> List[Dict]:
        """Get all holidays"""
        result = self.supabase.table("holidays").select("*").order("date").execute()
        return result.data or []
    
    def get_parent_alert_history(self, student_id: str = None) -> List[Dict]:
        """Get parent alert history"""
        query = self.supabase.table("parent_alerts").select("*, students(name, class)")
        if student_id:
            query = query.eq("student_id", student_id)
        result = query.order("timestamp", desc=True).execute()
        return result.data or []
    
    def get_monthly_missing_report(self, year: int, month: int) -> List[Dict]:
        """Get monthly missing student report"""
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        result = self.supabase.table("attendance")\
            .select("student_id, students(name, class, bus_number)")\
            .eq("status", "absent")\
            .gte("date", start_date.isoformat())\
            .lt("date", end_date.isoformat())\
            .execute()
        
        absence_count = {}
        for record in result.data or []:
            student_id = record["student_id"]
            if student_id not in absence_count:
                absence_count[student_id] = {
                    "student_id": student_id,
                    "name": record["students"]["name"],
                    "class": record["students"]["class"],
                    "bus_number": record["students"]["bus_number"],
                    "absent_days": 0
                }
            absence_count[student_id]["absent_days"] += 1
        
        return [student for student in absence_count.values() if student["absent_days"] > 3]