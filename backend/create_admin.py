from passlib.context import CryptContext
from database import SupabaseClient
from dotenv import load_dotenv

load_dotenv()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SupabaseClient()

# Create password hash for "admin123"
password_hash = pwd_context.hash("admin123")
print(f"Password hash: {password_hash}")

# Insert/update admin user
try:
    # Delete existing admin user
    db.supabase.table("users").delete().eq("username", "admin").execute()
    
    # Insert new admin user
    result = db.supabase.table("users").insert({
        "username": "admin",
        "password_hash": password_hash,
        "role": "admin"
    }).execute()
    
    print("Admin user created successfully!")
    print("Username: admin")
    print("Password: admin123")
    
except Exception as e:
    print(f"Error: {e}")