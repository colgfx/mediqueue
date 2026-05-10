import mysql.connector

try:
    conn = mysql.connector.connect(
        host="127.0.0.1",
        port=3307,   # make sure this matches your XAMPP config
        user="root", # or your MySQL user
        password="Juba@211", # or your MySQL password
        database="mediqueue"
    )
    print("✅ Connection successful!")
    conn.close()
except mysql.connector.Error as err:
    print("❌ Connection failed:", err)
