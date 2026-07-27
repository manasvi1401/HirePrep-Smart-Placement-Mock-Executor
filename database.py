import sqlite3
import bcrypt

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ats_score INTEGER,
            coding_score INTEGER,
            tech_score INTEGER,
            hr_score INTEGER,
            gd_score INTEGER,
            apt_score INTEGER,
            average_score INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

def create_user(username, password):
    conn = get_db_connection()
    c = conn.cursor()
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def authenticate_user(username, password):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id, password FROM users WHERE username = ?", (username,))
    user = c.fetchone()
    conn.close()
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
        return user['id']
    return None

def save_scores(user_id, ats, coding, tech, hr, gd, apt, avg):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO scores (user_id, ats_score, coding_score, tech_score, hr_score, gd_score, apt_score, average_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, ats, coding, tech, hr, gd, apt, avg))
    conn.commit()
    conn.close()

def get_user_history(user_id):
    """Fetches simple history for line charts."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT timestamp, average_score FROM scores WHERE user_id = ? ORDER BY timestamp ASC", (user_id,))
    data = c.fetchall()
    conn.close()
    return data

def get_detailed_history(user_id):
    """Fetches full breakdown for the Past Mocks Log table."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("""
            SELECT datetime(timestamp, 'localtime') as "Date & Time", 
                   ats_score, coding_score, tech_score, hr_score, gd_score, apt_score, average_score 
            FROM scores 
            WHERE user_id = ? 
            ORDER BY timestamp DESC
        """, (user_id,))
        data = c.fetchall()
        conn.close()
        return data
    except Exception as e:
        print(f"Database error: {e}")
        return []