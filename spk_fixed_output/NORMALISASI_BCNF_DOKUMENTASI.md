# Dokumentasi: Normalisasi Database ke BCNF

## 1. ANALISIS MASALAH NORMALISASI (SEBELUM)

### Struktur Lama yang Memiliki Masalah:

#### Tabel `analysis_history`:
```sql
- id (PK)
- created_at (TEXT)
- k, a (Redundant - bisa dihitung)
- nama_kriteria (JSON/TEXT) ❌
- weights (JSON/TEXT) ❌
- ranking (JSON/TEXT) ❌
- CR, total_score
```

**Masalah:**
- ❌ **Non-Atomic**: Menyimpan multiple values dalam satu cell (JSON)
- ❌ **Update Anomaly**: Mengubah satu kriteria harus parsing & update JSON
- ❌ **Insertion Anomaly**: Sulit menambah alternatif baru tanpa full JSON reparse
- ❌ **Deletion Anomaly**: Hapus alternatif = update kompleks di JSON
- ❌ **Redundansi**: `k` dan `a` redundan

---

#### Tabel `prediksi`:
```sql
- id (PK)
- banyak_alternatif (Redundant)
- nama_alternatif (JSON/TEXT) ❌
- bobot_alternatif (JSON/TEXT) ❌
- hasil_keputusan (JSON/TEXT) ❌
```

**Masalah:**
- ❌ Sama seperti analysis_history
- ❌ Tidak ada relasi dengan analysis_history

---

## 2. NORMALISASI KE BCNF (SESUDAH)

### Prinsip BCNF:
1. **Semua atribut non-key hanya bergantung pada PRIMARY KEY**
2. **Setiap determinant adalah candidate key**
3. **Tidak ada partial dependencies**
4. **Tidak ada transitive dependencies**

### Struktur Baru (BCNF-Compliant):

#### 1️⃣ Tabel `kriteria`
```sql
id (PK) | nama | deskripsi | created_at
- Atomic: Setiap kriteria adalah satu row
- Fungsi: Master data kriteria
- Benefit: Reusable, mudah query
```

#### 2️⃣ Tabel `alternatif`
```sql
id (PK) | nama | deskripsi | status | created_at
- Atomic: Setiap alternatif adalah satu row
- Fungsi: Master data alternatif/kandidat
- Benefit: Dapat di-update tanpa JSON parsing
```

#### 3️⃣ Tabel `analisis` (Header Analisis)
```sql
id (PK) | created_at | jumlah_kriteria | jumlah_alternatif | consistency_ratio | total_score | status
- Single record per analisis AHP
- Menyimpan hasil CR (Consistency Ratio)
- Fungsi: Kontainer analisis
```

#### 4️⃣ Tabel `kriteria_weight`
```sql
id (PK) | analisis_id (FK) | kriteria_id (FK) | weight | ranking
- UNIQUE(analisis_id, kriteria_id)
- Atomic: Setiap weight adalah satu row
- Fungsi: Bobot kriteria per analisis
- BCNF: Keduanya foreign key
```

#### 5️⃣ Tabel `alternatif_score`
```sql
id (PK) | analisis_id (FK) | alternatif_id (FK) | kriteria_id (FK) | skor
- UNIQUE(analisis_id, alternatif_id, kriteria_id)
- Atomic: Setiap skor adalah satu row
- Fungsi: Skor alternatif per kriteria
- BCNF: Semua ForeignKey, fully dependent
```

#### 6️⃣ Tabel `alternatif_ranking`
```sql
id (PK) | analisis_id (FK) | alternatif_id (FK) | ranking_posisi | total_skor
- UNIQUE(analisis_id, alternatif_id)
- UNIQUE(analisis_id, ranking_posisi)
- Fungsi: Hasil ranking akhir
```

#### 7️⃣ Tabel `prediksi` (Revised)
```sql
id (PK) | analisis_id (FK) | alternatif_id_terpilih (FK) | alasan_pemilihan | created_at | status
- BCNF: Relasi jelas dengan analisis dan alternatif
- Fungsi: Track keputusan yang diambil
- Benefit: Auditable dan traceable
```

