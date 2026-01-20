from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from datetime import datetime, timedelta
from functools import wraps
import json
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'ganti-dengan-secret-key-yang-aman-dan-random'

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
    
    # Tabel bookings
    c.execute('''CREATE TABLE IF NOT EXISTS bookings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  lab_name TEXT NOT NULL,
                  nama_peminjam TEXT NOT NULL,
                  keperluan TEXT NOT NULL,
                  tanggal DATE NOT NULL,
                  jam_mulai TIME NOT NULL,
                  jam_selesai TIME NOT NULL,
                  status TEXT DEFAULT 'pending',
                  user_id INTEGER,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    # Tabel users
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  nama_lengkap TEXT NOT NULL,
                  role TEXT DEFAULT 'user',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Buat admin default jika belum ada
    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        admin_password = generate_password_hash('admin123')
        c.execute('''INSERT INTO users (username, password, nama_lengkap, role)
                     VALUES (?, ?, ?, ?)''',
                  ('admin', admin_password, 'Administrator', 'admin'))
        print("✅ Admin default dibuat: username='admin', password='admin123'")
    
    conn.commit()
    conn.close()

# Decorator untuk proteksi route
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Silakan login terlebih dahulu!', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Silakan login terlebih dahulu!', 'error')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Akses ditolak! Anda bukan admin.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# Routes - Authentication
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['nama_lengkap'] = user['nama_lengkap']
            session['role'] = user['role']
            flash(f'Selamat datang, {user["nama_lengkap"]}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Username atau password salah!', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        nama_lengkap = request.form['nama_lengkap']
        
        if password != confirm_password:
            flash('Password tidak cocok!', 'error')
        elif len(password) < 6:
            flash('Password minimal 6 karakter!', 'error')
        else:
            conn = get_db_connection()
            try:
                hashed_password = generate_password_hash(password)
                conn.execute('''INSERT INTO users (username, password, nama_lengkap, role)
                               VALUES (?, ?, ?, ?)''',
                            (username, hashed_password, nama_lengkap, 'user'))
                conn.commit()
                flash('Registrasi berhasil! Silakan login.', 'success')
                conn.close()
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('Username sudah digunakan!', 'error')
                conn.close()
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout.', 'success')
    return redirect(url_for('login'))

# Routes - Main Application
@app.route('/')
@login_required
def home():
    conn = get_db_connection()
    today = datetime.now().strftime('%Y-%m-%d')
    
    if session.get('role') == 'admin':
        today_bookings = conn.execute(
            '''SELECT * FROM bookings 
               WHERE tanggal = ? 
               ORDER BY jam_mulai''', 
            (today,)
        ).fetchall()
    else:
        today_bookings = conn.execute(
            '''SELECT * FROM bookings 
               WHERE tanggal = ? AND status IN ('active', 'pending')
               ORDER BY jam_mulai''', 
            (today,)
        ).fetchall()
    
    conn.close()
    return render_template('home.html', labs=LABS, today_bookings=today_bookings)

@app.route('/booking', methods=['GET', 'POST'])
@login_required
def booking():
    if request.method == 'POST':
        lab_name = request.form['lab_name']
        keperluan = request.form['keperluan']
        tanggal = request.form['tanggal']
        jam_mulai = request.form['jam_mulai']
        jam_selesai = request.form['jam_selesai']
        
        if jam_mulai >= jam_selesai:
            flash('Jam selesai harus lebih besar dari jam mulai!', 'error')
        else:
            conn = get_db_connection()
            conflict = conn.execute(
                '''SELECT * FROM bookings 
                   WHERE lab_name = ? AND tanggal = ? AND status IN ('active', 'pending')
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
                       (lab_name, nama_peminjam, keperluan, tanggal, jam_mulai, jam_selesai, user_id, status)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (lab_name, session['nama_lengkap'], keperluan, tanggal, jam_mulai, jam_selesai, 
                     session['user_id'], 'pending' if session.get('role') == 'user' else 'active')
                )
                conn.commit()
                
                if session.get('role') == 'user':
                    flash('Booking berhasil dibuat! Menunggu approval admin.', 'success')
                else:
                    flash('Booking berhasil dibuat!', 'success')
                    
                conn.close()
                return redirect(url_for('home'))
            
            conn.close()
    
    min_date = datetime.now().strftime('%Y-%m-%d')
    return render_template('booking.html', labs=LABS.keys(), min_date=min_date)

