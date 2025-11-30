import qrcode
import uuid
from database import SupabaseClient
from dotenv import load_dotenv

load_dotenv()
db = SupabaseClient()

def generate_qr_image(student_id, qr_value):
    """Generate QR code image file"""
    import os
    os.makedirs("qr_codes", exist_ok=True)
    
    # Create QR code image
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_value)
    qr.make(fit=True)
    
    # Save QR code image
    img = qr.make_image(fill_color="black", back_color="white")
    qr_filename = f"qr_codes/{student_id}_qr.png"
    img.save(qr_filename)
    
    print(f"✅ QR code image saved: {qr_filename}")
    return qr_filename

def create_student_with_qr(student_id, name, class_name, bus_number, parent_phone=None):
    """Create student and generate QR code"""
    
    # Generate unique QR value
    qr_value = f"QR_{student_id}_{uuid.uuid4().hex[:8]}"
    
    # Generate QR image
    qr_filename = generate_qr_image(student_id, qr_value)
    
    # Save student to database
    student_data = {
        "student_id": student_id,
        "name": name,
        "class": class_name,
        "bus_number": bus_number,
        "qr_value": qr_value,
        "parent_phone": parent_phone
    }
    
    try:
        result = db.insert_student(student_data)
        print(f"✅ Student {name} created successfully!")
        print(f"   QR Value: {qr_value}")
        print(f"   QR Image: {qr_filename}")
        return qr_value
    except Exception as e:
        print(f"❌ Error creating student: {e}")
        return None

# Create QR codes directory
import os
os.makedirs("qr_codes", exist_ok=True)

# Example: Create students
if __name__ == "__main__":
    # Add your students here
    students = [
        {"student_id": "STU004", "name": "Anita Singh", "class_name": "8A", "bus_number": "BUS001", "parent_phone": "9876543210"},
        {"student_id": "STU005", "name": "Ravi Kumar", "class_name": "7B", "bus_number": "BUS002", "parent_phone": "8765432109"},
        {"student_id": "STU006", "name": "Meera Patel", "class_name": "9A", "bus_number": "BUS001", "parent_phone": "7654321098"}
    ]
    
    for student in students:
        create_student_with_qr(**student)