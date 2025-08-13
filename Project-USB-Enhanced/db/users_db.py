import sqlite3
import bcrypt
import os
import sys

def get_data_path():
    """Get path for storing user data (database, config files)"""
    if hasattr(sys, '_MEIPASS'):
        # Running as EXE - store data in user's AppData folder
        app_data = os.path.expanduser("~/AppData/Local/USBSecurity")
        if not os.path.exists(app_data):
            os.makedirs(app_data)
        return app_data
    else:
        # Running as script - store in db folder relative to current file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return current_dir

def get_db_path():
    """Get the database file path"""
    data_path = get_data_path()
    return os.path.join(data_path, 'users.db')

# Initialize DB_PATH
DB_PATH = get_db_path()

# Initialize users table and prefill with admin and one user
def init_db():
    global DB_PATH
    try:
        # Ensure directory exists
        db_dir = os.path.dirname(DB_PATH)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        print(f"Initializing database at: {DB_PATH}")
        
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY,
                        username TEXT UNIQUE,
                        password TEXT,
                        email TEXT,
                        role TEXT)''')
        
        # Prefill if empty
        cur.execute('SELECT COUNT(*) FROM users')
        if cur.fetchone()[0] == 0:
            admin_pw = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
            user_pw = bcrypt.hashpw('user123'.encode(), bcrypt.gensalt()).decode()
            cur.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                        ('admin', admin_pw, 'balasudhan123@gmail.com', 'admin'))
            cur.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                        ('user1', user_pw, 'user1@example.com', 'user'))
            print("Default users created: admin/admin123 and user1/user123")
        
        conn.commit()
        conn.close()
        print("Database initialized successfully!")
        
    except Exception as e:
        print(f"Database initialization error: {e}")
        # Try fallback location if main location fails
        try:
            import tempfile
            fallback_path = os.path.join(tempfile.gettempdir(), 'usb_security_users.db')
            print(f"Trying fallback database at: {fallback_path}")
            
            DB_PATH = fallback_path
            
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('''CREATE TABLE IF NOT EXISTS users (
                            id INTEGER PRIMARY KEY,
                            username TEXT UNIQUE,
                            password TEXT,
                            email TEXT,
                            role TEXT)''')
            
            # Prefill if empty
            cur.execute('SELECT COUNT(*) FROM users')
            if cur.fetchone()[0] == 0:
                admin_pw = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
                user_pw = bcrypt.hashpw('user123'.encode(), bcrypt.gensalt()).decode()
                cur.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                            ('admin', admin_pw, 'balasudhan123@gmail.com', 'admin'))
                cur.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                            ('user1', user_pw, 'user1@example.com', 'user'))
            
            conn.commit()
            conn.close()
            print("Fallback database initialized successfully!")
            
        except Exception as fallback_error:
            print(f"Fallback database creation failed: {fallback_error}")

def authenticate_user(username, password):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT password, email, role FROM users WHERE username=?', (username,))
        row = cur.fetchone()
        conn.close()
        
        if row and bcrypt.checkpw(password.encode(), row[0].encode()):
            return True
        return False
        
    except Exception as e:
        print(f"Authentication error: {e}")
        return False

def get_user_email(username):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT email FROM users WHERE username=?', (username,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else None
        
    except Exception as e:
        print(f"Get user email error: {e}")
        return None

def get_user_role(username):
    """Get user role"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT role FROM users WHERE username=?', (username,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else None
        
    except Exception as e:
        print(f"Get user role error: {e}")
        return None

def add_user(username, password, email, role='user'):
    """Add new user"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        cur.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                    (username, hashed_pw, email, role))
        conn.commit()
        conn.close()
        return True
        
    except sqlite3.IntegrityError:
        print(f"User {username} already exists")
        return False
    except Exception as e:
        print(f"Add user error: {e}")
        return False

def update_user_password(username, new_password):
    """Update user password"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        hashed_pw = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
        cur.execute('UPDATE users SET password = ? WHERE username = ?', (hashed_pw, username))
        success = cur.rowcount > 0
        conn.commit()
        conn.close()
        return success
        
    except Exception as e:
        print(f"Update password error: {e}")
        return False

def get_all_users():
    """Get all users (without passwords)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT id, username, email, role FROM users')
        result = cur.fetchall()
        conn.close()
        return result
        
    except Exception as e:
        print(f"Get all users error: {e}")
        return []

def delete_user(username):
    """Delete user"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('DELETE FROM users WHERE username = ?', (username,))
        success = cur.rowcount > 0
        conn.commit()
        conn.close()
        return success
        
    except Exception as e:
        print(f"Delete user error: {e}")
        return False

# Initialize on import
try:
    init_db()
except Exception as e:
    print(f"Failed to initialize database on import: {e}")

# Test database functionality
if __name__ == "__main__":
    print("Testing database functionality...")
    print(f"Database path: {DB_PATH}")
    
    # Test authentication
    if authenticate_user('admin', 'admin123'):
        print("✅ Admin authentication successful!")
        print(f"Admin email: {get_user_email('admin')}")
        print(f"Admin role: {get_user_role('admin')}")
    else:
        print("❌ Admin authentication failed!")
    
    if authenticate_user('user1', 'user123'):
        print("✅ User1 authentication successful!")
        print(f"User1 email: {get_user_email('user1')}")
        print(f"User1 role: {get_user_role('user1')}")
    else:
        print("❌ User1 authentication failed!")
    
    print("All users in database:")
    for user in get_all_users():
        print(f"  ID: {user[0]}, Username: {user[1]}, Email: {user[2]}, Role: {user[3]}")