#### 8️⃣ Tabel `pairwise_comparison`
```sql
id (PK) | analisis_id (FK) | kriteria1_id (FK) | kriteria2_id (FK) | nilai_perbandingan
- Fungsi: Matrik perbandingan berpasangan kriteria
- BCNF: Fully dependent pada composite key
```

#### 9️⃣ Tabel `pairwise_alternatif`
```sql
id (PK) | analisis_id (FK) | kriteria_id (FK) | alternatif1_id (FK) | alternatif2_id (FK) | nilai_perbandingan
- Fungsi: Matrik perbandingan alternatif per kriteria
- BCNF: Fully dependent
```

#### 🔟 Tabel `audit_log`
```sql
id (PK) | analisis_id (FK) | action | deskripsi | created_at
- Fungsi: Tracking semua perubahan
- BCNF: Single responsibility
```

---

## 3. BENEFITS NORMALISASI BCNF

### ✅ Eliminasi Anomali Data:

| Anomali | Sebelum | Sesudah |
|---------|---------|---------|
| **Insert Anomaly** | Harus buat JSON kompleks | Insert satu row ke tabel atomic |
| **Update Anomaly** | Harus parse & update JSON | Update satu cell di tabel atomic |
| **Delete Anomaly** | Harus rebuild JSON | Delete satu row |
| **Redundansi** | k, a redundan | Semua computed on-demand |

### ✅ Integritas Data:
- **Referential Integrity** via Foreign Keys
- **Atomic Values** - tidak ada TEXT/JSON mixing
- **Consistency** - automatic via constraints

### ✅ Query Performance:
- **Joins** lebih efisien daripada JSON parsing
- **Indexes** pada FK untuk fast lookup
- **Views** untuk complex reports

### ✅ Maintainability:
- **Schema clarity** - mudah dipahami struktur
- **Data validation** - constraint levels
- **Audit trail** - auto logging via triggers

---

## 4. HUBUNGAN TABEL (ER Diagram)

```
┌─────────────────────────────────────────────────────┐
│                    ANALISIS (Header)               │
│  id (PK) | created_at | jumlah_* | consistency_ratio│
└────────┬────────────────────────────────────────────┘
         │
    ┌────┴────┐
    │          │
    ▼          ▼
┌─────────┐  ┌──────────────────┐
│KRITERIA │  │ALTERNATIF        │
│  (M)    │  │  (M)             │
└────┬────┘  └────┬─────────────┘
     │            │
     │      ┌─────┴────────┐
     │      │              │
     ▼      ▼              ▼
┌─────────────────┐  ┌──────────────────────┐
│KRITERIA_WEIGHT  │  │ALTERNATIF_SCORE      │
│  (per analisis) │  │ (per analisis/kriteria)
└─────────────────┘  └──────────────────────┘
          │                    │
          │                    │
          └────────┬───────────┘
                   │
                   ▼
         ┌──────────────────────┐
         │ALTERNATIF_RANKING    │
         │ (Final Result)       │
         └──────────────────────┘

Pairwise Tables (untuk storing AHP matrix):
┌──────────────────────────┐
│PAIRWISE_COMPARISON       │
│ (Kriteria vs Kriteria)   │
└──────────────────────────┘

┌──────────────────────────┐
│PAIRWISE_ALTERNATIF       │
│ (Alt vs Alt per Kriteria)│
└──────────────────────────┘
```

---

## 5. CONTOH QUERY SEBELUM vs SESUDAH

### ❌ SEBELUM (Kompleks - JSON Parsing):
```sql
-- Mencari kriteria dengan weight tertinggi
SELECT 
    created_at,
    JSON_EXTRACT(nama_kriteria, '$[0]') as kriteria_1,
    JSON_EXTRACT(weights, '$[0]') as weight_1
FROM analysis_history
WHERE id = 1;
-- ⚠️ Rumit, slow, error-prone
```

### ✅ SESUDAH (Sederhana - Atomic):
```sql
-- Mencari kriteria dengan weight tertinggi
SELECT 
    a.created_at,
    k.nama,
    kw.weight
FROM kriteria_weight kw
JOIN kriteria k ON kw.kriteria_id = k.id
JOIN analisis a ON kw.analisis_id = a.id
WHERE a.id = 1
ORDER BY kw.weight DESC;
-- ✅ Clear, fast, maintainable
```

---

## 6. MIGRASI DATA

