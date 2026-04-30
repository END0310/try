# 🚀 CARA MENJALANKAN DATABASE MIGRATION BCNF

## ⚡ QUICK START (3 Step Mudah)

### **OPTION 1: Run Langsung dari Python Terminal** ✅ (PALING MUDAH)

```bash
# 1. Buka terminal/PowerShell di folder project
cd c:\Users\END\Downloads\Application_SPK_Lassttttttt\spk_fixed

# 2. Run script migration
python db_migration_manager.py

# 3. Tunggu selesai - Database otomatis ter-update!
```

**Output yang akan muncul:**
```
==============================================================
DATABASE MIGRATION TO BCNF - START
==============================================================

✅ Connected to MySQL database: spk_ahp

📦 Backing up old tables...
  ✅ Backed up analysis_history → analysis_history_backup_20260430_153000

📋 Creating BCNF schema...
  [1/10] Executing: CREATE TABLE IF NOT EXISTS `kriteria`...
  [2/10] Executing: CREATE TABLE IF NOT EXISTS `alternatif`...
  ...
✅ BCNF Schema Creation - Success!

📝 Inserting default kriteria...
✅ Default Kriteria Insertion - Success!

📊 Database Statistics After Migration:
------------------------------------------------------------
  Kriteria                 :     4 records
  Alternatif               :     0 records
  Analisis                 :     0 records
  Kriteria Weight          :     0 records
  Alternatif Ranking       :     0 records
  Prediksi                 :     0 records
  Pairwise Comparison      :     0 records
  Pairwise Alternatif      :     0 records
  Audit Log                :     0 records
------------------------------------------------------------

==============================================================
✅ MIGRATION COMPLETED SUCCESSFULLY!
==============================================================
```

---

### **OPTION 2: Auto-Setup Saat Aplikasi Mulai**

Edit file **App.py**, tambahkan ini di bagian atas sebelum routes:

```python
# ===== Di bagian IMPORTS =====
from db_autosetup import init_database

# ===== Di bagian INITIALIZATION (sebelum app.route) =====
# Auto-setup database on startup
print("\n🔧 Initializing database...")
if not init_database():
    print("⚠️  Database setup skipped or already exists")

# ===== Kemudian jalankan aplikasi biasa =====
if __name__ == '__main__':
    app.run(debug=True)
```

**Sekarang setiap kali run app, database otomatis di-setup!**

```bash
python App.py

# Output:
# 🔧 Initializing database...
# 🔧 Database Auto-Setup (BCNF)
# ✅ Database initialization complete!
# * Running on http://127.0.0.1:5000/
```

---

### **OPTION 3: Setup Route di Aplikasi**

Tambahkan route khusus untuk setup:

```python
from db_autosetup import init_database

@app.route('/setup', methods=['GET', 'POST'])
def setup():
    """Setup database via browser"""
    if request.method == 'POST':
        success = init_database()
        if success:
            return render_template('setup_success.html', message="Database berhasil di-setup!")
        else:
            return render_template('setup_error.html', error="Gagal setup database")
    
    return render_template('setup.html')
```

**Kemudian akses di browser:**
```
http://localhost:5000/setup
```

---

## 📋 Penjelasan File

### `db_migration_manager.py` 
- ✅ **Standalone script** - bisa langsung dijalankan
- Backup tabel lama otomatis
- Execute schema BCNF
- Insert default kriteria
- Show statistics

### `db_autosetup.py`
- ✅ **Bisa diimport ke App.py**
- Auto-create database + tables
- Auto-insert default data
- Tidak backup tabel lama (safe untuk production)

### `setup_database.py`
- Wrapper untuk `db_migration_manager.py`
- Bisa run dari GUI jika diperlukan

---

## 🔍 Cara Verify Berhasil

### **Via Python:**
```python
import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',  # Ganti jika ada password
    database='spk_ahp'
)

cursor = conn.cursor()

# Check tabel BCNF
cursor.execute("SHOW TABLES")
tables = cursor.fetchall()
print("Tables in database:")
for table in tables:
    print(f"  - {table[0]}")

# Check default kriteria
cursor.execute("SELECT COUNT(*) FROM kriteria")
print(f"\nTotal kriteria: {cursor.fetchone()[0]}")

cursor.close()
conn.close()
```

### **Via MySQL CLI:**
```bash
# Connect ke MySQL
mysql -u root -p

# Di dalam MySQL prompt:
use spk_ahp;
SHOW TABLES;
SELECT * FROM kriteria;
```

### **Via MySQL Workbench:**
1. Buka MySQL Workbench
2. Connect ke localhost
3. Refresh database list
4. Expand `spk_ahp` database
5. Lihat 10 tabel BCNF sudah ada

---

## ⚠️ Troubleshooting

### Error: "Cannot connect to MySQL"
```
❌ Error: Can't connect to MySQL server on 'localhost'
```

