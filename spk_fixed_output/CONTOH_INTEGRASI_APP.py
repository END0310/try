"""
CONTOH INTEGRASI: Bagaimana menambahkan auto-setup ke App.py

File ini menunjukkan:
1. Import db_autosetup
2. Auto-setup saat startup
3. Update get_db_connection()
4. Hasil akhir yang bersih

CARA MENGGUNAKAN:
1. Copy-paste code yang relevant dari file ini ke App.py Anda
2. Atau gunakan sebagai referensi untuk integration manual
"""

# ========================================
# OPTION 1: MINIMAL INTEGRATION
# Tambahkan 2-3 baris ini di awal App.py
# ========================================

from flask import Flask, render_template, request, redirect, url_for, session
import numpy as np
import mysql.connector
import os
import json
from datetime import datetime

# ✅ TAMBAH BARIS INI
from db_autosetup import init_database

app = Flask(__name__, template_folder='template')
app.secret_key = 'spk_ahp_secret_key_2026'

# ✅ TAMBAH BARIS INI - Auto-setup database saat startup
print("\n🔧 Initializing database...")
init_database()
print("✅ Database ready!\n")

FIXED_KRITERIA = ['Tingkat Kerusakan', 'Dampak terhadap Akademik', 'Frekuensi Penggunaan', 'Biaya Perbaikan']

# ... rest of your code ...


# ========================================
# OPTION 2: DENGAN ERROR HANDLING
# Lebih robust untuk production
# ========================================

from flask import Flask, render_template, request, redirect, url_for, session
import numpy as np
import mysql.connector
import os
import json
from datetime import datetime

from db_autosetup import DatabaseAutoSetup

app = Flask(__name__, template_folder='template')
app.secret_key = 'spk_ahp_secret_key_2026'

# Database initialization pada startup
def initialize_app():
    """Initialize aplikasi dan database"""
    print("\n" + "="*60)
    print("SPK AHP APPLICATION STARTUP")
    print("="*60)
    
    # Setup database
    print("\n🔧 Database Setup...")
    try:
        setup = DatabaseAutoSetup()
        if setup.init_database():
            print("✅ Database initialized successfully")
        else:
            print("⚠️  Database initialization had warnings")
    except Exception as e:
        print(f"⚠️  Database initialization error: {e}")
        print("   Application will continue, but may fail if tables don't exist")
    
    print("\n✅ Application ready!\n")

# Call initialization saat app start
initialize_app()

FIXED_KRITERIA = ['Tingkat Kerusakan', 'Dampak terhadap Akademik', 'Frekuensi Penggunaan', 'Biaya Perbaikan']

# ... rest of your code ...


# ========================================
# OPTION 3: DENGAN SETUP ROUTE
# Bisa setup via browser jika diperlukan
# ========================================

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import numpy as np
import mysql.connector
import os
import json
from datetime import datetime

from db_autosetup import DatabaseAutoSetup

app = Flask(__name__, template_folder='template')
app.secret_key = 'spk_ahp_secret_key_2026'

# Database initialization pada startup
initialize_app()  # Lihat option 2 di atas

# ✅ Setup route untuk database management
@app.route('/api/setup/database', methods=['POST'])
def api_setup_database():
    """API endpoint untuk setup database"""
    try:
        setup = DatabaseAutoSetup()
        if setup.init_database():
            return jsonify({
                'success': True,
                'message': 'Database initialized successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Database initialization failed'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/setup/database', methods=['GET', 'POST'])
def setup_database():
    """Setup database via web interface"""
    if request.method == 'POST':
        setup = DatabaseAutoSetup()
        success = setup.init_database()
        
        if success:
            return render_template('setup_success.html', 
                                 message="Database berhasil di-setup!",
                                 redirect_url=url_for('index'))
        else:
            return render_template('setup_error.html',
                                 error="Gagal setup database, lihat console untuk detail"),  500
    
    return render_template('setup.html', title="Setup Database BCNF")

FIXED_KRITERIA = ['Tingkat Kerusakan', 'Dampak terhadap Akademik', 'Frekuensi Penggunaan', 'Biaya Perbaikan']

# ... rest of your code ...


# ========================================
# HASIL AKHIR - Terintegrasi di App.py
# ========================================

"""
Setelah integrasi, ketika run App.py:

$ python App.py

============================================================
SPK AHP APPLICATION STARTUP
============================================================

🔧 Initializing database...
🔧 Database Auto-Setup (BCNF)
  Creating database 'spk_ahp'...
  ✅ Database 'spk_ahp' created/ready
  Creating BCNF schema (10 tables)...
    [1/10] ✓
    [2/10] ✓
    [3/10] ✓
    [4/10] ✓
    [5/10] ✓
    [6/10] ✓
    [7/10] ✓
    [8/10] ✓
    [9/10] ✓
    [10/10] ✓
  ✅ All tables created/ready
  Inserting default kriteria...
  ✅ Default data inserted (4 kriteria)
================================================== ======
✅ Database initialization complete!

✅ Application ready!

 * Serving Flask app 'App'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
"""


# ========================================
# PERBANDINGAN: SEBELUM vs SESUDAH
# ========================================

"""
SEBELUM (Manual Setup):
1. User harus jalankan 3 script terpisah:
   - spk_ahp_bcnf.sql
   - migration_to_bcnf.sql
   - Jangan lupa insert default kriteria

2. Ribet, error-prone, sulit troubleshoot

3. Setiap deploy, harus setup manual lagi


SESUDAH (Auto-Setup):
1. User hanya perlu: python App.py
2. Database otomatis ter-setup
3. Semua tabel + default data siap
4. Setiap deploy, automatic

Benefit:
✅ Simpler onboarding
✅ No manual SQL steps
✅ Reproducible setup
✅ Better for team development
✅ Easy for deployment
"""


# ========================================
# KONFIGURASI CUSTOM (JIKA DIPERLUKAN)
# ========================================

"""
Jika MySQL Anda menggunakan password atau port berbeda,
edit di db_autosetup.py:

class DatabaseAutoSetup:
    DB_CONFIG = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'your_password',  # ← Ganti di sini
        'charset': 'utf8mb4',
        'autocommit': False,
    }
    
    DATABASE_NAME = 'spk_ahp'

Atau buat custom config di App.py:

from db_autosetup import DatabaseAutoSetup

custom_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'port': 3306,
}

setup = DatabaseAutoSetup(custom_config)
setup.init_database()
"""


# ========================================
# NEXT STEPS
# ========================================

"""
✅ 1. Auto-setup database (ini file)
📝 2. Update database queries (gunakan db_helper_bcnf.py)
🧪 3. Test aplikasi dengan data BCNF
🔄 4. Migrate data lama (optional)
🚀 5. Deploy ke production

Lihat dokumentasi lengkap di:
- CARA_MENJALANKAN_MIGRATION.md
- PANDUAN_IMPLEMENTASI_BCNF.md
- NORMALISASI_BCNF_DOKUMENTASI.md
"""
