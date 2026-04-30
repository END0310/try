"""
Database Helper Functions untuk Normalisasi BCNF
File: db_helper_bcnf.py
Deskripsi: Helper functions untuk operasi database dengan struktur BCNF
"""

import json
import mysql.connector
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Konfigurasi Database (sesuaikan dengan environment)
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',
    'database': 'spk_ahp',
    'charset': 'utf8mb4',
    'autocommit': True,
}


def get_db_connection():
    """Get database connection"""
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


# ========================================
# FUNGSI INSERT/CREATE
# ========================================

def insert_kriteria(nama: str, deskripsi: str = None) -> int:
    """
    Insert kriteria baru
    Return: kriteria_id
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO kriteria (nama, deskripsi) VALUES (%s, %s)',
            (nama, deskripsi)
        )
        kriteria_id = cursor.lastrowid
        conn.commit()
        return kriteria_id
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error inserting kriteria: {e}")
    finally:
        cursor.close()
        conn.close()


def insert_alternatif(nama: str, deskripsi: str = None, status: str = 'aktif') -> int:
    """
    Insert alternatif baru
    Return: alternatif_id
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO alternatif (nama, deskripsi, status) VALUES (%s, %s, %s)',
            (nama, deskripsi, status)
        )
        alternatif_id = cursor.lastrowid
        conn.commit()
        return alternatif_id
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error inserting alternatif: {e}")
    finally:
        cursor.close()
        conn.close()


def create_analisis(
    nama_alternatif_list: List[str],
    consistency_ratio: float,
    total_score: float,
    status: str = 'draft'
) -> int:
    """
    Create analisis baru
    
    Args:
        nama_alternatif_list: List nama alternatif yang dievaluasi
        consistency_ratio: CR dari AHP
        total_score: Total score
        status: 'draft' atau 'final'
    
    Return: analisis_id
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Get atau create alternatif
        alternatif_ids = []
        for nama in nama_alternatif_list:
            cursor.execute('SELECT id FROM alternatif WHERE nama = %s', (nama,))
            result = cursor.fetchone()
            if result:
                alternatif_ids.append(result[0])
            else:
                # Auto-create jika tidak ada
                alt_id = insert_alternatif(nama)
                alternatif_ids.append(alt_id)
        
        # Insert analisis
        cursor.execute(
            '''INSERT INTO analisis 
               (created_at, jumlah_kriteria, jumlah_alternatif, consistency_ratio, total_score, status)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 
             4,  # Fixed 4 kriteria
             len(nama_alternatif_list),
             float(consistency_ratio),
             float(total_score),
             status)
        )
        analisis_id = cursor.lastrowid
        conn.commit()
        return analisis_id
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error creating analisis: {e}")
    finally:
        cursor.close()
        conn.close()


def insert_kriteria_weights(
    analisis_id: int,
    weights_dict: Dict[int, float]
) -> bool:
    """
    Insert bobot kriteria untuk analisis
    
    Args:
        analisis_id: ID analisis
        weights_dict: {kriteria_id: weight, ...}
    
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for kriteria_id, weight in weights_dict.items():
            cursor.execute(
                '''INSERT INTO kriteria_weight 
                   (analisis_id, kriteria_id, weight)
                   VALUES (%s, %s, %s)''',
                (analisis_id, kriteria_id, float(weight))
            )
        conn.commit()
        return True
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error inserting weights: {e}")
    finally:
        cursor.close()
        conn.close()


def insert_alternatif_ranking(
    analisis_id: int,
    ranking_data: List[Tuple[str, float]]
) -> bool:
    """
    Insert ranking alternatif
    
    Args:
        analisis_id: ID analisis
        ranking_data: [(nama_alternatif, total_skor), ...]
    
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for ranking_posisi, (nama_alternatif, total_skor) in enumerate(ranking_data, 1):
            # Get alternatif_id
            cursor.execute('SELECT id FROM alternatif WHERE nama = %s', (nama_alternatif,))
            result = cursor.fetchone()
            if not result:
                raise Exception(f"Alternatif '{nama_alternatif}' tidak ditemukan")
            
            alternatif_id = result[0]
            
            cursor.execute(
                '''INSERT INTO alternatif_ranking 
                   (analisis_id, alternatif_id, ranking_posisi, total_skor)
                   VALUES (%s, %s, %s, %s)''',
                (analisis_id, alternatif_id, ranking_posisi, float(total_skor))
            )
        
        conn.commit()
        return True
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error inserting ranking: {e}")
    finally:
        cursor.close()
        conn.close()


def insert_prediksi(
    analisis_id: int,
    nama_alternatif_terpilih: str,
    alasan: str = None
) -> int:
    """
    Insert prediksi/rekomendasi
    
    Return: prediksi_id
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Get alternatif_id
        cursor.execute('SELECT id FROM alternatif WHERE nama = %s', (nama_alternatif_terpilih,))
        result = cursor.fetchone()
        if not result:
            raise Exception(f"Alternatif '{nama_alternatif_terpilih}' tidak ditemukan")
        
        alternatif_id = result[0]
        
        cursor.execute(
            '''INSERT INTO prediksi 
               (analisis_id, alternatif_id_terpilih, alasan_pemilihan, created_at, status)
               VALUES (%s, %s, %s, %s, %s)''',
            (analisis_id, alternatif_id, alasan, 
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'recommendation')
        )
        prediksi_id = cursor.lastrowid
        conn.commit()
        return prediksi_id
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error inserting prediksi: {e}")
    finally:
        cursor.close()
        conn.close()