**Solusi:**
```bash
# 1. Pastikan MySQL sudah running
# Windows: 
mysql -u root -p  # Test koneksi

# 2. Jika tidak bisa, start MySQL service:
# Windows (PowerShell as Admin):
net start MySQL80  # atau MySQL57, MySQL56, dll

# 3. Atau jika menggunakan XAMPP:
# Buka XAMPP Control Panel → Start MySQL
```

### Error: "Access denied for user 'root'"
```
❌ Error: Access denied for user 'root'@'localhost'
```

**Solusi:**
```python
# Edit DB_CONFIG di db_migration_manager.py:
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD',  # ← Ganti dengan password MySQL Anda
    'database': 'spk_ahp',
    ...
}
```

### Error: "Table already exists"
```
⚠️ Warning: Table 'kriteria' already exists
```

**Ini normal!** Artinya:
- Tabel sudah ada dari run sebelumnya
- Script akan skip dan lanjut
- Tidak ada data yang dihapus

Jika ingin fresh start:
```sql
-- Drop semua tabel
DROP TABLE IF EXISTS pairwise_alternatif;
DROP TABLE IF EXISTS pairwise_comparison;
DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS prediksi;
DROP TABLE IF EXISTS alternatif_ranking;
DROP TABLE IF EXISTS alternatif_score;
DROP TABLE IF EXISTS kriteria_weight;
DROP TABLE IF EXISTS analisis;
DROP TABLE IF EXISTS alternatif;
DROP TABLE IF EXISTS kriteria;

-- Kemudian run migration lagi:
python db_migration_manager.py
```

---

## 📊 Status Database Setelah Setup

Setelah successful migration, status database:

```
Kriteria              : 4 records  (Tingkat Kerusakan, Dampak Akademik, dll)
Alternatif            : 0 records  (Akan bertambah saat input data)
Analisis              : 0 records  (Akan bertambah saat create analisis)
Kriteria Weight       : 0 records  (Akan bertambah saat save hasil)
Alternatif Score      : 0 records  (Atomic scores per kriteria)
Alternatif Ranking    : 0 records  (Hasil ranking final)
Prediksi              : 0 records  (Rekomendasi yang dibuat)
Pairwise Comparison   : 0 records  (Matrik perbandingan kriteria)
Pairwise Alternatif   : 0 records  (Matrik perbandingan alternatif)
Audit Log             : 0 records  (Automatic logging)
```

---

## 🎯 Next Steps Setelah Migration

1. ✅ **Database BCNF sudah ready**
2. 📝 **Update App.py** (gunakan `db_helper_bcnf.py` untuk queries)
3. 🧪 **Test aplikasi** dengan data baru
4. 🔄 **Migrate data lama** (optional, lihat `migration_to_bcnf.sql`)
5. 🚀 **Deploy ke production**

---

## 💡 Tips

### Tip 1: Auto-Setup di Startup Aplikasi
```python
# App.py
from db_autosetup import init_database

# Sebelum app.run():
init_database()
```

### Tip 2: Setup dalam Development
```python
# Hanya setup jika belum ada
if not DatabaseAutoSetup().database_exists():
    init_database()
```

### Tip 3: Backup Otomatis
```python
# db_migration_manager.py sudah auto-backup
# Tabel lama akan di-rename dengan timestamp
# analysis_history_backup_20260430_153000
# prediksi_backup_20260430_153000
```

### Tip 4: Migration Atomicity
```
Semua tabel di-create dalam satu transaction
Jika ada error, semua di-rollback
Tidak ada partial migration
```

---

## ✅ Checklist Setelah Setup

- [ ] Run `python db_migration_manager.py` berhasil
- [ ] Tidak ada error messages
- [ ] MySQL Workbench/CLI menunjukkan 10 tabel baru
- [ ] Tabel `kriteria` ada 4 records default
- [ ] Foreign keys ter-create dengan benar
- [ ] Views `v_analisis_summary` dan `v_top_alternatif` ada
- [ ] Audit log table ready
- [ ] Tabel lama ter-backup (jika ada)

---

## 📞 Quick Command Reference

```bash
# 1. Migration dengan backup
python db_migration_manager.py

# 2. Auto-setup (di App.py)
from db_autosetup import init_database
init_database()

# 3. Verify dengan MySQL CLI
mysql -u root -p spk_ahp
SHOW TABLES;
SELECT * FROM kriteria;

# 4. Fresh start (drop semua)
mysql -u root -p spk_ahp < drop_all_tables.sql

# 5. Check database size
SELECT table_name, round(((data_length + index_length) / 1024 / 1024), 2) AS size_mb
FROM information_schema.TABLES 
WHERE table_schema = 'spk_ahp';
```

---

## 🎉 Selesai!

Database Anda sudah termigrasi ke BCNF dan ready to use!

Untuk pertanyaan lebih lanjut, baca dokumentasi lengkap:
- `NORMALISASI_BCNF_DOKUMENTASI.md` - Penjelasan detail
- `PANDUAN_IMPLEMENTASI_BCNF.md` - Integration guide
- `ER_DIAGRAM_BCNF.md` - Schema & relationships

---

**Last Updated:** April 30, 2026  
**Status:** ✅ Ready for Production
