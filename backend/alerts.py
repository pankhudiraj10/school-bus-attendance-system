import os
from twilio.rest import Client as TwilioClient
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import requests

class AlertManager:
    def __init__(self):
        # Twilio configuration
        self.twilio_client = None
        if os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"):
            self.twilio_client = TwilioClient(
                os.getenv("TWILIO_ACCOUNT_SID"),
                os.getenv("TWILIO_AUTH_TOKEN")
            )
        
        # SendGrid configuration
        self.sendgrid_client = None
        if os.getenv("SENDGRID_API_KEY"):
            self.sendgrid_client = SendGridAPIClient(api_key=os.getenv("SENDGRID_API_KEY"))
        
        self.from_email = os.getenv("FROM_EMAIL", "alerts@school.com")
        self.twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        self.school_name = os.getenv("SCHOOL_NAME", "School")
    
    def send_sms(self, to_phone: str, message: str) -> bool:
        """Send SMS alert using Twilio"""
        try:
            if not self.twilio_client or not self.twilio_phone:
                print("Twilio not configured")
                return False
            
            message = self.twilio_client.messages.create(
                body=f"[{self.school_name}] {message}",
                from_=self.twilio_phone,
                to=to_phone
            )
            
            print(f"SMS sent successfully to {to_phone}: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Error sending SMS to {to_phone}: {e}")
            return False
    
    def send_email(self, to_email: str, subject: str, message: str) -> bool:
        """Send email alert using SendGrid"""
        try:
            if not self.sendgrid_client:
                print("SendGrid not configured")
                return False
            
            mail = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=f"[{self.school_name}] {subject}",
                html_content=f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #d32f2f;">🚨 School Bus Alert</h2>
                    <p style="font-size: 16px; line-height: 1.5;">{message}</p>
                    <hr style="margin: 20px 0;">
                    <p style="color: #666; font-size: 14px;">
                        This is an automated alert from {self.school_name} Bus Attendance System.<br>
                        Time: {self._get_current_time()}<br>
                        If you have any questions, please contact the school immediately.
                    </p>
                </div>
                """
            )
            
            response = self.sendgrid_client.send(mail)
            print(f"Email sent successfully to {to_email}: {response.status_code}")
            return True
            
        except Exception as e:
            print(f"Error sending email to {to_email}: {e}")
            return False
    
    def send_whatsapp(self, to_phone: str, message: str) -> bool:
        """Send WhatsApp message using Twilio WhatsApp API"""
        try:
            if not self.twilio_client:
                print("Twilio not configured for WhatsApp")
                return False
            
            message = self.twilio_client.messages.create(
                body=f"[{self.school_name}] {message}",
                from_=f"whatsapp:{self.twilio_phone}",
                to=f"whatsapp:{to_phone}"
            )
            
            print(f"WhatsApp sent successfully to {to_phone}: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Error sending WhatsApp to {to_phone}: {e}")
            return False
    
    def _get_current_time(self) -> str:
        """Get current time formatted"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def send_bulk_alert(self, recipients: list, message: str, alert_type: str = "sms"):
        """Send bulk alerts to multiple recipients"""
        results = []
        
        for recipient in recipients:
            if alert_type == "sms":
                success = self.send_sms(recipient, message)
            elif alert_type == "email":
                success = self.send_email(recipient, "Bus Alert", message)
            elif alert_type == "whatsapp":
                success = self.send_whatsapp(recipient, message)
            else:
                success = False
            
            results.append({
                "recipient": recipient,
                "success": success,
                "type": alert_type
            })
        
        return results