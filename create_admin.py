import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# CREATE TABLE (with UNIQUE username)
cursor.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# CHECK IF ADMIN EXISTS
cursor.execute("SELECT * FROM admins WHERE username=?", ("admin",))
admin = cursor.fetchone()

# INSERT ONLY IF NOT EXISTS
if not admin:
    cursor.execute(
        "INSERT INTO admins (username, password) VALUES (?, ?)",
        ("admin", "admin123")
    )
    print("✅ Default admin created: admin / admin123")
else:
    print("⚠️ Admin already exists")

conn.commit()
conn.close()

print("🎯 Admin setup complete!")