# ER Diagram & Relationship Mapping - BCNF Database

## 📊 Entity Relationship Diagram (ERD)

```
┌─────────────────────────────────────────────────────────────────────┐
│                     BCNF DATABASE SCHEMA                            │
│                         spk_ahp (normalized)                        │
└─────────────────────────────────────────────────────────────────────┘

Master Data Layer:
┌──────────────────────┐
│     KRITERIA         │
├──────────────────────┤
│ PK: id               │
│ UK: nama             │
│ - deskripsi          │
│ - created_at         │
└──────────────────────┘
         ▲
         │ (FK)
         │
         ├─────────────────┬──────────────────┐
         │                 │                  │
    ┌────┴─────────────────┴──────┐    ┌──────┴────────────┐
    │                              │    │                   │
┌───┴──────────────────┐   ┌───────┴────────────┐   ┌──────┴──────────┐
│  KRITERIA_WEIGHT     │   │ PAIRWISE_COMPARISON│   │ALTERNATIF_SCORE │
├──────────────────────┤   ├────────────────────┤   ├─────────────────┤
│ PK: id               │   │ PK: id             │   │ PK: id          │
│ FK: analisis_id      │   │ FK: analisis_id    │   │ FK: analisis_id │
│ FK: kriteria_id      │   │ FK: kriteria1_id   │   │ FK: alternatif_id
│ - weight             │   │ FK: kriteria2_id   │   │ FK: kriteria_id │
│ - ranking            │   │ - nilai_perban...  │   │ - skor          │
│ UK(analisis, kriteria)   │ UK(analisis,      │   │ UK(analisis,    │
└───────────────────────   │    k1, k2)        │   │    alt, k)      │
                           └───────────────────┘   └─────────────────┘
                                    
Main Transaction Layer:
┌──────────────────────────┐
│       ANALISIS           │ ◄─────── Header untuk semua analisis
├──────────────────────────┤
│ PK: id                   │
│ - created_at             │
│ - jumlah_kriteria        │
│ - jumlah_alternatif      │
│ - consistency_ratio      │
│ - total_score            │
│ - status                 │
└──────────┬───────────────┘
           │ (FK)
           ├─────────────────────────┬────────────────────────┐
           │                         │                        │
      ┌────┴──────────────────┐  ┌───┴────────────────────┐  │
      │                       │  │                        │  │
      │  ┌────────────────────┴────────────────────────┐  │  │
      │  │                                             │  │  │
┌─────┴───┴──────────────┐ ┌────────┴─────────────┐  │  │  │
│  ALTERNATIF_RANKING    │ │      PREDIKSI        │  │  │  │
├────────────────────────┤ ├─────────────────────┤  │  │  │
│ PK: id                 │ │ PK: id              │  │  │  │
│ FK: analisis_id        │ │ FK: analisis_id     │  │  │  │
│ FK: alternatif_id      │ │ FK: alternatif_id   │  │  │  │
│ - ranking_posisi       │ │ - alasan_pemilihan  │  │  │  │
│ - total_skor           │ │ - created_at        │  │  │  │
│ UK(analisis, alternatif)  │ - status            │  │  │  │
│ UK(analisis, rank)     │ └─────────────────────┘  │  │  │
└────────────────────────┘                          │  │  │
                                                    │  │  │
                                                    ▼  ▼  ▼
                            ┌────────────────────────────────────┐
                            │       ALTERNATIF (Master)          │
                            ├────────────────────────────────────┤
                            │ PK: id                             │
                            │ UK: nama                           │
                            │ - deskripsi                        │
                            │ - status (aktif/nonaktif/archived) │
                            │ - created_at                       │
                            └────────────────────────────────────┘

Pairwise Comparison Layer:
┌────────────────────────────────┐
│  PAIRWISE_ALTERNATIF           │
├────────────────────────────────┤
│ PK: id                         │
│ FK: analisis_id                │
│ FK: kriteria_id ──────────────►│ KRITERIA
│ FK: alternatif1_id ───────────►│ ALTERNATIF
│ FK: alternatif2_id ───────────►│ ALTERNATIF
│ - nilai_perbandingan           │
│ UK(analisis, k, alt1, alt2)    │
└────────────────────────────────┘

Audit & Compliance Layer:
┌────────────────────────────────┐
│       AUDIT_LOG                │
├────────────────────────────────┤
│ PK: id                         │
│ FK: analisis_id (optional)     │
│ - action (string)              │
│ - deskripsi (text)             │
│ - created_at (datetime)        │
└────────────────────────────────┘
```

