-- phpMyAdmin SQL Dump
-- version 5.2.2
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Apr 30, 2026 at 03:01 AM
-- Server version: 8.0.30
-- PHP Version: 8.1.10

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `spk_ahp`
--

-- --------------------------------------------------------

--
-- Table structure for table `alternatif`
--

CREATE TABLE `alternatif` (
  `id` int NOT NULL,
  `nama` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `deskripsi` text COLLATE utf8mb4_unicode_ci,
  `status` enum('aktif','nonaktif','archived') COLLATE utf8mb4_unicode_ci DEFAULT 'aktif',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `alternatif_ranking`
--

CREATE TABLE `alternatif_ranking` (
  `id` int NOT NULL,
  `analisis_id` int NOT NULL,
  `alternatif_id` int NOT NULL,
  `ranking_posisi` int NOT NULL,
  `total_skor` double NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `alternatif_score`
--

CREATE TABLE `alternatif_score` (
  `id` int NOT NULL,
  `analisis_id` int NOT NULL,
  `alternatif_id` int NOT NULL,
  `kriteria_id` int NOT NULL,
  `skor` double NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `analisis`
--

CREATE TABLE `analisis` (
  `id` int NOT NULL,
  `created_at` datetime NOT NULL,
  `jumlah_kriteria` int NOT NULL,
  `jumlah_alternatif` int NOT NULL,
  `consistency_ratio` double NOT NULL,
  `total_score` double NOT NULL,
  `status` enum('draft','final','archived') COLLATE utf8mb4_unicode_ci DEFAULT 'draft'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `analysis_history`
--

CREATE TABLE `analysis_history` (
  `id` int NOT NULL,
  `created_at` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `k` int NOT NULL,
  `a` int NOT NULL,
  `nama_kriteria` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `weights` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ranking` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `CR` double NOT NULL,
  `total_score` double NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `analysis_history`
--

INSERT INTO `analysis_history` (`id`, `created_at`, `k`, `a`, `nama_kriteria`, `weights`, `ranking`, `CR`, `total_score`) VALUES
(5, '2026-04-27 16:22:24', 4, 3, '[\"Tingkat Kerusakan\", \"Dampak terhadap Akademik\", \"Frekuensi Penggunaan\", \"Biaya Perbaikan\"]', '[0.32064156773459096, 0.4253740445600911, 0.16399007968775411, 0.08999430801756383]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]', 0.07921954431985512, 1),
(7, '2026-04-28 08:37:55', 4, 3, '[\"Tingkat Kerusakan\", \"Dampak terhadap Akademik\", \"Frekuensi Penggunaan\", \"Biaya Perbaikan\"]', '[0.32064156773459096, 0.4253740445600911, 0.16399007968775411, 0.08999430801756383]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]', 0.07921954431985512, 1),
(8, '2026-04-30 10:00:56', 4, 3, '[\"Tingkat Kerusakan\", \"Dampak terhadap Akademik\", \"Frekuensi Penggunaan\", \"Biaya Perbaikan\"]', '[0.32064156773459096, 0.4253740445600911, 0.16399007968775411, 0.08999430801756383]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]', 0.07921954431985512, 1);

-- --------------------------------------------------------

--
-- Table structure for table `audit_log`
--

CREATE TABLE `audit_log` (
  `id` int NOT NULL,
  `analisis_id` int DEFAULT NULL,
  `action` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `deskripsi` text COLLATE utf8mb4_unicode_ci,
  `user_agent` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `kriteria`
--

CREATE TABLE `kriteria` (
  `id` int NOT NULL,
  `nama` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `deskripsi` text COLLATE utf8mb4_unicode_ci,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `kriteria`
--

INSERT INTO `kriteria` (`id`, `nama`, `deskripsi`, `created_at`) VALUES
(1, 'Tingkat Kerusakan', 'Evaluasi tingkat kerusakan perangkat/fasilitas', '2026-04-30 02:58:28'),
(2, 'Dampak terhadap Akademik', 'Evaluasi dampak terhadap proses akademik', '2026-04-30 02:58:28'),
(3, 'Frekuensi Penggunaan', 'Evaluasi frekuensi penggunaan fasilitas', '2026-04-30 02:58:28'),
(4, 'Biaya Perbaikan', 'Evaluasi estimasi biaya perbaikan', '2026-04-30 02:58:28');

-- --------------------------------------------------------

--
-- Table structure for table `kriteria_weight`
--

CREATE TABLE `kriteria_weight` (
  `id` int NOT NULL,
  `analisis_id` int NOT NULL,
  `kriteria_id` int NOT NULL,
  `weight` double NOT NULL,
  `ranking` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `pairwise_alternatif`
--

CREATE TABLE `pairwise_alternatif` (
  `id` int NOT NULL,
  `analisis_id` int NOT NULL,
  `kriteria_id` int NOT NULL,
  `alternatif1_id` int NOT NULL,
  `alternatif2_id` int NOT NULL,
  `nilai_perbandingan` double NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `pairwise_comparison`
--

CREATE TABLE `pairwise_comparison` (
  `id` int NOT NULL,
  `analisis_id` int NOT NULL,
  `kriteria1_id` int NOT NULL,
  `kriteria2_id` int NOT NULL,
  `nilai_perbandingan` double NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `prediksi`
--

CREATE TABLE `prediksi` (
  `id` int NOT NULL,
  `banyak_alternatif` int NOT NULL,
  `nama_alternatif` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `bobot_alternatif` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `hasil_keputusan` text COLLATE utf8mb4_unicode_ci NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `prediksi`
--

INSERT INTO `prediksi` (`id`, `banyak_alternatif`, `nama_alternatif`, `bobot_alternatif`, `hasil_keputusan`) VALUES
(1, 3, '[\"Gedung Belajar Bersama H\", \"Gedung Convention Hall\", \"Gedung Auditorium\"]', '[0.5339917266982452, 0.2052696522029844, 0.26073862109877033]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]'),
(3, 3, '[\"Gedung Belajar Bersama H\", \"Gedung Convention Hall\", \"Gedung Auditorium\"]', '[0.5339917266982452, 0.2052696522029844, 0.26073862109877033]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]'),
(4, 3, '[\"Gedung Belajar Bersama H\", \"Gedung Convention Hall\", \"Gedung Auditorium\"]', '[0.5339917266982452, 0.2052696522029844, 0.26073862109877033]', '[[\"Gedung Belajar Bersama H\", 0.533992], [\"Gedung Auditorium\", 0.260739], [\"Gedung Convention Hall\", 0.20527]]');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `alternatif`
--
ALTER TABLE `alternatif`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_nama` (`nama`),
  ADD KEY `idx_status` (`status`);

--
-- Indexes for table `alternatif_ranking`
--
ALTER TABLE `alternatif_ranking`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_analisis_alternatif` (`analisis_id`,`alternatif_id`),
  ADD UNIQUE KEY `uk_analisis_posisi` (`analisis_id`,`ranking_posisi`),
  ADD KEY `alternatif_id` (`alternatif_id`),
  ADD KEY `idx_ranking_posisi` (`ranking_posisi`);

--
-- Indexes for table `alternatif_score`
--
ALTER TABLE `alternatif_score`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_analisis_alternatif_kriteria` (`analisis_id`,`alternatif_id`,`kriteria_id`),
  ADD KEY `idx_alternatif` (`alternatif_id`),
  ADD KEY `idx_kriteria` (`kriteria_id`);

--
-- Indexes for table `analisis`
--
ALTER TABLE `analisis`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_created_at` (`created_at`),
  ADD KEY `idx_status` (`status`);

--
-- Indexes for table `analysis_history`
--
ALTER TABLE `analysis_history`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `audit_log`
--
ALTER TABLE `audit_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `analisis_id` (`analisis_id`),
  ADD KEY `idx_created_at` (`created_at`),
  ADD KEY `idx_action` (`action`);

--
-- Indexes for table `kriteria`
--
ALTER TABLE `kriteria`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nama` (`nama`),
  ADD KEY `idx_nama` (`nama`);

--
-- Indexes for table `kriteria_weight`
--
ALTER TABLE `kriteria_weight`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_analisis_kriteria` (`analisis_id`,`kriteria_id`),
  ADD KEY `kriteria_id` (`kriteria_id`),
  ADD KEY `idx_weight` (`weight`);

--
-- Indexes for table `pairwise_alternatif`
--
ALTER TABLE `pairwise_alternatif`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_analisis_kriteria_alt_pair` (`analisis_id`,`kriteria_id`,`alternatif1_id`,`alternatif2_id`),
  ADD KEY `alternatif1_id` (`alternatif1_id`),
  ADD KEY `alternatif2_id` (`alternatif2_id`),
  ADD KEY `idx_kriteria` (`kriteria_id`);

--
-- Indexes for table `pairwise_comparison`
--
ALTER TABLE `pairwise_comparison`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_analisis_kriteria_pair` (`analisis_id`,`kriteria1_id`,`kriteria2_id`),
  ADD KEY `idx_kriteria1` (`kriteria1_id`),
  ADD KEY `idx_kriteria2` (`kriteria2_id`);

--
-- Indexes for table `prediksi`
--
ALTER TABLE `prediksi`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `alternatif`
--
ALTER TABLE `alternatif`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `alternatif_ranking`
--
ALTER TABLE `alternatif_ranking`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `alternatif_score`
--
ALTER TABLE `alternatif_score`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `analisis`
--
ALTER TABLE `analisis`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `analysis_history`
--
ALTER TABLE `analysis_history`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `audit_log`
--
ALTER TABLE `audit_log`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `kriteria`
--
ALTER TABLE `kriteria`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT for table `kriteria_weight`
--
ALTER TABLE `kriteria_weight`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `pairwise_alternatif`
--
ALTER TABLE `pairwise_alternatif`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `pairwise_comparison`
--
ALTER TABLE `pairwise_comparison`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `prediksi`
--
ALTER TABLE `prediksi`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `alternatif_ranking`
--
ALTER TABLE `alternatif_ranking`
  ADD CONSTRAINT `alternatif_ranking_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `alternatif_ranking_ibfk_2` FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT;

--
-- Constraints for table `alternatif_score`
--
ALTER TABLE `alternatif_score`
  ADD CONSTRAINT `alternatif_score_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `alternatif_score_ibfk_2` FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  ADD CONSTRAINT `alternatif_score_ibfk_3` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT;

--
-- Constraints for table `audit_log`
--
ALTER TABLE `audit_log`
  ADD CONSTRAINT `audit_log_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE SET NULL;

--
-- Constraints for table `kriteria_weight`
--
ALTER TABLE `kriteria_weight`
  ADD CONSTRAINT `kriteria_weight_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `kriteria_weight_ibfk_2` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT;

--
-- Constraints for table `pairwise_alternatif`
--
ALTER TABLE `pairwise_alternatif`
  ADD CONSTRAINT `pairwise_alternatif_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `pairwise_alternatif_ibfk_2` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  ADD CONSTRAINT `pairwise_alternatif_ibfk_3` FOREIGN KEY (`alternatif1_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
  ADD CONSTRAINT `pairwise_alternatif_ibfk_4` FOREIGN KEY (`alternatif2_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT;

--
-- Constraints for table `pairwise_comparison`
--
ALTER TABLE `pairwise_comparison`
  ADD CONSTRAINT `pairwise_comparison_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `pairwise_comparison_ibfk_2` FOREIGN KEY (`kriteria1_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
  ADD CONSTRAINT `pairwise_comparison_ibfk_3` FOREIGN KEY (`kriteria2_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
