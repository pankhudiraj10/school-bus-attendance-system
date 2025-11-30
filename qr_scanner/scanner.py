import cv2
import json
import requests
import argparse
from pyzbar import pyzbar
import time
from datetime import datetime

class QRScanner:
    def __init__(self, api_url="http://localhost:8000", device_name="hardware_scanner"):
        self.api_url = api_url
        self.device_name = device_name
        self.cap = None
        self.last_scan_time = {}  # Prevent duplicate scans
        
    def start_camera(self, camera_index=0):
        """Initialize camera"""
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise Exception(f"Cannot open camera {camera_index}")
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print(f"Camera {camera_index} initialized successfully")
    
    def scan_qr_codes(self):
        """Main scanning loop"""
        print("QR Scanner started. Press 'q' to quit.")
        print("Point QR codes at the camera to scan...")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to grab frame")
                break
            
            # Decode QR codes
            qr_codes = pyzbar.decode(frame)
            
            for qr_code in qr_codes:
                # Extract QR code data
                qr_data = qr_code.data.decode('utf-8')
                
                # Check for duplicate scans (prevent scanning same code within 5 seconds)
                current_time = time.time()
                if qr_data in self.last_scan_time:
                    if current_time - self.last_scan_time[qr_data] < 5:
                        continue
                
                self.last_scan_time[qr_data] = current_time
                
                # Process the scan
                self.process_scan(qr_data, frame, qr_code)
            
            # Draw rectangles around detected QR codes
            for qr_code in qr_codes:
                points = qr_code.polygon
                if len(points) == 4:
                    pts = [(point.x, point.y) for point in points]
                    cv2.polylines(frame, [cv2.int32(pts)], True, (0, 255, 0), 2)
            
            # Display frame
            cv2.imshow('QR Scanner - Press Q to quit', frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.cleanup()
    
    def process_scan(self, qr_data, frame, qr_code):
        """Process scanned QR code"""
        try:
            print(f"\nQR Code detected: {qr_data}")
            
            # Send to API
            response = requests.post(
                f"{self.api_url}/scan",
                json={
                    "qr_data": qr_data,
                    "scanner_device": self.device_name
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS: {result['message']}")
                print(f"   Student: {result['student_id']}")
                print(f"   Type: {result['scan_type']}")
                print(f"   Time: {result['scan_time']}")
                
                # Visual feedback
                self.show_success_feedback(frame, qr_code)
                
            else:
                error_msg = response.json().get('detail', 'Unknown error')
                print(f"❌ ERROR: {error_msg}")
                self.show_error_feedback(frame, qr_code)
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            self.show_error_feedback(frame, qr_code)
        except json.JSONDecodeError:
            print(f"❌ Invalid QR code format")
            self.show_error_feedback(frame, qr_code)
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            self.show_error_feedback(frame, qr_code)
    
    def show_success_feedback(self, frame, qr_code):
        """Show visual success feedback"""
        points = qr_code.polygon
        if len(points) == 4:
            pts = [(point.x, point.y) for point in points]
            cv2.polylines(frame, [cv2.int32(pts)], True, (0, 255, 0), 3)
            
            # Add success text
            rect = qr_code.rect
            cv2.putText(frame, "SUCCESS", (rect.left, rect.top - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    def show_error_feedback(self, frame, qr_code):
        """Show visual error feedback"""
        points = qr_code.polygon
        if len(points) == 4:
            pts = [(point.x, point.y) for point in points]
            cv2.polylines(frame, [cv2.int32(pts)], True, (0, 0, 255), 3)
            
            # Add error text
            rect = qr_code.rect
            cv2.putText(frame, "ERROR", (rect.left, rect.top - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    def cleanup(self):
        """Clean up resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        print("\nScanner stopped.")

def main():
    parser = argparse.ArgumentParser(description='QR Code Scanner for Bus Attendance')
    parser.add_argument('--api-url', default='http://localhost:8000', 
                       help='API base URL (default: http://localhost:8000)')
    parser.add_argument('--camera', type=int, default=0, 
                       help='Camera index (default: 0)')
    parser.add_argument('--device-name', default='hardware_scanner',
                       help='Scanner device name (default: hardware_scanner)')
    
    args = parser.parse_args()
    
    scanner = QRScanner(api_url=args.api_url, device_name=args.device_name)
    
    try:
        scanner.start_camera(args.camera)
        scanner.scan_qr_codes()
    except KeyboardInterrupt:
        print("\nShutting down scanner...")
        scanner.cleanup()
    except Exception as e:
        print(f"Error: {e}")
        scanner.cleanup()

if __name__ == "__main__":
    main()