---

## 🔗 Relationship Definitions

### 1. ANALISIS ← → KRITERIA_WEIGHT ← → KRITERIA
**Type**: Many-to-Many (through KRITERIA_WEIGHT)
**Description**: Satu analisis memiliki banyak bobot kriteria
**Constraints**:
- UNIQUE(analisis_id, kriteria_id) → Setiap analisis punya weight unik untuk setiap kriteria
- FK: analisis_id REFERENCES analisis(id) ON DELETE CASCADE
- FK: kriteria_id REFERENCES kriteria(id) ON DELETE RESTRICT

```sql
-- Contoh: Analisis 1 punya weight untuk 4 kriteria
SELECT a.id, k.nama, kw.weight
FROM analisis a
JOIN kriteria_weight kw ON a.id = kw.analisis_id
JOIN kriteria k ON kw.kriteria_id = k.id
WHERE a.id = 1;
```

---

### 2. ANALISIS ← → ALTERNATIF_RANKING ← → ALTERNATIF
**Type**: Many-to-Many (through ALTERNATIF_RANKING)
**Description**: Satu analisis memiliki ranking untuk banyak alternatif
**Constraints**:
- UNIQUE(analisis_id, alternatif_id) → Setiap alternatif rank unique per analisis
- UNIQUE(analisis_id, ranking_posisi) → Setiap posisi unik per analisis
- FK: analisis_id REFERENCES analisis(id) ON DELETE CASCADE
- FK: alternatif_id REFERENCES alternatif(id) ON DELETE RESTRICT

```sql
-- Contoh: Dapatkan top ranking untuk analisis 1
SELECT a.nama, ar.ranking_posisi, ar.total_skor
FROM alternatif_ranking ar
JOIN alternatif a ON ar.alternatif_id = a.id
WHERE ar.analisis_id = 1
ORDER BY ar.ranking_posisi ASC;
```

---

### 3. ALTERNATIF_SCORE (Composite)
**Type**: One-to-One (per kombinasi)
**Description**: Skor alternatif untuk setiap kriteria dalam analisis
**Constraints**:
- UNIQUE(analisis_id, alternatif_id, kriteria_id)
- FK: analisis_id REFERENCES analisis(id)
- FK: alternatif_id REFERENCES alternatif(id)
- FK: kriteria_id REFERENCES kriteria(id)

```sql
-- Contoh: Skor alternatif untuk semua kriteria
SELECT 
    alt.nama as alternatif,
    k.nama as kriteria,
    s.skor
FROM alternatif_score s
JOIN alternatif alt ON s.alternatif_id = alt.id
JOIN kriteria k ON s.kriteria_id = k.id
WHERE s.analisis_id = 1;
```

---

### 4. ANALISIS ← → PREDIKSI ← → ALTERNATIF
**Type**: One-to-Many (Analisis → Prediksi), Many-to-One (Prediksi → Alternatif)
**Description**: Satu analisis dapat menghasilkan satu atau lebih prediksi
**Constraints**:
- FK: analisis_id REFERENCES analisis(id) ON DELETE RESTRICT
- FK: alternatif_id_terpilih REFERENCES alternatif(id) ON DELETE RESTRICT
- Status: recommendation, approved, rejected

```sql
-- Contoh: Dapatkan prediksi untuk analisis 1
SELECT 
    p.id,
    a.nama as alternatif_terpilih,
    p.alasan_pemilihan,
    p.status,
    p.created_at
FROM prediksi p
JOIN alternatif a ON p.alternatif_id_terpilih = a.id
WHERE p.analisis_id = 1;
```

---

### 5. PAIRWISE_COMPARISON (Kriteria Pair Comparison)
**Type**: Many-to-Many (Kriteria × Kriteria)
**Description**: Menyimpan perbandingan berpasangan antara kriteria
**Constraints**:
- UNIQUE(analisis_id, kriteria1_id, kriteria2_id)
- FK: kriteria1_id REFERENCES kriteria(id)
- FK: kriteria2_id REFERENCES kriteria(id)

