import sqlite3

try:
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Check if table exists
    cursor.execute("""
    SELECT name FROM sqlite_master 
    WHERE type='table' AND name='admins'
    """)

    if not cursor.fetchone():
        print("❌ 'admins' table does NOT exist!")
    else:
        cursor.execute("SELECT * FROM admins")
        rows = cursor.fetchall()

        if not rows:
            print("⚠️ No admin users found.")
        else:
            print("✅ Admin Users:")
            for row in rows:
                print(f"ID: {row[0]}, Username: {row[1]}, Password: {row[2]}")

    conn.close()

except Exception as e:
    print("❌ Error:", e)