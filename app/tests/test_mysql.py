from app.db.mysql_db import get_connection

conn = get_connection()
print("Connected successfully")
conn.close()