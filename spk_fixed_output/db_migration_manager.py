"""
Database Migration & Setup Manager
File: db_migration_manager.py
Deskripsi: Script untuk auto-execute migration ke BCNF langsung ke MySQL
"""

import mysql.connector
from mysql.connector import Error
import sys
from datetime import datetime

# Konfigurasi Database
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # Ganti dengan password MySQL Anda jika ada
    'database': 'spk_ahp',
    'charset': 'utf8mb4',
    'autocommit': False,
}

# ========================================
# SCHEMA BCNF SQL STATEMENTS
# ========================================

SCHEMA_BCNF_SQL = """
-- ===== TABEL 1: KRITERIA =====
CREATE TABLE IF NOT EXISTS `kriteria` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nama` VARCHAR(255) NOT NULL UNIQUE,
  `deskripsi` TEXT,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_nama` (`nama`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 2: ALTERNATIF =====
CREATE TABLE IF NOT EXISTS `alternatif` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nama` VARCHAR(255) NOT NULL,
  `deskripsi` TEXT,
  `status` ENUM('aktif', 'nonaktif', 'archived') DEFAULT 'aktif',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_nama` (`nama`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 3: ANALISIS =====
CREATE TABLE IF NOT EXISTS `analisis` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `created_at` DATETIME NOT NULL,
  `jumlah_kriteria` INT NOT NULL,
  `jumlah_alternatif` INT NOT NULL,
  `consistency_ratio` DOUBLE NOT NULL,
  `total_score` DOUBLE NOT NULL,
  `status` ENUM('draft', 'final', 'archived') DEFAULT 'draft',
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 4: KRITERIA_WEIGHT =====
CREATE TABLE IF NOT EXISTS `kriteria_weight` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `kriteria_id` INT NOT NULL,
  `weight` DOUBLE NOT NULL,
  `ranking` INT,
  UNIQUE KEY `uk_analisis_kriteria` (`analisis_id`, `kriteria_id`),
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  KEY `idx_weight` (`weight`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 5: ALTERNATIF_SCORE =====
CREATE TABLE IF NOT EXISTS `alternatif_score` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `alternatif_id` INT NOT NULL,
  `kriteria_id` INT NOT NULL,
  `skor` DOUBLE NOT NULL,
  UNIQUE KEY `uk_analisis_alternatif_kriteria` (`analisis_id`, `alternatif_id`, `kriteria_id`),
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  KEY `idx_alternatif` (`alternatif_id`),
  KEY `idx_kriteria` (`kriteria_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 6: ALTERNATIF_RANKING =====
CREATE TABLE IF NOT EXISTS `alternatif_ranking` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `alternatif_id` INT NOT NULL,
  `ranking_posisi` INT NOT NULL,
  `total_skor` DOUBLE NOT NULL,
  UNIQUE KEY `uk_analisis_alternatif` (`analisis_id`, `alternatif_id`),
  UNIQUE KEY `uk_analisis_posisi` (`analisis_id`, `ranking_posisi`),
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  KEY `idx_ranking_posisi` (`ranking_posisi`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 7: PREDIKSI =====
CREATE TABLE IF NOT EXISTS `prediksi` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `alternatif_id_terpilih` INT NOT NULL,
  `alasan_pemilihan` TEXT,
  `created_at` DATETIME NOT NULL,
  `status` ENUM('recommendation', 'approved', 'rejected') DEFAULT 'recommendation',
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE RESTRICT,
  FOREIGN KEY (`alternatif_id_terpilih`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 8: PAIRWISE_COMPARISON =====
CREATE TABLE IF NOT EXISTS `pairwise_comparison` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `kriteria1_id` INT NOT NULL,
  `kriteria2_id` INT NOT NULL,
  `nilai_perbandingan` DOUBLE NOT NULL,
  UNIQUE KEY `uk_analisis_kriteria_pair` (`analisis_id`, `kriteria1_id`, `kriteria2_id`),
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`kriteria1_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  FOREIGN KEY (`kriteria2_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  KEY `idx_kriteria1` (`kriteria1_id`),
  KEY `idx_kriteria2` (`kriteria2_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 9: PAIRWISE_ALTERNATIF =====
CREATE TABLE IF NOT EXISTS `pairwise_alternatif` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT NOT NULL,
  `kriteria_id` INT NOT NULL,
  `alternatif1_id` INT NOT NULL,
  `alternatif2_id` INT NOT NULL,
  `nilai_perbandingan` DOUBLE NOT NULL,
  UNIQUE KEY `uk_analisis_kriteria_alt_pair` (`analisis_id`, `kriteria_id`, `alternatif1_id`, `alternatif2_id`),
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  FOREIGN KEY (`alternatif1_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  FOREIGN KEY (`alternatif2_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  KEY `idx_kriteria` (`kriteria_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== TABEL 10: AUDIT_LOG =====
CREATE TABLE IF NOT EXISTS `audit_log` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `analisis_id` INT,
  `action` VARCHAR(100) NOT NULL,
  `deskripsi` TEXT,
  `user_agent` VARCHAR(255),
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE SET NULL,
  KEY `idx_created_at` (`created_at`),
  KEY `idx_action` (`action`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ===== VIEWS =====
CREATE OR REPLACE VIEW `v_analisis_summary` AS
SELECT 
    a.id,
    a.created_at,
    a.jumlah_kriteria,
    a.jumlah_alternatif,
    a.consistency_ratio,
    a.total_score,
    a.status,
    COUNT(DISTINCT ar.alternatif_id) as alternatif_dievaluasi
FROM analisis a
LEFT JOIN alternatif_ranking ar ON a.id = ar.analisis_id
GROUP BY a.id, a.created_at, a.jumlah_kriteria, a.jumlah_alternatif, a.consistency_ratio, a.total_score, a.status;

CREATE OR REPLACE VIEW `v_top_alternatif` AS
SELECT 
    ar.analisis_id,
    alt.nama as alternatif_nama,
    ar.ranking_posisi,
    ar.total_skor,
    a.created_at,
    a.status
FROM alternatif_ranking ar
JOIN alternatif alt ON ar.alternatif_id = alt.id
JOIN analisis a ON ar.analisis_id = a.id
WHERE ar.ranking_posisi <= 5
ORDER BY ar.analisis_id DESC, ar.ranking_posisi ASC;
"""

