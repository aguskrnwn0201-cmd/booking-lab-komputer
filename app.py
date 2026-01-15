from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-this' # Ganti dengan secret key acak

# Konfigurasi Lab
LABS = {
    'Lab 1': {'kapasitas': 30, 'fasilitas': 'PC, Proyektor, Whiteboard, AC'},
    'Lab 2': {'kapasitas': 25, 'fasilitas': 'PC, Proyektor, AC'}
}

# Database helper functions
def get_db_connection():
    conn = sqlite3.connect('instance/lab_booking.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs('instance', exist_ok=True)
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS bookings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  lab_name TEXT NOT NULL,
                  nama_peminjam TEXT NOT NULL,
                  keperluan TEXT NOT NULL,
                  tanggal DATE NOT NULL,
                  jam_mulai TIME NOT NULL,
                  jam_selesai TIME NOT NULL,
                  status TEXT DEFAULT 'active',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

# Routes
@app.route('/')
def home():
    conn = get_db_connection()  # ✅ Perbaiki spasi
    today = datetime.now().strftime('%Y-%m-%d')
    today_bookings = conn.execute(
        '''SELECT * FROM bookings
        WHERE tanggal = ? AND status = 'active'
        ORDER BY jam_mulai''',
        (today,)
    ).fetchall()
    conn.close()

    return render_template('home.html', labs=LABS, today_bookings=today_bookings)

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    if request.method == 'POST':
        lab_name = request.form['lab_name']
        nama_peminjam = request.form['nama_peminjam']
        keperluan = request.form['keperluan']
        tanggal = request.form['tanggal']
        jam_mulai = request.form['jam_mulai']
        jam_selesai = request.form['jam_selesai']

        # Validasi
        if jam_mulai >= jam_selesai:
            flash('Jam selesai harus lebih besar dari jam mulai!', 'error')
        else:
            # Cek bentrok jadwal
            conn = get_db_connection()  # ✅ Perbaiki spasi
            conflict = conn.execute(
                '''SELECT * FROM bookings
                WHERE lab_name = ? AND tanggal = ? AND status = 'active'
                AND ((jam_mulai < ? AND jam_selesai > ?)
                OR (jam_mulai < ? AND jam_selesai > ?)
                OR (jam_mulai >= ? AND jam_selesai <= ?))''',
                (lab_name, tanggal, jam_selesai, jam_mulai,
                 jam_selesai, jam_selesai, jam_mulai, jam_selesai)
            ).fetchone()

            if conflict:
                flash(f"Lab sudah dibooking pada jam {conflict['jam_mulai']} - {conflict['jam_selesai']}!", 'error')
            else:
                conn.execute(
                    '''INSERT INTO bookings
                    (lab_name, nama_peminjam, keperluan, tanggal, jam_mulai, jam_selesai)
                    VALUES (?, ?, ?, ?, ?, ?)''',  # ✅ Perbaiki lab_ame jadi lab_name
                    (lab_name, nama_peminjam, keperluan, tanggal, jam_mulai, jam_selesai)
                )
                conn.commit()  # ✅ Hapus duplikat conn.commit()
                flash('Booking berhasil dibuat!', 'success')
                conn.close()
                return redirect(url_for('home'))
            
            conn.close()

    min_date = datetime.now().strftime('%Y-%m-%d')
    return render_template('booking.html', labs=LABS.keys(), min_date=min_date)

@app.route('/list')
def list_bookings():
    conn = get_db_connection()
    bookings = conn.execute(
        'SELECT * FROM bookings ORDER BY tanggal DESC, jam_mulai DESC'
    ).fetchall()
    conn.close()
    
    return render_template('list.html', bookings=bookings)

@app.route('/cancel/<int:booking_id>')  # ✅ Perbaiki init jadi int
def cancel_booking(booking_id):
    conn = get_db_connection()
    conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()

    flash('Booking berhasil dibatalkan!', 'success')
    return redirect(url_for('list_bookings'))

if __name__ == '__main__':  # ✅ Perbaiki '__main' jadi '__main__'
    init_db()  # ✅ Perbaiki init.init_db() jadi init_db()
    print("=" * 50)
    print("🚀 Sistem Booking Lab berhasil dijalankan!")
    print("=" * 50)
    print("📍 Akses aplikasi di: http://localhost:5000")
    print("🌐 Atau dari komputer lain: http://[IP-komputer-kamu]:5000")
    print("=" * 50)
    print("\nTekan CTRL+C untuk berhenti\n")

    app.run(host='0.0.0.0', port=5000, debug=True)