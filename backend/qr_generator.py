import qrcode
import json
import os
from PIL import Image, ImageDraw, ImageFont
from typing import Dict

class QRGenerator:
    def __init__(self):
        self.qr_codes_dir = "qr_codes"
        os.makedirs(self.qr_codes_dir, exist_ok=True)
    
    def generate_qr_code(self, student_id: str, qr_data: Dict) -> str:
        """Generate QR code for student"""
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)
        
        # Create QR code image
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # Create bus pass with QR code
        pass_img = self.create_bus_pass(qr_img, qr_data)
        
        # Save image
        filename = f"{student_id}_bus_pass.png"
        filepath = os.path.join(self.qr_codes_dir, filename)
        pass_img.save(filepath)
        
        return filepath
    
    def create_bus_pass(self, qr_img: Image, student_data: Dict) -> Image:
        """Create a formatted bus pass with QR code"""
        # Create pass background
        pass_width, pass_height = 400, 600
        pass_img = Image.new('RGB', (pass_width, pass_height), 'white')
        draw = ImageDraw.Draw(pass_img)
        
        try:
            title_font = ImageFont.truetype("arial.ttf", 24)
            text_font = ImageFont.truetype("arial.ttf", 16)
        except:
            title_font = ImageFont.load_default()
            text_font = ImageFont.load_default()
        
        # School header
        school_name = os.getenv("SCHOOL_NAME", "School Bus Pass")
        draw.text((pass_width//2, 30), school_name, fill='black', font=title_font, anchor="mm")
        draw.text((pass_width//2, 60), "Bus Attendance Pass", fill='blue', font=text_font, anchor="mm")
        
        # Student info
        y_pos = 100
        info_items = [
            f"Name: {student_data.get('name', '')}",
            f"ID: {student_data.get('student_id', '')}",
            f"Class: {student_data.get('class', '')} - {student_data.get('section', '')}",
            f"Bus: {student_data.get('bus_number', '')}"
        ]
        
        for item in info_items:
            draw.text((20, y_pos), item, fill='black', font=text_font)
            y_pos += 30
        
        # Add QR code
        qr_size = 200
        qr_resized = qr_img.resize((qr_size, qr_size))
        qr_x = (pass_width - qr_size) // 2
        qr_y = y_pos + 20
        pass_img.paste(qr_resized, (qr_x, qr_y))
        
        # Instructions
        draw.text((pass_width//2, qr_y + qr_size + 30), "Scan when boarding bus", 
                 fill='red', font=text_font, anchor="mm")
        
        return pass_img