```sql
-- Contoh: Dapatkan perbandingan kriteria untuk analisis 1
SELECT 
    k1.nama as kriteria_1,
    k2.nama as kriteria_2,
    pc.nilai_perbandingan
FROM pairwise_comparison pc
JOIN kriteria k1 ON pc.kriteria1_id = k1.id
JOIN kriteria k2 ON pc.kriteria2_id = k2.id
WHERE pc.analisis_id = 1;
```

---

### 6. PAIRWISE_ALTERNATIF (Alternatif Pair Comparison per Kriteria)
**Type**: Many-to-Many (Alternatif × Alternatif per Kriteria)
**Description**: Menyimpan perbandingan berpasangan alternatif untuk setiap kriteria
**Constraints**:
- UNIQUE(analisis_id, kriteria_id, alternatif1_id, alternatif2_id)
- FK: kriteria_id, alternatif1_id, alternatif2_id

```sql
-- Contoh: Dapatkan perbandingan alternatif untuk kriteria 1 dalam analisis 1
SELECT 
    a1.nama as alternatif_1,
    a2.nama as alternatif_2,
    pa.nilai_perbandingan
FROM pairwise_alternatif pa
JOIN alternatif a1 ON pa.alternatif1_id = a1.id
JOIN alternatif a2 ON pa.alternatif2_id = a2.id
WHERE pa.analisis_id = 1 AND pa.kriteria_id = 1;
```

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ User Input (aplikasi Flask)                                 │
│ - Jumlah alternatif: N                                       │
│ - Nama alternatif: [A1, A2, ..., AN]                        │
│ - Pairwise comparison kriteria: Matrix K×K                  │
│ - Pairwise comparison alternatif: N×N per kriteria          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────┐
        │ Process AHP Calculation      │
        │ - Calculate weights          │
        │ - Calculate consistency ratio│
        │ - Generate ranking           │
        └──────────┬───────────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
   ┌─────────────┐   ┌──────────────────┐
   │ INSERT INTO │   │ INSERT INTO      │
   │ - kriteria_ │   │ - pairwise_      │
   │   weight    │   │   comparison     │
   │ - alternatif│   │ - pairwise_      │
   │   _score    │   │   alternatif     │
   │ - alternatif│   └──────────────────┘
   │   _ranking  │
   └──────┬──────┘
          │
          ▼
   ┌──────────────────────────────────┐
   │ CREATE ANALISIS (Header)         │
   │ - Save analysis metadata         │
   │ - Save CR, total_score           │
   │ - Set status='final'             │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │ INSERT INTO PREDIKSI             │
   │ - Link to analisis               │
   │ - Save selected alternatif       │
   │ - Save alasan                    │
   │ - Set status='recommendation'    │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │ AUTO TRIGGER AUDIT_LOG           │
   │ - Log ANALISIS_CREATED           │
   │ - Log PREDIKSI_CREATED           │
   │ - Timestamp automatic            │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │ Database Transaction Complete    │
   │ All data BCNF-compliant          │
   │ Atomic, Consistent, Isolated     │
   └──────────────────────────────────┘
```

---

## 📊 Query Pattern Examples

### Pattern 1: Fetch Complete Analysis
```sql
-- Get semua data untuk analisis tertentu
SELECT 
    a.id as analisis_id,
    a.created_at,
    a.consistency_ratio,
    COUNT(DISTINCT kw.kriteria_id) as num_kriteria,
    COUNT(DISTINCT ar.alternatif_id) as num_alternatif
FROM analisis a
LEFT JOIN kriteria_weight kw ON a.id = kw.analisis_id
LEFT JOIN alternatif_ranking ar ON a.id = ar.analisis_id
WHERE a.id = 1
GROUP BY a.id, a.created_at, a.consistency_ratio;
```

### Pattern 2: Compare Two Analyses
```sql
-- Bandingkan hasil dua analisis
SELECT 
    a.nama,
    ar1.ranking_posisi as rank_analisis_1,
    ar1.total_skor as score_analisis_1,
    ar2.ranking_posisi as rank_analisis_2,
    ar2.total_skor as score_analisis_2
