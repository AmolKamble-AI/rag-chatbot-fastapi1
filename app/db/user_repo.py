from app.db.mysql_db import get_connection

def create_user(username, password_hash):
    conn = get_connection()
    cursor = conn.cursor()

    query = "INSERT INTO users (username, password_hash) VALUES (%s, %s)"
    cursor.execute(query, (username, password_hash))

    conn.commit()
    cursor.close()
    conn.close()

def get_user(username):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM users WHERE username = %s"
    cursor.execute(query, (username,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user

def log_login(username, status):
    conn = get_connection()
    cursor = conn.cursor()

    query = "INSERT INTO login_logs (username, status) VALUES (%s, %s)"
    cursor.execute(query, (username, status))

    conn.commit()
    cursor.close()
    conn.close()