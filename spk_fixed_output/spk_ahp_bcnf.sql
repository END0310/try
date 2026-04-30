-- ========================================
-- NORMALISASI DATABASE SPK AHP KE BCNF
-- ========================================
-- Database: spk_ahp (BCNF Normalized)
-- Deskripsi: Struktur database telah dinormalisasi ke BCNF
--            dengan pemisahan concerns dan eliminasi redundansi
-- ========================================

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE */;
/*!40101 SET NAMES utf8mb4 */;

-- ========================================
-- Tabel 1: KRITERIA (Standar AHP Fixed)
-- ========================================
-- BCNF: Setiap atribut hanya bergantung pada Primary Key
-- Tidak ada JSON, atomic values
CREATE TABLE `kriteria` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nama` VARCHAR(255) NOT NULL UNIQUE,
  `deskripsi` TEXT,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_nama` (`nama`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert data kriteria default
INSERT INTO `kriteria` (`nama`, `deskripsi`) VALUES
('Tingkat Kerusakan', 'Evaluasi tingkat kerusakan perangkat/fasilitas'),
('Dampak terhadap Akademik', 'Evaluasi dampak terhadap proses akademik'),
('Frekuensi Penggunaan', 'Evaluasi frekuensi penggunaan fasilitas'),
('Biaya Perbaikan', 'Evaluasi estimasi biaya perbaikan');

-- ========================================
-- Tabel 2: ALTERNATIF (Kandidat yang akan dipilih)
-- ========================================
-- BCNF: Primary Key + Atomicity
CREATE TABLE `alternatif` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nama` VARCHAR(255) NOT NULL,
  `deskripsi` TEXT,
  `status` ENUM('aktif', 'nonaktif', 'archived') DEFAULT 'aktif',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_nama` (`nama`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ========================================
-- Tabel 3: ANALISIS (Header Analisis)
-- ========================================
-- BCNF: Menyimpan metadata analisis tanpa JSON
CREATE TABLE `analisis` (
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

-- ========================================
-- Tabel 4: KRITERIA_WEIGHT (Bobot Kriteria per Analisis)
-- ========================================
-- BCNF: Normalisasi dengan foreign keys
CREATE TABLE `kriteria_weight` (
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

-- ========================================
-- Tabel 5: ALTERNATIF_SCORE (Skor Alternatif per Kriteria per Analisis)
-- ========================================
-- BCNF: Decomposition untuk eliminate multivalued dependency
CREATE TABLE `alternatif_score` (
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

-- ========================================
-- Tabel 6: ALTERNATIF_RANKING (Hasil Ranking Alternatif per Analisis)
-- ========================================
-- BCNF: Hasil akhir dengan denormalisasi minimal untuk performance
CREATE TABLE `alternatif_ranking` (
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

-- ========================================
-- Tabel 7: PREDIKSI (History Keputusan)
-- ========================================
-- BCNF: Menyimpan keputusan yang diambil dan link ke analisis
CREATE TABLE `prediksi` (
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

-- ========================================
-- Tabel 8: PAIRWISE_COMPARISON (Matrik Perbandingan Kriteria)
-- ========================================
-- BCNF: Menyimpan perbandingan berpasangan AHP
CREATE TABLE `pairwise_comparison` (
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

-- ========================================
-- Tabel 9: PAIRWISE_ALTERNATIF (Matrik Perbandingan Alternatif per Kriteria)
-- ========================================
-- BCNF: Menyimpan perbandingan alternatif untuk setiap kriteria
CREATE TABLE `pairwise_alternatif` (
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

-- ========================================
-- Tabel 10: AUDIT_LOG (Tracking & Compliance)
-- ========================================
-- BCNF: Atomicity dan single responsibility
CREATE TABLE `audit_log` (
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

-- ========================================
-- VIEW: v_analisis_summary (Untuk Reporting)
-- ========================================
-- Mempermudah query report tanpa mengorbankan normalisasi
CREATE VIEW `v_analisis_summary` AS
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

-- ========================================
-- VIEW: v_top_alternatif (Untuk Dashboard)
-- ========================================
-- Menampilkan top 5 alternatif berdasarkan ranking
CREATE VIEW `v_top_alternatif` AS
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

-- ========================================
-- Triggers untuk Audit Logging
-- ========================================
DELIMITER $$

CREATE TRIGGER tr_analisis_insert AFTER INSERT ON analisis
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (analisis_id, action, deskripsi) 
    VALUES (NEW.id, 'ANALISIS_BUAT', CONCAT('Analisis baru dibuat dengan ', NEW.jumlah_alternatif, ' alternatif'));
END$$

CREATE TRIGGER tr_prediksi_insert AFTER INSERT ON prediksi
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (analisis_id, action, deskripsi) 
    VALUES (NEW.analisis_id, 'PREDIKSI_BUAT', 'Prediksi/rekomendasi dibuat');
END$$

DELIMITER ;

-- ========================================
-- Indexes untuk Performance Optimization
-- ========================================

-- Composite indexes untuk queries umum
CREATE INDEX idx_analisis_alternatif_ranking ON alternatif_ranking(analisis_id, ranking_posisi);
CREATE INDEX idx_analisis_kriteria_weight ON kriteria_weight(analisis_id, weight DESC);

-- ========================================
-- NOTES:
-- ========================================
-- 1. BCNF Compliance:
--    - Setiap non-key attribute fully dependent pada Primary Key
--    - Tidak ada partial dependencies
--    - Tidak ada transitive dependencies
--    - Setiap determinant adalah candidate key
--
-- 2. Eliminasi Anomali:
--    - Insertion Anomaly: Sudah diatasi dengan FK constraints
--    - Deletion Anomaly: Sudah diatasi dengan FK constraints
--    - Update Anomaly: Sudah diatasi dengan atomic values
--
-- 3. Atomicity:
--    - Tidak ada JSON/TEXT untuk structured data
--    - Setiap nilai disimpan secara atomic
--
-- 4. Referential Integrity:
--    - Foreign keys menjamin data consistency
--
-- 5. Performance:
--    - Strategic indexes untuk query optimization
--    - Views untuk complex queries tanpa denormalisasi
--    - Trigger untuk automatic audit logging
-- ========================================

COMMIT;
