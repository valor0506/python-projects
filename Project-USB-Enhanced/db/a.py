import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM users WHERE username = 'user1'")
conn.commit()
conn.close()

print("✅ user1 deleted.")
