from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os

app = Flask(__name__)
app.secret_key = "ldrekspres_secret_key"

# Database setup
DB_NAME = "ldr_express.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS pesanan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pengirim TEXT,
        penerima TEXT,
        alamat_tujuan TEXT,
        catatan TEXT,
        status TEXT,
        waktu TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    # buat akun admin default
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username,password) VALUES (?,?)", ('admin', 'admin123'))
    conn.commit()
    conn.close()

@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        data = c.fetchone()
        conn.close()
        if data:
            session['user'] = u
            flash('Login berhasil!','success')
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah!','error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout.','info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session: return redirect(url_for('login'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM pesanan")
    total = c.fetchone()[0]
    conn.close()
    return render_template('dashboard.html', total=total)

@app.route('/pesanan-baru', methods=['GET','POST'])
def pesanan_baru():
    if 'user' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        pengirim = request.form['pengirim']
        penerima = request.form['penerima']
        status = request.form['status']
        waktu = request.form['waktu']
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO pesanan (pengirim,penerima,status,waktu) VALUES (?,?,?,?)",
                  (pengirim,penerima,status,waktu))
        conn.commit()
        conn.close()
        flash('Pesanan baru berhasil ditambahkan!','success')
        return redirect(url_for('pesanan_baru'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM pesanan ORDER BY id DESC")
    pesanan = c.fetchall()
    conn.close()
    return render_template('pesanan_baru.html', pesanan=pesanan)

@app.route('/kirim-paket', methods=['GET','POST'])
def kirim_paket():
    if 'user' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        pengirim = request.form['pengirim']
        penerima = request.form['penerima']
        alamat = request.form['alamat']
        catatan = request.form['catatan']
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO pesanan (pengirim,penerima,alamat_tujuan,catatan,status) VALUES (?,?,?,?,?)",
                  (pengirim,penerima,alamat,catatan,'Dikirim'))
        conn.commit()
        conn.close()
        flash('Paket berhasil dikirim!','success')
        return redirect(url_for('riwayat'))
    return render_template('kirim_paket.html')

@app.route('/riwayat')
def riwayat():
    if 'user' not in session: return redirect(url_for('login'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM pesanan ORDER BY waktu DESC")
    data = c.fetchall()
    conn.close()
    return render_template('riwayat.html', data=data)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001, debug=True)