@app.route('/list')
@login_required
def list_bookings():
    conn = get_db_connection()
    
    # Semua user bisa lihat semua booking (tapi hanya yang active & pending)
    # Booking yang cancelled/rejected disembunyikan dari user biasa
    if session.get('role') == 'admin':
        # Admin lihat SEMUA booking termasuk yang cancelled/rejected
        bookings = conn.execute(
            'SELECT * FROM bookings ORDER BY tanggal DESC, jam_mulai DESC'
        ).fetchall()
    else:
        # User biasa lihat semua booking yang active & pending saja
        bookings = conn.execute(
            '''SELECT * FROM bookings 
               WHERE status IN ('active', 'pending') 
               ORDER BY tanggal DESC, jam_mulai DESC'''
        ).fetchall()
    
    conn.close()
    return render_template('list.html', bookings=bookings)

@app.route('/cancel/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    conn = get_db_connection()
    
    # Cek apakah user berhak cancel booking ini
    booking = conn.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    
    if not booking:
        flash('Booking tidak ditemukan!', 'error')
    elif session.get('role') == 'admin' or booking['user_id'] == session['user_id']:
        conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
        conn.commit()
        flash('Booking berhasil dibatalkan!', 'success')
    else:
        flash('Anda tidak berhak membatalkan booking ini!', 'error')
    
    conn.close()
    return redirect(url_for('list_bookings'))

@app.route('/approve/<int:booking_id>')
@admin_required
def approve_booking(booking_id):
    conn = get_db_connection()
    conn.execute("UPDATE bookings SET status = 'active' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
    flash('Booking berhasil diapprove!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/reject/<int:booking_id>')
@admin_required
def reject_booking(booking_id):
    conn = get_db_connection()
    conn.execute("UPDATE bookings SET status = 'rejected' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
    flash('Booking ditolak!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    
    pending_bookings = conn.execute(
        "SELECT * FROM bookings WHERE status = 'pending' ORDER BY created_at DESC"
    ).fetchall()
    
    all_bookings = conn.execute(
        "SELECT * FROM bookings ORDER BY tanggal DESC, jam_mulai DESC LIMIT 50"
    ).fetchall()
    
    total_users = conn.execute("SELECT COUNT(*) as count FROM users").fetchone()['count']
    total_bookings = conn.execute("SELECT COUNT(*) as count FROM bookings").fetchone()['count']
    pending_count = conn.execute("SELECT COUNT(*) as count FROM bookings WHERE status = 'pending'").fetchone()['count']
    
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         pending_bookings=pending_bookings,
                         all_bookings=all_bookings,
                         total_users=total_users,
                         total_bookings=total_bookings,
                         pending_count=pending_count)

# Route untuk Calendar View
@app.route('/calendar')
@login_required
def calendar():
    return render_template('calendar.html', labs=LABS)

# API endpoint untuk get bookings by date range
@app.route('/api/bookings')
@login_required
def api_bookings():
    start_date = request.args.get('start')
    end_date = request.args.get('end')
    
    conn = get_db_connection()
    
    if session.get('role') == 'admin':
        bookings = conn.execute(
            '''SELECT * FROM bookings 
               WHERE tanggal BETWEEN ? AND ?
               ORDER BY tanggal, jam_mulai''',
            (start_date, end_date)
        ).fetchall()
    else:
        bookings = conn.execute(
            '''SELECT * FROM bookings 
               WHERE tanggal BETWEEN ? AND ? 
               AND status IN ('active', 'pending')
               ORDER BY tanggal, jam_mulai''',
            (start_date, end_date)
        ).fetchall()
    
    conn.close()
    
    # Convert to list of dicts for JSON
    events = []
    for booking in bookings:
        # Color coding per lab
        lab_colors = {
            'Lab 1': '#667eea',
            'Lab 2': '#48bb78',
            'Lab 3': '#f59e0b',
            'Lab 4': '#ec4899'
        }
        
        # Status colors
        status_colors = {
            'active': '#48bb78',
            'pending': '#f59e0b',
            'cancelled': '#999',
            'rejected': '#f56565'
        }
        
        # Gunakan warna lab untuk active, warna status untuk lainnya
        if booking['status'] == 'active':
            color = lab_colors.get(booking['lab_name'], '#667eea')
        else:
            color = status_colors.get(booking['status'], '#999')
        
        events.append({
            'id': booking['id'],
            'title': f"{booking['lab_name']} - {booking['nama_peminjam']}",
            'start': f"{booking['tanggal']}T{booking['jam_mulai']}",
            'end': f"{booking['tanggal']}T{booking['jam_selesai']}",
            'backgroundColor': color,
            'borderColor': color,
            'extendedProps': {
                'lab_name': booking['lab_name'],
                'nama_peminjam': booking['nama_peminjam'],
                'keperluan': booking['keperluan'],
                'status': booking['status'],
                'user_id': booking['user_id']
            }
        })
    
    return jsonify(events)

@app.template_filter('get_lab_color')
def get_lab_color(lab_name):
    colors = {
        'Lab 1': '#667eea',
        'Lab 2': '#48bb78',
        'Lab 3': '#f59e0b',
        'Lab 4': '#ec4899'
    }
    return colors.get(lab_name, '#ec4899')

# API endpoint untuk create booking dari calendar
@app.route('/api/bookings/create', methods=['POST'])
@login_required
def api_create_booking():
    data = request.get_json()
    
    lab_name = data.get('lab_name')
    tanggal = data.get('tanggal')
    jam_mulai = data.get('jam_mulai')
    jam_selesai = data.get('jam_selesai')
    keperluan = data.get('keperluan', 'Booking dari kalender')
    
    # Validasi
    if not all([lab_name, tanggal, jam_mulai, jam_selesai]):
        return jsonify({'success': False, 'message': 'Data tidak lengkap'}), 400
    
    if jam_mulai >= jam_selesai:
        return jsonify({'success': False, 'message': 'Jam selesai harus lebih besar dari jam mulai'}), 400
    
    conn = get_db_connection()
    
    # Cek bentrok
    conflict = conn.execute(
        '''SELECT * FROM bookings 
           WHERE lab_name = ? AND tanggal = ? AND status IN ('active', 'pending')
           AND ((jam_mulai < ? AND jam_selesai > ?) 
                OR (jam_mulai < ? AND jam_selesai > ?)
                OR (jam_mulai >= ? AND jam_selesai <= ?))''',
        (lab_name, tanggal, jam_selesai, jam_mulai, 
         jam_selesai, jam_selesai, jam_mulai, jam_selesai)
    ).fetchone()
    
    if conflict:
        conn.close()
        return jsonify({
            'success': False, 
            'message': f"Lab sudah dibooking pada jam {conflict['jam_mulai']} - {conflict['jam_selesai']}"
        }), 400
    
    # Insert booking
    status = 'pending' if session.get('role') == 'user' else 'active'
    conn.execute(
        '''INSERT INTO bookings 
           (lab_name, nama_peminjam, keperluan, tanggal, jam_mulai, jam_selesai, user_id, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (lab_name, session['nama_lengkap'], keperluan, tanggal, jam_mulai, jam_selesai, 
         session['user_id'], status)
    )
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True, 
        'message': 'Booking berhasil dibuat!' if status == 'active' else 'Booking berhasil dibuat! Menunggu approval admin.'
    })

@app.route('/dashboard')
@admin_required
def dashboard():
    conn = get_db_connection()
    
    # === STATISTIK UMUM ===
    total_bookings = conn.execute("SELECT COUNT(*) as count FROM bookings").fetchone()['count']
    total_users = conn.execute("SELECT COUNT(*) as count FROM users WHERE role = 'user'").fetchone()['count']
    
    active_bookings = conn.execute(
        "SELECT COUNT(*) as count FROM bookings WHERE status = 'active'"
    ).fetchone()['count']
    
    pending_bookings = conn.execute(
        "SELECT COUNT(*) as count FROM bookings WHERE status = 'pending'"
    ).fetchone()['count']
    
    # === BOOKING PER LAB ===
    bookings_per_lab = conn.execute('''
        SELECT lab_name, COUNT(*) as count 
        FROM bookings 
        WHERE status IN ('active', 'pending')
        GROUP BY lab_name
    ''').fetchall()
    
    # === BOOKING PER BULAN (6 bulan terakhir) ===
    bookings_per_month = conn.execute('''
        SELECT strftime('%Y-%m', tanggal) as month, COUNT(*) as count
        FROM bookings
        WHERE tanggal >= date('now', '-6 months')
        GROUP BY month
        ORDER BY month
    ''').fetchall()
    
    # === JAM TERSIBUK ===
    bookings_per_hour = conn.execute('''
        SELECT substr(jam_mulai, 1, 2) as hour, COUNT(*) as count
        FROM bookings
        WHERE status IN ('active', 'pending')
        GROUP BY hour
        ORDER BY count DESC
        LIMIT 5
    ''').fetchall()
    
    # === TOP USERS (yang paling sering booking) ===
    top_users = conn.execute('''
        SELECT nama_peminjam, COUNT(*) as count
        FROM bookings
        WHERE status IN ('active', 'pending')
        GROUP BY nama_peminjam
        ORDER BY count DESC
        LIMIT 5
    ''').fetchall()
    
    # === BOOKING HARI INI ===
    today = datetime.now().strftime('%Y-%m-%d')
    today_bookings = conn.execute(
        "SELECT COUNT(*) as count FROM bookings WHERE tanggal = ? AND status IN ('active', 'pending')",
        (today,)
    ).fetchone()['count']
    
    # === BOOKING MINGGU INI ===
    week_start = (datetime.now() - timedelta(days=datetime.now().weekday())).strftime('%Y-%m-%d')
    week_bookings = conn.execute(
        "SELECT COUNT(*) as count FROM bookings WHERE tanggal >= ? AND status IN ('active', 'pending')",
        (week_start,)
    ).fetchone()['count']
    
    # === BOOKING BULAN INI ===
    month_start = datetime.now().strftime('%Y-%m-01')
    month_bookings = conn.execute(
        "SELECT COUNT(*) as count FROM bookings WHERE tanggal >= ? AND status IN ('active', 'pending')",
        (month_start,)
    ).fetchone()['count']
    
    # === BOOKING PER STATUS ===
    status_stats = conn.execute('''
        SELECT status, COUNT(*) as count
        FROM bookings
        GROUP BY status
    ''').fetchall()
    
    # === KEPERLUAN TERBANYAK ===
    top_purposes = conn.execute('''
        SELECT keperluan, COUNT(*) as count
        FROM bookings
        WHERE status IN ('active', 'pending')
        GROUP BY keperluan
        ORDER BY count DESC
        LIMIT 5
    ''').fetchall()
    
    # === BOOKING PER HARI DALAM SEMINGGU ===
    bookings_per_weekday = conn.execute('''
        SELECT 
            CASE cast(strftime('%w', tanggal) as integer)
                WHEN 0 THEN 'Minggu'
                WHEN 1 THEN 'Senin'
                WHEN 2 THEN 'Selasa'
                WHEN 3 THEN 'Rabu'
                WHEN 4 THEN 'Kamis'
                WHEN 5 THEN 'Jumat'
                WHEN 6 THEN 'Sabtu'
            END as day,
            COUNT(*) as count
        FROM bookings
        WHERE status IN ('active', 'pending')
        GROUP BY strftime('%w', tanggal)
        ORDER BY cast(strftime('%w', tanggal) as integer)
    ''').fetchall()
    
    conn.close()
    
    # Format data untuk Chart.js
    lab_labels = [row['lab_name'] for row in bookings_per_lab]
    lab_data = [row['count'] for row in bookings_per_lab]
    
    month_labels = [row['month'] for row in bookings_per_month]
    month_data = [row['count'] for row in bookings_per_month]
    
    hour_labels = [f"{row['hour']}:00" for row in bookings_per_hour]
    hour_data = [row['count'] for row in bookings_per_hour]
    
    status_labels = [row['status'] for row in status_stats]
    status_data = [row['count'] for row in status_stats]
    
    weekday_labels = [row['day'] for row in bookings_per_weekday]
    weekday_data = [row['count'] for row in bookings_per_weekday]
    
    return render_template('dashboard.html',
                         total_bookings=total_bookings,
                         total_users=total_users,
                         active_bookings=active_bookings,
                         pending_bookings=pending_bookings,
                         today_bookings=today_bookings,
                         week_bookings=week_bookings,
                         month_bookings=month_bookings,
                         lab_labels=lab_labels,
                         lab_data=lab_data,
                         month_labels=month_labels,
                         month_data=month_data,
                         hour_labels=hour_labels,
                         hour_data=hour_data,
                         top_users=top_users,
                         top_purposes=top_purposes,
                         status_labels=status_labels,
                         status_data=status_data,
                         weekday_labels=weekday_labels,
                         weekday_data=weekday_data)
if __name__ == '__main__':
    init_db()
    print("=" * 50)
    print("🚀 Sistem Booking Lab berhasil dijalankan!")
    print("=" * 50)
    print("📍 Akses aplikasi di: http://localhost:5000")
    print("🌐 Atau dari komputer lain: http://[IP-komputer-kamu]:5000")
    print("=" * 50)
    print("\n👤 Login Default:")
    print("   Username: admin")
    print("   Password: admin123")
    print("=" * 50)
    print("\nTekan CTRL+C untuk berhenti\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)