FROM alternatif a
LEFT JOIN alternatif_ranking ar1 ON a.id = ar1.alternatif_id AND ar1.analisis_id = 1
LEFT JOIN alternatif_ranking ar2 ON a.id = ar2.alternatif_id AND ar2.analisis_id = 2
ORDER BY a.nama;
```

### Pattern 3: Get Alternative Performance History
```sql
-- Track performance alternatif across analyses
SELECT 
    a.id as analisis_id,
    a.created_at,
    alt.nama as alternatif,
    ar.ranking_posisi,
    ar.total_skor,
    p.status as prediksi_status
FROM alternatif_ranking ar
JOIN analisis a ON ar.analisis_id = a.id
JOIN alternatif alt ON ar.alternatif_id = alt.id
LEFT JOIN prediksi p ON a.id = p.analisis_id AND alt.id = p.alternatif_id_terpilih
WHERE alt.nama = 'Gedung Belajar Bersama H'
ORDER BY a.created_at DESC;
```

### Pattern 4: Get Audit Trail
```sql
-- Get complete audit trail
SELECT 
    al.created_at,
    al.action,
    al.deskripsi,
    alt.nama as alternatif_context
FROM audit_log al
LEFT JOIN analisis a ON al.analisis_id = a.id
LEFT JOIN alternatif_ranking ar ON a.id = ar.analisis_id
LEFT JOIN alternatif alt ON ar.alternatif_id = alt.id
WHERE al.analisis_id IS NOT NULL
ORDER BY al.created_at DESC;
```

---

## 🎯 Dependency Graph

```
┌─ ANALISIS (header)
│  ├─ KRITERIA_WEIGHT
│  │  └─ KRITERIA (master)
│  │
│  ├─ ALTERNATIF_SCORE
│  │  ├─ ALTERNATIF (master)
│  │  └─ KRITERIA (master)
│  │
│  ├─ ALTERNATIF_RANKING
│  │  └─ ALTERNATIF (master)
│  │
│  ├─ PREDIKSI
│  │  └─ ALTERNATIF (master)
│  │
│  ├─ PAIRWISE_COMPARISON
│  │  └─ KRITERIA (master) × KRITERIA (master)
│  │
│  └─ PAIRWISE_ALTERNATIF
│     ├─ KRITERIA (master)
│     └─ ALTERNATIF (master) × ALTERNATIF (master)
│
├─ AUDIT_LOG
│  └─ ANALISIS (optional)
│
└─ VIEWS (derived)
   ├─ v_analisis_summary
   └─ v_top_alternatif
```

---

## 📝 Views Purpose

### v_analisis_summary
```sql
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
GROUP BY ...;
```
**Purpose**: Dashboard summary, quick analytics

### v_top_alternatif
```sql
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
WHERE ar.ranking_posisi <= 5;
```
**Purpose**: Dashboard top performers, quick ranking view

---

## ✅ Integrity Checks

```sql
-- 1. Verify referential integrity
SELECT COUNT(*) FROM kriteria_weight kw 
WHERE NOT EXISTS (SELECT 1 FROM analisis a WHERE a.id = kw.analisis_id);

-- 2. Check for orphaned records
SELECT COUNT(*) FROM alternatif_ranking ar 
WHERE NOT EXISTS (SELECT 1 FROM alternatif a WHERE a.id = ar.alternatif_id);

-- 3. Verify unique constraints
SELECT analisis_id, alternatif_id, COUNT(*) 
FROM alternatif_ranking 
GROUP BY analisis_id, alternatif_id 
HAVING COUNT(*) > 1;

-- 4. Check ranking consistency
SELECT analisis_id, COUNT(*) as duplicate_positions
FROM alternatif_ranking
GROUP BY analisis_id, ranking_posisi
HAVING COUNT(*) > 1;
```

---

## 📖 Documentation Navigation

- Start here: `RINGKASAN_NORMALISASI_BCNF.md`
- Understand normalization: `NORMALISASI_BCNF_DOKUMENTASI.md`
- Implement changes: `PANDUAN_IMPLEMENTASI_BCNF.md`
- Database schema: `spk_ahp_bcnf.sql`
- Helper functions: `db_helper_bcnf.py`
- Migration script: `migration_to_bcnf.sql`

---

**Created**: April 30, 2026
**Status**: Ready for Implementation ✅