# ========================================
# FUNGSI QUERY/READ
# ========================================

def get_all_kriteria() -> List[Dict]:
    """
    Get semua kriteria
    Return: [{id, nama, deskripsi, created_at}, ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT id, nama, deskripsi, created_at FROM kriteria ORDER BY id')
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_all_alternatif(status: str = 'aktif') -> List[Dict]:
    """
    Get semua alternatif
    Return: [{id, nama, deskripsi, status, created_at}, ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            'SELECT id, nama, deskripsi, status, created_at FROM alternatif WHERE status = %s ORDER BY nama',
            (status,)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_analisis_by_id(analisis_id: int) -> Dict:
    """
    Get detail analisis
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            'SELECT * FROM analisis WHERE id = %s',
            (analisis_id,)
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def get_kriteria_weights(analisis_id: int) -> Dict[int, float]:
    """
    Get bobot kriteria untuk analisis
    Return: {kriteria_id: weight, ...}
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT kriteria_id, weight FROM kriteria_weight WHERE analisis_id = %s',
            (analisis_id,)
        )
        return {row[0]: row[1] for row in cursor.fetchall()}
    finally:
        cursor.close()
        conn.close()


def get_alternatif_ranking(analisis_id: int) -> List[Dict]:
    """
    Get ranking alternatif untuk analisis
    Return: [{alternatif_id, nama_alternatif, ranking_posisi, total_skor}, ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            '''SELECT 
                ar.alternatif_id,
                a.nama as nama_alternatif,
                ar.ranking_posisi,
                ar.total_skor
            FROM alternatif_ranking ar
            JOIN alternatif a ON ar.alternatif_id = a.id
            WHERE ar.analisis_id = %s
            ORDER BY ar.ranking_posisi ASC''',
            (analisis_id,)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_analysis_history(limit: int = 10) -> List[Dict]:
    """
    Get history analisis terbaru
    Return: [{id, created_at, jumlah_kriteria, jumlah_alternatif, CR, total_score, status}, ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            '''SELECT id, created_at, jumlah_kriteria, jumlah_alternatif, 
                      consistency_ratio, total_score, status
               FROM analisis
               ORDER BY created_at DESC
               LIMIT %s''',
            (limit,)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_top_alternatif(limit: int = 5) -> List[Dict]:
    """
    Get top alternatif dari analisis terbaru
    Menggunakan view v_top_alternatif
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            '''SELECT * FROM v_top_alternatif
               WHERE ranking_posisi <= %s
               LIMIT %s''',
            (limit, limit)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


# ========================================
# FUNGSI UPDATE
# ========================================

def update_analisis_status(analisis_id: int, status: str) -> bool:
    """
    Update status analisis
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'UPDATE analisis SET status = %s WHERE id = %s',
            (status, analisis_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def update_prediksi_status(prediksi_id: int, status: str) -> bool:
    """
    Update status prediksi
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'UPDATE prediksi SET status = %s WHERE id = %s',
            (status, prediksi_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


# ========================================
# FUNGSI DELETE
# ========================================

def delete_analisis(analisis_id: int) -> bool:
    """
    Delete analisis dan semua relasinya (cascade)
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM analisis WHERE id = %s', (analisis_id,))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as e:
        conn.rollback()
        raise Exception(f"Error deleting analisis: {e}")
    finally:
        cursor.close()
        conn.close()


# ========================================
# FUNGSI AUDIT & LOGGING
# ========================================

def log_audit(analisis_id: Optional[int], action: str, deskripsi: str) -> bool:
    """
    Log action ke audit_log
    Return: True if success
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            '''INSERT INTO audit_log (analisis_id, action, deskripsi)
               VALUES (%s, %s, %s)''',
            (analisis_id, action, deskripsi)
        )
        conn.commit()
        return True
    finally:
        cursor.close()
        conn.close()


# ========================================
# FUNGSI REPORT/ANALYTICS
# ========================================

def get_analisis_summary() -> Dict:
    """
    Get ringkasan statistik analisis
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            '''SELECT 
                COUNT(*) as total_analisis,
                COUNT(DISTINCT jumlah_alternatif) as variasi_alternatif,
                AVG(consistency_ratio) as avg_cr,
                MAX(consistency_ratio) as max_cr,
                MIN(consistency_ratio) as min_cr,
                AVG(total_score) as avg_score
            FROM analisis'''
        )
        result = cursor.fetchone()
        return result if result else {}
    finally:
        cursor.close()
        conn.close()


def get_top_n_alternatif_by_frequency(n: int = 5) -> List[Dict]:
    """
    Get top N alternatif berdasarkan frekuensi muncul di ranking
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            '''SELECT 
                a.id,
                a.nama,
                COUNT(*) as frekuensi_ranking,
                AVG(ar.ranking_posisi) as avg_ranking,
                AVG(ar.total_skor) as avg_score
            FROM alternatif a
            LEFT JOIN alternatif_ranking ar ON a.id = ar.alternatif_id
            GROUP BY a.id, a.nama
            ORDER BY frekuensi_ranking DESC, avg_score DESC
            LIMIT %s''',
            (n,)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


if __name__ == '__main__':
    # Test functions
    print("Database helper functions untuk BCNF loaded successfully")
