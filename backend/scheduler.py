import asyncio
import schedule
import time
from datetime import datetime, time as dt_time
import os
from database import SupabaseClient
from alerts import AlertManager

class AlertScheduler:
    def __init__(self):
        self.db = SupabaseClient()
        self.alert_manager = AlertManager()
        self.evening_cutoff = dt_time(
            int(os.getenv("EVENING_CUTOFF_TIME", "17:00").split(":")[0]),
            int(os.getenv("EVENING_CUTOFF_TIME", "17:00").split(":")[1])
        )
    
    def check_and_send_alerts(self):
        """Check for missing students and send alerts"""
        try:
            current_time = datetime.now().time()
            
            # Only run after evening cutoff
            if current_time < self.evening_cutoff:
                return
            
            today = datetime.now().date()
            missing_students = self.db.get_missing_students(today)
            
            for student in missing_students:
                # Check if alert already sent
                existing_alert = self.db.get_alert_for_student(student["student_id"], today)
                if existing_alert:
                    continue
                
                # Send alerts
                message = f"ALERT: {student['name']} boarded morning bus but missed return bus. Contact school immediately."
                
                alert_sent = False
                sent_via = []
                
                # Try SMS first
                if student.get("parent_phone"):
                    if self.alert_manager.send_sms(student["parent_phone"], message):
                        alert_sent = True
                        sent_via.append("sms")
                
                # Try email
                if student.get("parent_email"):
                    if self.alert_manager.send_email(
                        student["parent_email"], 
                        "Missing Return Bus Alert", 
                        message
                    ):
                        alert_sent = True
                        sent_via.append("email")
                
                # Log alert
                if alert_sent:
                    self.db.insert_alert({
                        "student_id": student["student_id"],
                        "alert_type": "missing_return",
                        "message": message,
                        "sent_to": student.get("parent_phone") or student.get("parent_email"),
                        "sent_via": ",".join(sent_via)
                    })
                    print(f"Alert sent for student {student['name']}")
                
        except Exception as e:
            print(f"Error in alert scheduler: {e}")
    
    def start_scheduler(self):
        """Start the alert scheduler"""
        # Schedule alerts every 30 minutes after cutoff time
        schedule.every(30).minutes.do(self.check_and_send_alerts)
        
        print(f"Alert scheduler started. Will check for missing students every 30 minutes after {self.evening_cutoff}")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

if __name__ == "__main__":
    scheduler = AlertScheduler()
    scheduler.start_scheduler()