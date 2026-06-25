import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from werkzeug.security import generate_password_hash
from database import query_db

hash_val = generate_password_hash('admin123')
print("Generated hash:", hash_val)

query_db("UPDATE users SET password_hash=%s WHERE username='admin'", (hash_val,), commit=True)
query_db("UPDATE users SET password_hash=%s WHERE username='staff1'", (hash_val,), commit=True)

# Verify it worked
user = query_db("SELECT username, password_hash FROM users WHERE username='admin'", one=True)
print("Saved hash in DB:", user['password_hash'])
print("\nDone! Login with: admin / admin123")