-- ========================================
-- MIGRATION SCRIPT: Konversi dari struktur lama ke BCNF
-- ========================================
-- Script ini akan:
-- 1. Membaca data dari tabel lama
-- 2. Memproses JSON dan mengatomickan data
-- 3. Insert ke tabel baru BCNF
-- ========================================

-- STEP 1: Verifikasi bahwa tabel baru sudah ada
-- Jika belum, jalankan spk_ahp_bcnf.sql terlebih dahulu

-- STEP 2: Migrasi Alternatif (dari prediksi dan analisis)
INSERT INTO alternatif (nama, deskripsi, status)
SELECT DISTINCT 
    JSON_UNQUOTE(JSON_EXTRACT(CONCAT('[', nama_alternatif, ']'), '$[0]')) as nama,
    NULL,
    'aktif'
FROM prediksi
WHERE nama_alternatif IS NOT NULL AND nama_alternatif != ''
ON DUPLICATE KEY UPDATE status='aktif';

-- STEP 3: Migrasi Analisis (dari analysis_history)
INSERT INTO analisis (created_at, jumlah_kriteria, jumlah_alternatif, consistency_ratio, total_score, status)
SELECT 
    STR_TO_DATE(created_at, '%Y-%m-%d %H:%i:%s') as created_at,
    k as jumlah_kriteria,
    a as jumlah_alternatif,
    CR as consistency_ratio,
    total_score,
    'final' as status
FROM analysis_history
ORDER BY id;

-- STEP 4: Migrasi Kriteria Weight (dari analysis_history)
-- Perhatian: Ini memerlukan JSON parsing
INSERT INTO kriteria_weight (analisis_id, kriteria_id, weight, ranking)
SELECT 
    ah.id as analisis_id,
    k.id as kriteria_id,
    CAST(JSON_EXTRACT(ah.weights, CONCAT('$[', idx, ']')) AS DECIMAL(10,10)) as weight,
    NULL
FROM analysis_history ah
CROSS JOIN (
    SELECT 0 as idx UNION SELECT 1 UNION SELECT 2 UNION SELECT 3
) indices
JOIN kriteria k ON k.nama IN (
    SELECT JSON_UNQUOTE(JSON_EXTRACT(ah.nama_kriteria, CONCAT('$[', indices.idx, ']')))
)
WHERE JSON_EXTRACT(ah.nama_kriteria, CONCAT('$[', indices.idx, ']')) IS NOT NULL
GROUP BY ah.id, k.id, ah.weights, indices.idx
HAVING COUNT(*) > 0
ON DUPLICATE KEY UPDATE weight=VALUES(weight);

-- STEP 5: Migrasi Alternatif Ranking (dari prediksi)
INSERT INTO alternatif_ranking (analisis_id, alternatif_id, ranking_posisi, total_skor)
SELECT 
    p.id as analisis_id,
    a.id as alternatif_id,
    ROW_NUMBER() OVER (PARTITION BY p.id ORDER BY idx) as ranking_posisi,
    CAST(JSON_EXTRACT(CONCAT('[', p.hasil_keputusan, ']'), CONCAT('$[', idx, '][1]')) AS DECIMAL(10,6)) as total_skor
FROM prediksi p
CROSS JOIN (
    SELECT 0 as idx UNION SELECT 1 UNION SELECT 2 UNION SELECT 3
) indices
JOIN alternatif a ON a.nama = JSON_UNQUOTE(
    JSON_EXTRACT(CONCAT('[', p.hasil_keputusan, ']'), CONCAT('$[', indices.idx, '][0]'))
)
WHERE JSON_EXTRACT(CONCAT('[', p.hasil_keputusan, ']'), CONCAT('$[', indices.idx, '][0]')) IS NOT NULL
ON DUPLICATE KEY UPDATE ranking_posisi=VALUES(ranking_posisi), total_skor=VALUES(total_skor);

-- STEP 6: Log Audit
INSERT INTO audit_log (action, deskripsi)
VALUES ('MIGRATION_COMPLETED', 'Data migration dari struktur lama ke BCNF telah selesai');

-- ========================================
-- VERIFIKASI DATA SETELAH MIGRATION
-- ========================================
SELECT 'Jumlah Kriteria' as verifikasi, COUNT(*) as jumlah FROM kriteria
UNION ALL
SELECT 'Jumlah Alternatif', COUNT(*) FROM alternatif
UNION ALL
SELECT 'Jumlah Analisis', COUNT(*) FROM analisis
UNION ALL
SELECT 'Jumlah Weight Kriteria', COUNT(*) FROM kriteria_weight
UNION ALL
SELECT 'Jumlah Ranking Alternatif', COUNT(*) FROM alternatif_ranking
UNION ALL
SELECT 'Jumlah Log Audit', COUNT(*) FROM audit_log;

-- ========================================
-- CATATAN PENTING:
-- ========================================
-- 1. Script ini menggunakan JSON parsing untuk ekstrak data dari struktur lama
-- 2. Pastikan data lama (analysis_history dan prediksi) sudah ada sebelum migrasi
-- 3. Setelah verifikasi berhasil, tabel lama bisa di-backup dan dihapus
-- 4. Backup tabel lama terlebih dahulu sebelum migrasi!
-- ========================================
