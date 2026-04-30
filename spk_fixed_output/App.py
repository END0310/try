from flask import Flask, render_template, request, redirect, url_for, session
import numpy as np
import mysql.connector
import os
import json
from datetime import datetime

app = Flask(__name__, template_folder='template')
app.secret_key = 'spk_ahp_secret_key_2026'

FIXED_KRITERIA = ['Tingkat Kerusakan', 'Dampak terhadap Akademik', 'Frekuensi Penggunaan', 'Biaya Perbaikan']

# ===== KONFIGURASI MySQL =====
DB_CONFIG = {
    'host':     'localhost',
    'port':     3306,
    'user':     'root',
    'password': '',          # ganti dengan password MySQL Anda
    'database': 'spk_ahp',
    'charset':  'utf8mb4',
    'autocommit': True,
}


# ===== DATABASE =====
def get_db_connection():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


def init_db():
    """
    Buat database dan SEMUA tabel sesuai skema spk_ahp.sql jika belum ada.
    Tabel: kriteria, alternatif, analisis, kriteria_weight,
           pairwise_comparison, pairwise_alternatif,
           alternatif_score, alternatif_ranking, audit_log,
           analysis_history, prediksi
    """
    cfg_no_db = {k: v for k, v in DB_CONFIG.items() if k != 'database'}
    conn = mysql.connector.connect(**cfg_no_db)
    cursor = conn.cursor()

    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
        f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cursor.execute(f"USE `{DB_CONFIG['database']}`")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `kriteria` (
            `id`         INT NOT NULL AUTO_INCREMENT,
            `nama`       VARCHAR(255) COLLATE utf8mb4_unicode_ci NOT NULL,
            `deskripsi`  TEXT COLLATE utf8mb4_unicode_ci,
            `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (`id`),
            UNIQUE KEY `nama` (`nama`),
            KEY `idx_nama` (`nama`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `alternatif` (
            `id`         INT NOT NULL AUTO_INCREMENT,
            `nama`       VARCHAR(255) COLLATE utf8mb4_unicode_ci NOT NULL,
            `deskripsi`  TEXT COLLATE utf8mb4_unicode_ci,
            `status`     ENUM('aktif','nonaktif','archived') COLLATE utf8mb4_unicode_ci DEFAULT 'aktif',
            `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_nama` (`nama`),
            KEY `idx_status` (`status`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `analisis` (
            `id`                INT NOT NULL AUTO_INCREMENT,
            `created_at`        DATETIME NOT NULL,
            `jumlah_kriteria`   INT NOT NULL,
            `jumlah_alternatif` INT NOT NULL,
            `consistency_ratio` DOUBLE NOT NULL,
            `total_score`       DOUBLE NOT NULL,
            `status`            ENUM('draft','final','archived') COLLATE utf8mb4_unicode_ci DEFAULT 'draft',
            PRIMARY KEY (`id`),
            KEY `idx_created_at` (`created_at`),
            KEY `idx_status` (`status`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `kriteria_weight` (
            `id`          INT NOT NULL AUTO_INCREMENT,
            `analisis_id` INT NOT NULL,
            `kriteria_id` INT NOT NULL,
            `weight`      DOUBLE NOT NULL,
            `ranking`     INT DEFAULT NULL,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_analisis_kriteria` (`analisis_id`,`kriteria_id`),
            KEY `kriteria_id` (`kriteria_id`),
            KEY `idx_weight` (`weight`),
            CONSTRAINT `kriteria_weight_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
            CONSTRAINT `kriteria_weight_ibfk_2` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `pairwise_comparison` (
            `id`                 INT NOT NULL AUTO_INCREMENT,
            `analisis_id`        INT NOT NULL,
            `kriteria1_id`       INT NOT NULL,
            `kriteria2_id`       INT NOT NULL,
            `nilai_perbandingan` DOUBLE NOT NULL,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_analisis_kriteria_pair` (`analisis_id`,`kriteria1_id`,`kriteria2_id`),
            KEY `idx_kriteria1` (`kriteria1_id`),
            KEY `idx_kriteria2` (`kriteria2_id`),
            CONSTRAINT `pairwise_comparison_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
            CONSTRAINT `pairwise_comparison_ibfk_2` FOREIGN KEY (`kriteria1_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
            CONSTRAINT `pairwise_comparison_ibfk_3` FOREIGN KEY (`kriteria2_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `pairwise_alternatif` (
            `id`                 INT NOT NULL AUTO_INCREMENT,
            `analisis_id`        INT NOT NULL,
            `kriteria_id`        INT NOT NULL,
            `alternatif1_id`     INT NOT NULL,
            `alternatif2_id`     INT NOT NULL,
            `nilai_perbandingan` DOUBLE NOT NULL,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_analisis_kriteria_alt_pair` (`analisis_id`,`kriteria_id`,`alternatif1_id`,`alternatif2_id`),
            KEY `alternatif1_id` (`alternatif1_id`),
            KEY `alternatif2_id` (`alternatif2_id`),
            KEY `idx_kriteria` (`kriteria_id`),
            CONSTRAINT `pairwise_alternatif_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
            CONSTRAINT `pairwise_alternatif_ibfk_2` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT,
            CONSTRAINT `pairwise_alternatif_ibfk_3` FOREIGN KEY (`alternatif1_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
            CONSTRAINT `pairwise_alternatif_ibfk_4` FOREIGN KEY (`alternatif2_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `alternatif_score` (
            `id`            INT NOT NULL AUTO_INCREMENT,
            `analisis_id`   INT NOT NULL,
            `alternatif_id` INT NOT NULL,
            `kriteria_id`   INT NOT NULL,
            `skor`          DOUBLE NOT NULL,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_analisis_alternatif_kriteria` (`analisis_id`,`alternatif_id`,`kriteria_id`),
            KEY `idx_alternatif` (`alternatif_id`),
            KEY `idx_kriteria` (`kriteria_id`),
            CONSTRAINT `alternatif_score_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
            CONSTRAINT `alternatif_score_ibfk_2` FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT,
            CONSTRAINT `alternatif_score_ibfk_3` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `alternatif_ranking` (
            `id`             INT NOT NULL AUTO_INCREMENT,
            `analisis_id`    INT NOT NULL,
            `alternatif_id`  INT NOT NULL,
            `ranking_posisi` INT NOT NULL,
            `total_skor`     DOUBLE NOT NULL,
            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_analisis_alternatif` (`analisis_id`,`alternatif_id`),
            UNIQUE KEY `uk_analisis_posisi` (`analisis_id`,`ranking_posisi`),
            KEY `alternatif_id` (`alternatif_id`),
            KEY `idx_ranking_posisi` (`ranking_posisi`),
            CONSTRAINT `alternatif_ranking_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE CASCADE,
            CONSTRAINT `alternatif_ranking_ibfk_2` FOREIGN KEY (`alternatif_id`) REFERENCES `alternatif` (`id`) ON DELETE RESTRICT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `audit_log` (
            `id`          INT NOT NULL AUTO_INCREMENT,
            `analisis_id` INT DEFAULT NULL,
            `action`      VARCHAR(100) COLLATE utf8mb4_unicode_ci NOT NULL,
            `deskripsi`   TEXT COLLATE utf8mb4_unicode_ci,
            `user_agent`  VARCHAR(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
            `created_at`  DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (`id`),
            KEY `analisis_id` (`analisis_id`),
            KEY `idx_created_at` (`created_at`),
            KEY `idx_action` (`action`),
            CONSTRAINT `audit_log_ibfk_1` FOREIGN KEY (`analisis_id`) REFERENCES `analisis` (`id`) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `analysis_history` (
            `id`            INT NOT NULL AUTO_INCREMENT,
            `created_at`    TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `k`             INT NOT NULL,
            `a`             INT NOT NULL,
            `nama_kriteria` TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `weights`       TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `ranking`       TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `CR`            DOUBLE NOT NULL,
            `total_score`   DOUBLE NOT NULL,
            PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS `prediksi` (
            `id`                INT NOT NULL AUTO_INCREMENT,
            `banyak_alternatif` INT NOT NULL,
            `nama_alternatif`   TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `bobot_alternatif`  TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            `hasil_keputusan`   TEXT COLLATE utf8mb4_unicode_ci NOT NULL,
            PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')

    # Seed data kriteria default
    default_kriteria = [
        ('Tingkat Kerusakan',       'Evaluasi tingkat kerusakan perangkat/fasilitas'),
        ('Dampak terhadap Akademik','Evaluasi dampak terhadap proses akademik'),
        ('Frekuensi Penggunaan',    'Evaluasi frekuensi penggunaan fasilitas'),
        ('Biaya Perbaikan',         'Evaluasi estimasi biaya perbaikan'),
    ]
    for nama, deskripsi in default_kriteria:
        cursor.execute(
            'INSERT IGNORE INTO `kriteria` (nama, deskripsi) VALUES (%s, %s)',
            (nama, deskripsi)
        )

    cursor.close()
    conn.close()


# ===== HELPER: get atau insert kriteria/alternatif =====

def get_or_create_kriteria_ids(cursor, nama_list):
    result = {}
    for nama in nama_list:
        cursor.execute('SELECT id FROM kriteria WHERE nama = %s', (nama,))
        row = cursor.fetchone()
        if row:
            result[nama] = row[0]
        else:
            cursor.execute('INSERT INTO kriteria (nama) VALUES (%s)', (nama,))
            result[nama] = cursor.lastrowid
    return result


def get_or_create_alternatif_ids(cursor, nama_list):
    result = {}
    for nama in nama_list:
        cursor.execute('SELECT id FROM alternatif WHERE nama = %s', (nama,))
        row = cursor.fetchone()
        if row:
            result[nama] = row[0]
        else:
            cursor.execute(
                'INSERT INTO alternatif (nama, status) VALUES (%s, %s)',
                (nama, 'aktif')
            )
            result[nama] = cursor.lastrowid
    return result


# ===== SIMPAN ANALISIS LENGKAP KE SEMUA TABEL =====

def save_full_analysis(k, a, nama_kriteria, weights, ranking,
                       CR, total_score,
                       mat_kriteria, alt_matrices, alt_scores_per_k,
                       nama_alt, user_agent=None):
    """
    Simpan satu sesi analisis penuh ke tabel:
    analisis, kriteria_weight, pairwise_comparison,
    pairwise_alternatif, alternatif_score, alternatif_ranking,
    audit_log, analysis_history, prediksi
    """
    conn = get_db_connection()
    conn.autocommit = False
    cursor = conn.cursor()

    try:
        k_ids = get_or_create_kriteria_ids(cursor, nama_kriteria)
        a_ids = get_or_create_alternatif_ids(cursor, nama_alt)

        # 1. analisis
        cursor.execute(
            '''INSERT INTO analisis
               (created_at, jumlah_kriteria, jumlah_alternatif, consistency_ratio, total_score, status)
               VALUES (%s,%s,%s,%s,%s,%s)''',
            (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             k, a, float(CR), float(total_score), 'final')
        )
        analisis_id = cursor.lastrowid

        # 2. kriteria_weight
        for idx, nama_k in enumerate(nama_kriteria):
            cursor.execute(
                '''INSERT INTO kriteria_weight
                   (analisis_id, kriteria_id, weight, ranking)
                   VALUES (%s,%s,%s,%s)''',
                (analisis_id, k_ids[nama_k], float(weights[idx]), idx + 1)
            )

        # 3. pairwise_comparison
        for i in range(k):
            for j in range(k):
                cursor.execute(
                    '''INSERT INTO pairwise_comparison
                       (analisis_id, kriteria1_id, kriteria2_id, nilai_perbandingan)
                       VALUES (%s,%s,%s,%s)''',
                    (analisis_id,
                     k_ids[nama_kriteria[i]],
                     k_ids[nama_kriteria[j]],
                     float(mat_kriteria[i][j]))
                )

        # 4. pairwise_alternatif & alternatif_score
        for c, nama_k in enumerate(nama_kriteria):
            mat_alt = alt_matrices[c]
            scores  = alt_scores_per_k[c]
            for i in range(a):
                for j in range(a):
                    cursor.execute(
                        '''INSERT INTO pairwise_alternatif
                           (analisis_id, kriteria_id, alternatif1_id, alternatif2_id, nilai_perbandingan)
                           VALUES (%s,%s,%s,%s,%s)''',
                        (analisis_id,
                         k_ids[nama_k],
                         a_ids[nama_alt[i]],
                         a_ids[nama_alt[j]],
                         float(mat_alt[i][j]))
                    )
            for i in range(a):
                cursor.execute(
                    '''INSERT INTO alternatif_score
                       (analisis_id, alternatif_id, kriteria_id, skor)
                       VALUES (%s,%s,%s,%s)''',
                    (analisis_id,
                     a_ids[nama_alt[i]],
                     k_ids[nama_k],
                     float(scores[i]))
                )

        # 5. alternatif_ranking
        for posisi, item in enumerate(ranking):
            nama_a, skor = item
            cursor.execute(
                '''INSERT INTO alternatif_ranking
                   (analisis_id, alternatif_id, ranking_posisi, total_skor)
                   VALUES (%s,%s,%s,%s)''',
                (analisis_id, a_ids[nama_a], posisi + 1, float(skor))
            )

        # 6. audit_log
        cursor.execute(
            '''INSERT INTO audit_log
               (analisis_id, action, deskripsi, user_agent, created_at)
               VALUES (%s,%s,%s,%s,%s)''',
            (analisis_id,
             'analisis_selesai',
             f'Analisis AHP: {a} alternatif, {k} kriteria, CR={CR:.6f}',
             user_agent,
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )

        # 7. analysis_history
        cursor.execute(
            '''INSERT INTO analysis_history
               (created_at, k, a, nama_kriteria, weights, ranking, CR, total_score)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s)''',
            (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), k, a,
             json.dumps(nama_kriteria, ensure_ascii=False),
             json.dumps(weights, ensure_ascii=False),
             json.dumps(ranking, ensure_ascii=False),
             float(CR), float(total_score))
        )

        # 8. prediksi (bobot dalam urutan nama_alt asli)
        bobot_ordered = []
        for nm in nama_alt:
            for r_nama, r_skor in ranking:
                if r_nama == nm:
                    bobot_ordered.append(r_skor)
                    break
        cursor.execute(
            '''INSERT INTO prediksi
               (banyak_alternatif, nama_alternatif, bobot_alternatif, hasil_keputusan)
               VALUES (%s,%s,%s,%s)''',
            (a,
             json.dumps(nama_alt, ensure_ascii=False),
             json.dumps(bobot_ordered, ensure_ascii=False),
             json.dumps(ranking, ensure_ascii=False))
        )

        conn.commit()
        return analisis_id

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


# ===== HELPER AHP =====

def parse_pairwise_value(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        if value == '':
            return None
        if '/' in value:
            parts = value.split('/')
            if len(parts) == 2:
                try:
                    num = float(parts[0].strip())
                    den = float(parts[1].strip())
                    if den == 0:
                        raise ValueError(f"Pembagian dengan nol: {value}")
                    return num / den
                except ValueError:
                    raise ValueError(f"Format pecahan tidak valid: '{value}'")
            raise ValueError(f"Format pecahan tidak valid: '{value}'")
        try:
            return float(value)
        except ValueError:
            raise ValueError(f"Nilai tidak valid: '{value}'")
    return float(value)


def ahp_weights(matrix):
    n = len(matrix)
    col_sums = matrix.sum(axis=0)
    norm_matrix = matrix / col_sums
    weights = norm_matrix.mean(axis=1)
    weighted_sum = matrix @ weights
    lambda_max = float(np.mean(weighted_sum / weights))
    CI = (lambda_max - n) / (n - 1)
    RI_dict = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12,
               6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}
    RI = RI_dict.get(n, 1.49)
    CR = CI / RI if RI != 0 else 0
    return weights, CR


def build_fixed_matrix():
    mat = np.zeros((4, 4))
    mat[0] = [1,    1/2,  3,    4  ]
    mat[1] = [2,    1,    3,    3  ]
    mat[2] = [1/3,  1/3,  1,    3  ]
    mat[3] = [1/4,  1/3,  1/3,  1  ]
    return mat


# ===== ROUTES =====

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/alternatif_input', methods=['GET', 'POST'])
def alternatif_input():
    if request.method == 'POST':
        try:
            a = int(request.form['alternatif'])
            if not (2 <= a <= 20):
                return render_template('alternatif_input.html',
                                       error="Alternatif harus antara 2-20!")
            nama_alt = [request.form.get(f'alt_{i}', '').strip() for i in range(a)]
            if any(not n for n in nama_alt):
                return render_template('alternatif_input.html', a=a,
                                       error="Semua alternatif harus diberi nama!")

            nama_alt_lower = [n.lower() for n in nama_alt]
            seen = set()
            duplicates = set()
            for i, name_lower in enumerate(nama_alt_lower):
                if name_lower in seen:
                    duplicates.add(nama_alt[i])
                seen.add(name_lower)

            if duplicates:
                dup_list = ', '.join(sorted(duplicates))
                return render_template('alternatif_input.html', a=a,
                                       error=f"Nama alternatif tidak boleh duplikat! Duplikat: {dup_list}",
                                       prefill_names=nama_alt)

            session['a'] = a
            session['nama_alt'] = nama_alt
            return redirect(url_for('alternatif_matrix'))
        except (ValueError, KeyError):
            return render_template('alternatif_input.html', error="Input tidak valid!")
    return render_template('alternatif_input.html')


@app.route('/alternatif_matrix', methods=['GET', 'POST'])
def alternatif_matrix():
    a = session.get('a')
    nama_alt = session.get('nama_alt')
    if not a or not nama_alt or len(nama_alt) != a:
        return redirect(url_for('alternatif_input'))

    mat_k = build_fixed_matrix()
    weights_k, CR_k = ahp_weights(mat_k)
    k = len(FIXED_KRITERIA)

    if request.method == 'POST':
        raw_inputs = {}
        for c in range(k):
            for i in range(a):
                for j in range(i + 1, a):
                    key = f'alt_m_{c}_{i}_{j}'
                    raw_inputs[key] = request.form.get(key, '').strip()

        try:
            alternative_priority = []
            alt_cr_list = []
            alt_matrices = []
            alt_scores_per_k = []

            for c in range(k):
                mat = np.zeros((a, a))
                for i in range(a):
                    mat[i][i] = 1.0
                for i in range(a):
                    for j in range(i + 1, a):
                        field_name = f'alt_m_{c}_{i}_{j}'
                        raw = raw_inputs.get(field_name, '')
                        if not raw:
                            raise ValueError(
                                f"Nilai perbandingan '{FIXED_KRITERIA[c]}' "
                                f"baris {i+1} vs {j+1} harus diisi!")
                        val = parse_pairwise_value(raw)
                        if val is None or val <= 0:
                            raise ValueError(
                                f"Nilai tidak valid pada '{FIXED_KRITERIA[c]}' "
                                f"({nama_alt[i]} vs {nama_alt[j]}): '{raw}'")
                        mat[i][j] = val
                        mat[j][i] = 1.0 / val

                alt_w, alt_cr = ahp_weights(mat)
                alternative_priority.append(alt_w)
                alt_cr_list.append(round(float(alt_cr), 6))
                alt_matrices.append(mat)          # kumpulkan untuk DB
                alt_scores_per_k.append(alt_w)    # kumpulkan untuk DB

            alternative_priority = np.vstack(alternative_priority)
            final_scores = np.dot(alternative_priority.T, weights_k)
            final_scores = np.clip(final_scores, 0.0, None)
            total = np.sum(final_scores)
            if total > 0:
                final_scores = final_scores / total

            ranking_index = np.argsort(-final_scores)
            ranking = [(nama_alt[i], round(float(final_scores[i]), 6))
                       for i in ranking_index]
            total_score = round(float(np.sum(final_scores)), 6)

            # ===== SIMPAN KE SEMUA TABEL DATABASE =====
            try:
                user_agent = request.headers.get('User-Agent', '')[:255]
                save_full_analysis(
                    k=k, a=a,
                    nama_kriteria=FIXED_KRITERIA,
                    weights=weights_k.tolist(),
                    ranking=ranking,
                    CR=float(CR_k),
                    total_score=total_score,
                    mat_kriteria=mat_k,
                    alt_matrices=alt_matrices,
                    alt_scores_per_k=alt_scores_per_k,
                    nama_alt=nama_alt,
                    user_agent=user_agent,
                )
            except Exception as db_err:
                print(f"[WARNING] DB error: {db_err}")

            session['hasil_ranking']       = ranking
            session['hasil_weights']       = [round(w, 6) for w in weights_k.tolist()]
            session['hasil_CR']            = round(float(CR_k), 6)
            session['hasil_nama_kriteria'] = FIXED_KRITERIA
            session['hasil_total_score']   = total_score
            session['alt_cr_list']         = alt_cr_list
            session['hasil_a']             = a
            session['hasil_k']             = k

            return redirect(url_for('hasil_view'))

        except ValueError as ve:
            return render_template('alternatif_matrix.html',
                                   a=a, nama_alt=nama_alt, k=k,
                                   nama_kriteria=FIXED_KRITERIA,
                                   weights=weights_k.tolist(), CR=CR_k,
                                   raw_inputs=raw_inputs,
                                   error=f"❌ {str(ve)}")
        except Exception as e:
            return render_template('alternatif_matrix.html',
                                   a=a, nama_alt=nama_alt, k=k,
                                   nama_kriteria=FIXED_KRITERIA,
                                   weights=weights_k.tolist(), CR=CR_k,
                                   raw_inputs={},
                                   error=f"❌ Terjadi kesalahan: {str(e)}")

    return render_template('alternatif_matrix.html',
                           a=a, nama_alt=nama_alt, k=k,
                           nama_kriteria=FIXED_KRITERIA,
                           weights=weights_k.tolist(), CR=CR_k,
                           raw_inputs={})


@app.route('/hasil')
def hasil_view():
    ranking = session.get('hasil_ranking', [])
    weights = session.get('hasil_weights', [])
    CR = session.get('hasil_CR', 0.0)
    nama_kriteria = session.get('hasil_nama_kriteria', [])
    total_score = session.get('hasil_total_score', 0.0)
    if not ranking:
        return redirect(url_for('alternatif_input'))
    return render_template('hasil.html',
                           ranking=ranking, weights=weights,
                           CR=CR, nama_kriteria=nama_kriteria,
                           total_score=total_score)


@app.route('/dashboard')
def dashboard_view():
    ranking = session.get('hasil_ranking', [])
    weights = session.get('hasil_weights', [])
    CR = session.get('hasil_CR', 0.0)
    nama_kriteria = session.get('hasil_nama_kriteria', [])
    total_score = session.get('hasil_total_score', 0.0)
    alt_cr_list = session.get('alt_cr_list', [])
    k = session.get('hasil_k', len(nama_kriteria))
    a = session.get('hasil_a', len(ranking))

    ranking_labels = [item[0] for item in ranking]
    ranking_scores = [item[1] for item in ranking]

    return render_template('dashboard.html',
                           k=k, a=a, CR=CR,
                           weights=weights,
                           ranking=ranking,
                           nama_kriteria=nama_kriteria,
                           total_score=total_score,
                           ranking_labels=ranking_labels,
                           ranking_scores=ranking_scores,
                           alt_cr_list=alt_cr_list)


@app.route('/history')
def history():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM analysis_history ORDER BY id DESC')
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        history_data = []
        for row in rows:
            try:
                history_data.append({
                    'id':            row['id'],
                    'created_at':    str(row['created_at']),
                    'k':             row['k'],
                    'a':             row['a'],
                    'nama_kriteria': json.loads(row['nama_kriteria']),
                    'weights':       json.loads(row['weights']),
                    'ranking':       json.loads(row['ranking']),
                    'CR':            row['CR'],
                    'total_score':   row['total_score'],
                })
            except Exception:
                continue
        return render_template('history.html', history=history_data)
    except Exception as db_err:
        return render_template('history.html', history=[],
                               error=f"❌ {str(db_err)}")


@app.route('/prediksi')
def prediksi():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM prediksi ORDER BY id DESC')
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        data = []
        for row in rows:
            try:
                data.append({
                    'id':               row['id'],
                    'banyak_alternatif': row['banyak_alternatif'],
                    'nama_alternatif':  json.loads(row['nama_alternatif']),
                    'bobot_alternatif': json.loads(row['bobot_alternatif']),
                    'hasil_keputusan':  json.loads(row['hasil_keputusan']),
                })
            except Exception:
                continue
        return render_template('prediksi.html', data=data)
    except Exception as e:
        return render_template('prediksi.html', data=[], error=f"❌ {str(e)}")


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
