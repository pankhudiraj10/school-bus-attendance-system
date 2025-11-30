import qrcode
import uuid
import os
import glob
from database import SupabaseClient
from dotenv import load_dotenv

load_dotenv()
db = SupabaseClient()

def delete_old_qr_codes():
    """Delete all existing QR code files"""
    qr_files = glob.glob("qr_codes/*.png")
    for file in qr_files:
        os.remove(file)
        print(f"🗑️ Deleted: {file}")
    print(f"✅ Deleted {len(qr_files)} old QR code files")

def generate_new_qr_for_student(student):
    """Generate new QR code for existing student"""
    student_id = student["student_id"]
    
    # Generate new unique QR value
    new_qr_value = f"QR_{student_id}_{uuid.uuid4().hex[:8]}"
    
    # Create QR code image
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(new_qr_value)
    qr.make(fit=True)
    
    # Save QR code image
    img = qr.make_image(fill_color="black", back_color="white")
    qr_filename = f"qr_codes/{student_id}_qr.png"
    img.save(qr_filename)
    
    # Update student in database with new QR value
    try:
        db.update_student(student_id, {"qr_value": new_qr_value})
        print(f"✅ {student['name']} - New QR: {new_qr_value}")
        return new_qr_value
    except Exception as e:
        print(f"❌ Error updating {student['name']}: {e}")
        return None

def regenerate_all_qr_codes():
    """Regenerate QR codes for all students in database"""
    
    # Create QR codes directory
    os.makedirs("qr_codes", exist_ok=True)
    
    # Delete old QR code files
    delete_old_qr_codes()
    
    # Get all students from database
    try:
        students = db.get_all_students()
        print(f"📋 Found {len(students)} students in database")
        
        if len(students) == 0:
            print("❌ No students found in database")
            return
        
        # Generate new QR codes for each student
        success_count = 0
        for student in students:
            if generate_new_qr_for_student(student):
                success_count += 1
        
        print(f"\n🎉 Successfully regenerated QR codes for {success_count}/{len(students)} students")
        print(f"📁 QR code images saved in: qr_codes/")
        
    except Exception as e:
        print(f"❌ Error getting students from database: {e}")

if __name__ == "__main__":
    print("🔄 Regenerating QR codes for all students...")
    regenerate_all_qr_codes()