import csv
import qrcode
import uuid
from database import SupabaseClient
from dotenv import load_dotenv
import os

load_dotenv()
db = SupabaseClient()

def import_students_from_csv(csv_file):
    """Import students from CSV file and generate QR codes"""
    
    os.makedirs("qr_codes", exist_ok=True)
    
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            student_id = row['student_id']
            name = row['name']
            class_name = row['class']
            bus_number = row['bus_number']
            parent_phone = row.get('parent_phone', '')
            
            # Generate QR value
            qr_value = f"QR_{student_id}_{uuid.uuid4().hex[:8]}"
            
            # Create QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(qr_value)
            qr.make(fit=True)
            
            # Save QR image
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(f"qr_codes/{student_id}_qr.png")
            
            # Save to database
            student_data = {
                "student_id": student_id,
                "name": name,
                "class": class_name,
                "bus_number": bus_number,
                "qr_value": qr_value,
                "parent_phone": parent_phone if parent_phone else None
            }
            
            try:
                db.insert_student(student_data)
                print(f"✅ {name} - QR: {qr_value}")
            except Exception as e:
                print(f"❌ Error with {name}: {e}")

# Create sample CSV
def create_sample_csv():
    """Create a sample CSV file"""
    sample_data = [
        {"student_id": "STU007", "name": "Arjun Sharma", "class": "10A", "bus_number": "BUS001", "parent_phone": "9876543210"},
        {"student_id": "STU008", "name": "Kavya Reddy", "class": "9B", "bus_number": "BUS002", "parent_phone": "8765432109"},
        {"student_id": "STU009", "name": "Rohit Gupta", "class": "8A", "bus_number": "BUS001", "parent_phone": "7654321098"}
    ]
    
    with open('students.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['student_id', 'name', 'class', 'bus_number', 'parent_phone'])
        writer.writeheader()
        writer.writerows(sample_data)
    
    print("Sample CSV created: students.csv")

if __name__ == "__main__":
    # Create sample CSV first
    create_sample_csv()
    
    # Then import from CSV
    import_students_from_csv('students.csv')