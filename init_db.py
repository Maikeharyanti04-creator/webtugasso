import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime
DB_PATH = 'ldrekspres.db'

def init():
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pengirim TEXT NOT NULL,
        penerima TEXT NOT NULL,
        alamat TEXT NOT NULL,
        catatan TEXT,
        status TEXT DEFAULT 'baru',
        note TEXT,
        created_at TEXT,
        updated_at TEXT
    );
    """
    db = sqlite3.connect(DB_PATH)
    cur = db.cursor()
    cur.executescript(schema)
    # create default admin if not exists
    cur.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cur.fetchone():
        pwd = generate_password_hash('admin123')  # ganti password setelah init
        cur.execute("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    ('admin', pwd, datetime.utcnow().isoformat()))
        print("Admin user created (username: admin, password: admin123). PLEASE CHANGE PASSWORD")
    db.commit()
    db.close()
    print("DB ready.")

if __name__ == '__main__':
    init()