### Script Migrasi:
Gunakan `migration_to_bcnf.sql` untuk:
1. Extract data dari JSON tabel lama
2. Insert ke tabel baru yang atomic
3. Verify hasil migrasi

### Langkah Migrasi:
```bash
# 1. Backup data lama
mysqldump -u root spk_ahp analysis_history prediksi > backup_lama.sql

# 2. Jalankan script BCNF
mysql -u root spk_ahp < spk_ahp_bcnf.sql

# 3. Jalankan migration
mysql -u root spk_ahp < migration_to_bcnf.sql

# 4. Verifikasi
# Lihat output dari verifikasi query di migration script

# 5. Test aplikasi dengan data baru
# Jika OK, drop tabel lama
# DROP TABLE analysis_history, prediksi;
```

---

## 7. UPDATE APLIKASI (Python/Flask)

### Perubahan pada App.py:

#### Dari (Lama - JSON):
```python
def save_analysis(k, a, nama_kriteria, weights, ranking, CR, total_score):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO analysis_history...''',
        (datetime.now(), k, a,
         json.dumps(nama_kriteria),  # ⚠️ JSON string
         json.dumps(weights),         # ⚠️ JSON string
         json.dumps(ranking),
         float(CR), float(total_score))
    )
```

#### Ke (Baru - Atomic):
```python
def save_analysis_bcnf(nama_kriteria_dict, weights_dict, ranking_list, CR, total_score):
    """
    nama_kriteria_dict: {1: 'Tingkat Kerusakan', 2: 'Dampak Akademik', ...}
    weights_dict: {1: 0.32, 2: 0.42, ...}
    ranking_list: [(2, 0.533), (3, 0.260), ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Insert analisis header
    cursor.execute(
        '''INSERT INTO analisis 
           (created_at, jumlah_kriteria, jumlah_alternatif, consistency_ratio, total_score)
           VALUES (%s, %s, %s, %s, %s)''',
        (datetime.now(), len(nama_kriteria_dict), len(ranking_list), CR, total_score)
    )
    analisis_id = cursor.lastrowid
    
    # Insert kriteria weights (atomic)
    for kriteria_id, weight in weights_dict.items():
        cursor.execute(
            '''INSERT INTO kriteria_weight 
               (analisis_id, kriteria_id, weight)
               VALUES (%s, %s, %s)''',
            (analisis_id, kriteria_id, weight)
        )
    
    # Insert ranking (atomic)
    for ranking_pos, (alt_id, score) in enumerate(ranking_list, 1):
        cursor.execute(
            '''INSERT INTO alternatif_ranking
               (analisis_id, alternatif_id, ranking_posisi, total_skor)
               VALUES (%s, %s, %s, %s)''',
            (analisis_id, alt_id, ranking_pos, score)
        )
    
    conn.commit()
    cursor.close()
    conn.close()
    return analisis_id
```

---

## 8. VIEWS UNTUK BACKWARD COMPATIBILITY

### View: `v_analisis_summary`
Untuk query yang perlu summary analisis:
```sql
SELECT * FROM v_analisis_summary 
WHERE status = 'final'
ORDER BY created_at DESC;
```

### View: `v_top_alternatif`
Untuk dashboard top 5 alternatif:
```sql
SELECT * FROM v_top_alternatif
WHERE ranking_posisi <= 5;
```

---

## 9. CHECKLIST IMPLEMENTASI

- [ ] Backup database lama
- [ ] Run `spk_ahp_bcnf.sql` untuk create tabel baru
- [ ] Run `migration_to_bcnf.sql` untuk migrate data
- [ ] Verify data integrity
- [ ] Update App.py dengan function BCNF
- [ ] Update query di App.py (gunakan join daripada JSON)
- [ ] Update template HTML jika perlu
- [ ] Test end-to-end
- [ ] Drop tabel lama (hanya setelah verified)
- [ ] Deploy ke production

---

## 10. KESIMPULAN

Struktur database BCNF ini menyediakan:
- ✅ **Integritas Data** yang lebih baik
- ✅ **Performance** yang lebih optimal
- ✅ **Maintainability** yang lebih mudah
- ✅ **Scalability** untuk fitur di masa depan
- ✅ **Audit Trail** built-in

Database yang ternormalisasi dengan baik adalah fondasi aplikasi yang robust dan scalable.
