from .mysql_db import get_connection

def save_message(username, question, answer, source):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO messages (username, question, answer, source)
        VALUES (%s, %s, %s, %s)
    """

    cursor.execute(query, (username, question, answer, source))
    conn.commit()

    cursor.close()
    conn.close()

def get_user_history(username):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT question, answer, source, created_at
        FROM messages
        WHERE username = %s
        ORDER BY created_at DESC
    """

    cursor.execute(query, (username,))
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows

def get_recent_messages(username, limit=5):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT question, answer
        FROM chat_history
        WHERE username = %s
        ORDER BY created_at DESC
        LIMIT %s
    """

    cursor.execute(query, (username, limit))
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return list(reversed(rows))