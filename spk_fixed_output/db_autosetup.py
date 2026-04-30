"""
Database Auto-Setup Integration for Flask App
File: db_autosetup.py
Deskripsi: Auto-initialize BCNF database jika belum ada

Import ini ke App.py dan call init_database() pada startup
"""

import mysql.connector
from mysql.connector import Error
import json
from datetime import datetime
import sys


class DatabaseAutoSetup:
    """Auto-setup database BCNF on first run"""
    
    DB_CONFIG = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': '',
        'charset': 'utf8mb4',
        'autocommit': False,
    }
    
    DATABASE_NAME = 'spk_ahp'
    
    # SQL untuk create semua tabel BCNF
    SCHEMA_SQL = [
        # 1. Kriteria
        """CREATE TABLE IF NOT EXISTS `kriteria` (
          `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
          `nama` VARCHAR(255) NOT NULL UNIQUE,
          `deskripsi` TEXT,
          `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          KEY `idx_nama` (`nama`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 2. Alternatif
        """CREATE TABLE IF NOT EXISTS `alternatif` (
          `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
          `nama` VARCHAR(255) NOT NULL,
          `deskripsi` TEXT,
          `status` ENUM('aktif', 'nonaktif', 'archived') DEFAULT 'aktif',
          `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          UNIQUE KEY `uk_nama` (`nama`),
          KEY `idx_status` (`status`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 3. Analisis
        """CREATE TABLE IF NOT EXISTS `analisis` (
          `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
          `created_at` DATETIME NOT NULL,
          `jumlah_kriteria` INT NOT NULL,
          `jumlah_alternatif` INT NOT NULL,
          `consistency_ratio` DOUBLE NOT NULL,
          `total_score` DOUBLE NOT NULL,
          `status` ENUM('draft', 'final', 'archived') DEFAULT 'draft',
          KEY `idx_created_at` (`created_at`),
          KEY `idx_status` (`status`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 4. Kriteria Weight
        """CREATE TABLE IF NOT EXISTS `kriteria_weight` (
          `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
          `analisis_id` INT NOT NULL,
          `kriteria_id` INT NOT NULL,
          `weight` DOUBLE NOT NULL,
          `ranking` INT,
          UNIQUE KEY `uk_analisis_kriteria` (`analisis_id`, `kriteria_id`),
          FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
          FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
          KEY `idx_weight` (`weight`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 5. Alternatif Score
        """CREATE TABLE IF NOT EXISTS `alternatif_score` (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 6. Alternatif Ranking
        """CREATE TABLE IF NOT EXISTS `alternatif_ranking` (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 7. Prediksi
        """CREATE TABLE IF NOT EXISTS `prediksi` (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 8. Pairwise Comparison
        """CREATE TABLE IF NOT EXISTS `pairwise_comparison` (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 9. Pairwise Alternatif
        """CREATE TABLE IF NOT EXISTS `pairwise_alternatif` (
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        
        # 10. Audit Log
        """CREATE TABLE IF NOT EXISTS `audit_log` (
          `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
          `analisis_id` INT,
          `action` VARCHAR(100) NOT NULL,
          `deskripsi` TEXT,
          `user_agent` VARCHAR(255),
          `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE SET NULL,
          KEY `idx_created_at` (`created_at`),
          KEY `idx_action` (`action`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
    ]
    
    # Default kriteria yang di-insert
    DEFAULT_KRITERIA = [
        ('Tingkat Kerusakan', 'Evaluasi tingkat kerusakan perangkat/fasilitas'),
        ('Dampak terhadap Akademik', 'Evaluasi dampak terhadap proses akademik'),
        ('Frekuensi Penggunaan', 'Evaluasi frekuensi penggunaan fasilitas'),
        ('Biaya Perbaikan', 'Evaluasi estimasi biaya perbaikan'),
    ]
    
    def __init__(self, db_config=None):
        """Initialize dengan optional custom config"""
        if db_config:
            self.DB_CONFIG.update(db_config)
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Connect ke MySQL server (tanpa specify database dulu)"""
        try:
            cfg = self.DB_CONFIG.copy()
            cfg.pop('database', None)  # Remove database name untuk create DB
            self.conn = mysql.connector.connect(**cfg)
            self.cursor = self.conn.cursor()
            return True
        except Error as e:
            print(f"❌ Connection Error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect dari database"""
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
    
    def database_exists(self):
        """Check apakah database sudah ada"""
        try:
            cfg = self.DB_CONFIG.copy()
            cfg.pop('database', None)
            conn = mysql.connector.connect(**cfg)
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '{self.DATABASE_NAME}'"
            )
            result = cursor.fetchone() is not None
            cursor.close()
            conn.close()
            return result
        except:
            return False
    
    def table_exists(self, table_name):
        """Check apakah tabel sudah ada"""
        try:
            cfg = self.DB_CONFIG.copy()
            cfg['database'] = self.DATABASE_NAME
            conn = mysql.connector.connect(**cfg)
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA='{self.DATABASE_NAME}' AND TABLE_NAME='{table_name}'"
            )
            result = cursor.fetchone() is not None
            cursor.close()
            conn.close()
            return result
        except:
            return False
    
    def create_database(self):
        """Create database jika belum ada"""
        try:
            if not self.connect():
                return False
            
            print(f"  Creating database '{self.DATABASE_NAME}'...")
            self.cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.DATABASE_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            self.cursor.execute(f"USE `{self.DATABASE_NAME}`")
            self.conn.commit()
            
            print(f"  ✅ Database '{self.DATABASE_NAME}' created/ready")
            return True
            
        except Error as e:
            print(f"  ❌ Error creating database: {e}")
            return False
    
    def create_tables(self):
        """Create semua tabel BCNF"""
        try:
            # Connect dengan database name
            cfg = self.DB_CONFIG.copy()
            cfg['database'] = self.DATABASE_NAME
            self.conn = mysql.connector.connect(**cfg)
            self.cursor = self.conn.cursor()
            
            print(f"  Creating BCNF schema ({len(self.SCHEMA_SQL)} tables)...")
            
            for i, sql in enumerate(self.SCHEMA_SQL, 1):
                try:
                    self.cursor.execute(sql)
                    self.conn.commit()
                    print(f"    [{i}/{len(self.SCHEMA_SQL)}] ✓")
                except Error as e:
                    if 'already exists' not in str(e):
                        print(f"    [{i}/{len(self.SCHEMA_SQL)}] ⚠️  {e}")
                    self.conn.rollback()
            
            print(f"  ✅ All tables created/ready")
            return True
            
        except Error as e:
            print(f"  ❌ Error creating tables: {e}")
            return False
    
    def insert_default_data(self):
        """Insert default kriteria"""
        try:
            cfg = self.DB_CONFIG.copy()
            cfg['database'] = self.DATABASE_NAME
            self.conn = mysql.connector.connect(**cfg)
            self.cursor = self.conn.cursor()
            
            print(f"  Inserting default kriteria...")
            
            for nama, deskripsi in self.DEFAULT_KRITERIA:
                try:
                    self.cursor.execute(
                        "INSERT IGNORE INTO kriteria (nama, deskripsi) VALUES (%s, %s)",
                        (nama, deskripsi)
                    )
                except:
                    pass
            
            self.conn.commit()
            
            # Verify
            self.cursor.execute("SELECT COUNT(*) FROM kriteria")
            count = self.cursor.fetchone()[0]
            print(f"  ✅ Default data inserted ({count} kriteria)")
            
            return True
            
        except Error as e:
            print(f"  ❌ Error inserting default data: {e}")
            return False
    
    def init_database(self):
        """
        Initialize database - main function
        
        Steps:
        1. Check & create database
        2. Check & create tables
        3. Insert default data
        
        Returns: True if success
        """
        print("\n🔧 Database Auto-Setup (BCNF)")
        print("-" * 50)
        
        # Step 1: Create database
        if not self.create_database():
            return False
        
        # Step 2: Create tables
        if not self.create_tables():
            return False
        
        # Step 3: Insert default data
        if not self.insert_default_data():
            return False
        
        self.disconnect()
        print("-" * 50)
        print("✅ Database initialization complete!\n")
        return True


# Convenience function untuk langsung call dari App.py
def init_database(db_config=None):
    """
    Quick init function
    
    Usage dalam App.py:
        from db_autosetup import init_database
        
        if __name__ == '__main__':
            init_database()  # Auto-setup database
            app.run()
    """
    setup = DatabaseAutoSetup(db_config)
    return setup.init_database()


if __name__ == '__main__':
    # Test/standalone usage
    init_database()