INSERT_KRITERIA_SQL = """
INSERT IGNORE INTO `kriteria` (`nama`, `deskripsi`) VALUES
('Tingkat Kerusakan', 'Evaluasi tingkat kerusakan perangkat/fasilitas'),
('Dampak terhadap Akademik', 'Evaluasi dampak terhadap proses akademik'),
('Frekuensi Penggunaan', 'Evaluasi frekuensi penggunaan fasilitas'),
('Biaya Perbaikan', 'Evaluasi estimasi biaya perbaikan');
"""


class DatabaseMigrationManager:
    """Manager untuk migrasi database ke BCNF"""
    
    def __init__(self, db_config):
        """Initialize dengan config database"""
        self.db_config = db_config
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Connect ke database"""
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print(f"✅ Connected to MySQL database: {self.db_config['database']}")
            return True
        except Error as e:
            print(f"❌ Error connecting to MySQL: {e}")
            return False
    
    def disconnect(self):
        """Disconnect dari database"""
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
            print("✅ Disconnected from MySQL")
    
    def execute_sql(self, sql_script, description=""):
        """
        Execute SQL script
        Membagi statement dengan `;` dan execute satu per satu
        """
        try:
            statements = [s.strip() for s in sql_script.split(';') if s.strip()]
            
            for i, statement in enumerate(statements, 1):
                print(f"  [{i}/{len(statements)}] Executing: {statement[:60]}...")
                self.cursor.execute(statement)
            
            self.conn.commit()
            print(f"✅ {description} - Success!")
            return True
            
        except Error as e:
            self.conn.rollback()
            print(f"❌ Error executing SQL: {e}")
            return False
    
    def backup_old_tables(self):
        """Backup tabel lama sebelum migration"""
        try:
            print("\n📦 Backing up old tables...")
            
            # Check apakah tabel lama ada
            self.cursor.execute(
                "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA='spk_ahp' AND TABLE_NAME IN ('analysis_history', 'prediksi')"
            )
            existing_tables = [row[0] for row in self.cursor.fetchall()]
            
            if not existing_tables:
                print("  No old tables found. Skipping backup.")
                return True
            
            # Rename tabel lama
            for table in existing_tables:
                backup_name = f"{table}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                self.cursor.execute(f"RENAME TABLE `{table}` TO `{backup_name}`")
                print(f"  ✅ Backed up {table} → {backup_name}")
            
            self.conn.commit()
            return True
            
        except Error as e:
            self.conn.rollback()
            print(f"❌ Error backing up tables: {e}")
            return False
    
    def create_bcnf_schema(self):
        """Create BCNF schema"""
        print("\n📋 Creating BCNF schema...")
        return self.execute_sql(SCHEMA_BCNF_SQL, "BCNF Schema Creation")
    
    def insert_default_kriteria(self):
        """Insert default kriteria"""
        print("\n📝 Inserting default kriteria...")
        return self.execute_sql(INSERT_KRITERIA_SQL, "Default Kriteria Insertion")
    
    def get_database_stats(self):
        """Get statistik database setelah migration"""
        try:
            stats = {}
            
            queries = {
                'Kriteria': 'SELECT COUNT(*) FROM kriteria',
                'Alternatif': 'SELECT COUNT(*) FROM alternatif',
                'Analisis': 'SELECT COUNT(*) FROM analisis',
                'Kriteria Weight': 'SELECT COUNT(*) FROM kriteria_weight',
                'Alternatif Score': 'SELECT COUNT(*) FROM alternatif_score',
                'Alternatif Ranking': 'SELECT COUNT(*) FROM alternatif_ranking',
                'Prediksi': 'SELECT COUNT(*) FROM prediksi',
                'Pairwise Comparison': 'SELECT COUNT(*) FROM pairwise_comparison',
                'Pairwise Alternatif': 'SELECT COUNT(*) FROM pairwise_alternatif',
                'Audit Log': 'SELECT COUNT(*) FROM audit_log',
            }
            
            for name, query in queries.items():
                self.cursor.execute(query)
                count = self.cursor.fetchone()[0]
                stats[name] = count
            
            return stats
            
        except Error as e:
            print(f"❌ Error getting stats: {e}")
            return {}
    
    def run_full_migration(self, backup_old=True):
        """
        Run full migration process
        
        Steps:
        1. Connect to database
        2. (Optional) Backup old tables
        3. Create BCNF schema
        4. Insert default kriteria
        5. Show statistics
        """
        print("\n" + "="*60)
        print("DATABASE MIGRATION TO BCNF - START")
        print("="*60)
        
        # Step 1: Connect
        if not self.connect():
            return False
        
        try:
            # Step 2: Backup old tables (optional)
            if backup_old:
                if not self.backup_old_tables():
                    print("⚠️  Backup failed, continuing anyway...")
            
            # Step 3: Create BCNF schema
            if not self.create_bcnf_schema():
                print("❌ Failed to create BCNF schema")
                return False
            
            # Step 4: Insert default kriteria
            if not self.insert_default_kriteria():
                print("⚠️  Warning: Failed to insert default kriteria")
            
            # Step 5: Show statistics
            print("\n📊 Database Statistics After Migration:")
            print("-" * 60)
            stats = self.get_database_stats()
            for name, count in stats.items():
                print(f"  {name:<25} : {count:>5} records")
            print("-" * 60)
            
            print("\n" + "="*60)
            print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
            print("="*60)
            print("\nNotes:")
            print("  • Old tables have been backed up with timestamp")
            print("  • BCNF schema is now ready to use")
            print("  • You can now run the application with new schema")
            print("  • To restore old tables if needed, rename backup tables back")
            print("\n")
            
            return True
            
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
            
        finally:
            self.disconnect()


def main():
    """Main function - Run migration"""
    print("\n🔧 SPK AHP Database Migration Tool")
    print("Migrating to BCNF Normalization\n")
    
    # Config database
    db_config = DB_CONFIG.copy()
    
    # Check koneksi terlebih dahulu
    try:
        test_conn = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password']
        )
        test_conn.close()
        print(f"✅ MySQL Server is running on {db_config['host']}")
    except Error as e:
        print(f"❌ Cannot connect to MySQL Server on {db_config['host']}")
        print(f"   Error: {e}")
        print(f"\n   Please ensure MySQL is running and accessible.")
        print(f"   Update DB_CONFIG in this script if needed.")
        return False
    
    # Create database if not exists
    try:
        print(f"\n📂 Checking/Creating database '{db_config['database']}'...")
        conn = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password']
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_config['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.close()
        conn.close()
        print(f"✅ Database '{db_config['database']}' ready")
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False
    
    # Run migration
    migration_manager = DatabaseMigrationManager(db_config)
    success = migration_manager.run_full_migration(backup_old=True)
    
    return success


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
