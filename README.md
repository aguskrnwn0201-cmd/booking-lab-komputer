```markdown
# 🔬 Sistem Booking Lab

Sistem manajemen booking laboratorium berbasis web menggunakan Flask dan SQLite.

## ✨ Fitur

- 📝 Booking lab dengan form yang mudah
- 📅 Dashboard untuk melihat booking hari ini
- 📋 Daftar semua booking
- ❌ Cancel booking
- ✅ Validasi bentrok jadwal otomatis
- 💾 Database SQLite lokal
- 🎨 Responsive design
- 🔐 Sistem Login & Role Management

## 🚀 Instalasi

1. Clone repository ini:
```bash
git clone https://github.com/username/lab-booking-system.git
cd lab-booking-system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Jalankan aplikasi:
```bash
python app.py
```

4. Akses di browser:
- Lokal: `http://localhost:5000`
- Dari komputer lain di jaringan: `http://[IP-komputer]:5000`

## 📁 Struktur Folder

```
lab-booking-system/
├── app.py                 # File utama aplikasi
├── requirements.txt       # Dependencies
├── README.md             # Dokumentasi
├── .gitignore            # Git ignore rules
├── static/
│   └── css/
│       └── style.css     # Stylesheet
├── templates/
│   ├── base.html        # Template dasar
│   ├── home.html        # Halaman home
│   ├── booking.html     # Halaman booking
│   └── list.html        # Halaman list
└── instance/
    └── lab_booking.db   # Database (auto-generated)
```

## 🔧 Konfigurasi

Edit file `app.py` untuk mengubah:
- Jumlah dan nama lab di variabel `LABS`
- Port aplikasi (default: 5000)
- Secret key untuk session

## 📝 Lisensi

MIT License

## 👨‍💻 Kontributor

Dibuat dengan ❤️ untuk manajemen lab yang lebih baik
```

---

## Cara Push ke GitHub

Setelah semua file dibuat, jalankan:

```bash
# Inisialisasi git
git init

# Tambahkan semua file
git add .

# Commit pertama
git commit -m "Initial commit: Lab Booking System"

# Tambahkan remote repository
git remote add origin https://github.com/username/lab-booking-system.git

# Push ke GitHub
git push -u origin main
```

**Catatan:** Ganti `username` dengan username GitHub kamu!
```