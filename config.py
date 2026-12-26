import os
from datetime import timedelta

class Config:
    """Konfigurasi Aplikasi Driver Monitoring System (DMS)"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dms-secret-key-pbl-if3pd15-2026')

    # Keamanan Cookie & Sesi (Session Security)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False  # Set True jika menggunakan HTTPS pada production
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=60)
    
    # Keamanan Remember-Me Cookie (Flask-Login)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_DURATION = timedelta(days=1)
    
    # Batas Waktu Inaktivitas Sesi Pengguna (detik)
    SESSION_INACTIVITY_TIMEOUT = 1800  # 30 menit inaktivitas otomatis logout
    
    # Path Penyimpanan Direktori Basis
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    MODELS_DIR = os.path.join(BASE_DIR, 'models')
    DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
    SNAPSHOTS_DIR = os.path.join(BASE_DIR, 'app', 'static', 'snapshots')

    # Konfigurasi Database: MySQL Utama (Laragon / XAMPP default: root tanpa password)
    MYSQL_HOST = os.environ.get('MYSQL_HOST', '127.0.0.1')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'dms_db')
    
    MYSQL_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    SQLITE_PATH = os.path.join(BASE_DIR, 'laravel', 'database', 'database.sqlite')
    SQLITE_URI = f"sqlite:///{SQLITE_PATH.replace(os.sep, '/')}"
    
    SQLALCHEMY_DATABASE_URI = MYSQL_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Ambang Batas Logika Kantuk & Distraksi (Dikalibrasi untuk Akurasi Real-Time)
    EAR_THRESHOLD = 0.21          # Eye Aspect Ratio di bawah ini diindikasikan mata menyempit/tertutup
    MAR_THRESHOLD = 0.56          # Mouth Aspect Ratio di atas ini diindikasikan menguap
    DROWSY_CONSEC_FRAMES = 10     # ~0.9-1.2 detik berturut-turut untuk alarm kantuk (hindari false alarm kedip)
    DISTRACTION_CONSEC_FRAMES = 18 # ~1.8-2.4 detik menoleh/menunduk untuk alarm tidak fokus (toleransi lirik spion aman)
    YAW_THRESHOLD = 23.0          # Derajat sudut menoleh ke samping (kiri / kanan)
    PITCH_THRESHOLD = 18.0        # Derajat sudut menunduk (positif ke bawah) / mendongak (negatif ke atas)
