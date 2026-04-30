# PANDUAN IMPLEMENTASI: Integrasi BCNF ke App.py

## Ringkasan

Dokumen ini menjelaskan cara mengintegrasikan struktur database BCNF ke dalam aplikasi Flask (App.py) yang ada.

---

## PHASE 1: Persiapan

### Step 1.1: Backup Database Lama
```bash
# Backup tabel lama sebelum normalisasi
mysqldump -u root spk_ahp analysis_history prediksi > backup_analysis_history_prediksi.sql
```

### Step 1.2: Create Database BCNF
```bash
# Jalankan script BCNF untuk create tabel baru
mysql -u root spk_ahp < spk_ahp_bcnf.sql
```

### Step 1.3: Migrate Data Lama ke BCNF
```bash
# Jalankan script migrasi untuk extract JSON dan insert ke tabel atomic
mysql -u root spk_ahp < migration_to_bcnf.sql

# Verifikasi hasil migrasi
mysql -u root spk_ahp -e "SELECT * FROM v_analisis_summary LIMIT 5;"
```

### Step 1.4: Tambah Helper Functions
- Copy file `db_helper_bcnf.py` ke folder proyek
- Helper functions ini akan digunakan di seluruh App.py

---

## PHASE 2: Perubahan di App.py

### Step 2.1: Import Helper Functions
```python
# Di bagian atas App.py, tambahkan:
from db_helper_bcnf import (
    get_db_connection,
    insert_kriteria,
    insert_alternatif,
    create_analisis,
    insert_kriteria_weights,
    insert_alternatif_ranking,
    insert_prediksi,
    get_all_kriteria,
    get_all_alternatif,
    get_analisis_by_id,
    get_kriteria_weights,
    get_alternatif_ranking,
    get_analysis_history,
    get_top_alternatif,
    update_analisis_status,
    delete_analisis,
    log_audit,
    get_analisis_summary,
    get_top_n_alternatif_by_frequency
)
```

### Step 2.2: Update Fungsi save_analysis()

#### LAMA (JSON):
```python
def save_analysis(k, a, nama_kriteria, weights, ranking, CR, total_score):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO analysis_history
           (created_at, k, a, nama_kriteria, weights, ranking, CR, total_score)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
        (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), k, a,
         json.dumps(nama_kriteria, ensure_ascii=False),
         json.dumps(weights, ensure_ascii=False),
         json.dumps(ranking, ensure_ascii=False),
         float(CR), float(total_score))
    )
    cursor.close()
    conn.close()
```

#### BARU (BCNF - Atomic):
```python
def save_analysis(k, a, nama_kriteria_list, weights, ranking_data, CR, total_score):
    """
    Save analisis ke database BCNF (atomic)
    
    Args:
        k: jumlah kriteria
        a: jumlah alternatif
        nama_kriteria_list: list nama alternatif yang dievaluasi
        weights: {kriteria_id: weight} atau list weights
        ranking_data: [(nama_alternatif, skor), ...]
        CR: Consistency Ratio
        total_score: Total score
    """
    try:
        # 1. Create analisis header
        analisis_id = create_analisis(
            nama_alternatif_list=nama_kriteria_list,
            consistency_ratio=CR,
            total_score=total_score,
            status='final'
        )
        
        # 2. Insert kriteria weights (atomic)
        # weights harus berbentuk {kriteria_id: weight}
        # Jika dari AHP biasanya [w1, w2, w3, w4]
        if isinstance(weights, list):
            # Convert list to dict
            weights_dict = {i+1: w for i, w in enumerate(weights)}
        else:
            weights_dict = weights
        
        insert_kriteria_weights(analisis_id, weights_dict)
        
        # 3. Insert ranking (atomic)
        # ranking_data harus [(nama_alternatif, skor), ...]
        insert_alternatif_ranking(analisis_id, ranking_data)
        
        # 4. Log audit
        log_audit(analisis_id, 'ANALISIS_CREATED', f'Analisis baru dibuat: {a} alternatif, {k} kriteria')
        
        return analisis_id
        
    except Exception as e:
        log_audit(None, 'ANALISIS_ERROR', f'Error saat create analisis: {str(e)}')
        raise Exception(f"Error saving analysis: {e}")
```

### Step 2.3: Update Fungsi save_prediksi()

#### LAMA:
```python
def save_prediksi(banyak_alternatif, nama_alternatif, bobot_alternatif, hasil_keputusan):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO prediksi
           (banyak_alternatif, nama_alternatif, bobot_alternatif, hasil_keputusan)
           VALUES (%s, %s, %s, %s)''',
        (banyak_alternatif,
         json.dumps(nama_alternatif, ensure_ascii=False),
         json.dumps(bobot_alternatif, ensure_ascii=False),
         json.dumps(hasil_keputusan, ensure_ascii=False))
    )
    cursor.close()
    conn.close()
```

#### BARU (BCNF):
```python
def save_prediksi(analisis_id, nama_alternatif_terpilih, alasan=None):
    """
    Save prediksi/rekomendasi ke database BCNF
    
    Args:
        analisis_id: ID dari analisis yang dilakukan
        nama_alternatif_terpilih: Nama alternatif yang dipilih
        alasan: Alasan/keterangan pemilihan (optional)
    """
    try:
        prediksi_id = insert_prediksi(
            analisis_id=analisis_id,
            nama_alternatif_terpilih=nama_alternatif_terpilih,
            alasan=alasan
        )
        
        log_audit(analisis_id, 'PREDIKSI_CREATED', 
                 f'Prediksi dibuat: pilihan={nama_alternatif_terpilih}')
        
        return prediksi_id
        
    except Exception as e:
        log_audit(analisis_id, 'PREDIKSI_ERROR', f'Error saat create prediksi: {str(e)}')
        raise Exception(f"Error saving prediksi: {e}")
```

### Step 2.4: Update Routes untuk Membaca Data

#### Contoh: Route untuk menampilkan history

**LAMA (JSON parsing)**:
```python
@app.route('/history')
def history():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM analysis_history ORDER BY created_at DESC LIMIT 10')
    histories = cursor.fetchall()
    cursor.close()
    conn.close()
    
    # Perlu parse JSON untuk setiap row
    parsed_histories = []
    for h in histories:
        parsed_histories.append({
            'id': h['id'],
            'created_at': h['created_at'],
            'kriteria': json.loads(h['nama_kriteria']),
            'weights': json.loads(h['weights']),
            'ranking': json.loads(h['ranking']),
            'cr': h['CR']
        })
    
    return render_template('history.html', histories=parsed_histories)
```

**BARU (Direct atomic data)**:
```python
@app.route('/history')
def history():
    # Get analysis history (menggunakan helper function)
    histories = get_analysis_history(limit=10)
    
    # Setiap history sudah atomic, tinggal join dengan weights dan ranking
    detailed_histories = []
    for h in histories:
        weights = get_kriteria_weights(h['id'])
        ranking = get_alternatif_ranking(h['id'])
        
        detailed_histories.append({
            'id': h['id'],
            'created_at': h['created_at'],
            'num_kriteria': h['jumlah_kriteria'],
            'num_alternatif': h['jumlah_alternatif'],
            'cr': h['consistency_ratio'],
            'weights': weights,  # Already atomic
            'ranking': ranking,  # Already atomic
            'status': h['status']
        })
    
    return render_template('history.html', histories=detailed_histories)
```

### Step 2.5: Update Fungsi untuk Query Pairwise Matrix

**Tambah fungsi untuk insert pairwise comparisons**:
```python
def insert_pairwise_comparison(analisis_id, kriteria1_id, kriteria2_id, nilai):
    """Insert pairwise comparison untuk kriteria"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            '''INSERT INTO pairwise_comparison
               (analisis_id, kriteria1_id, kriteria2_id, nilai_perbandingan)
               VALUES (%s, %s, %s, %s)''',
            (analisis_id, kriteria1_id, kriteria2_id, float(nilai))
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

def insert_pairwise_alternatif(analisis_id, kriteria_id, alt1_id, alt2_id, nilai):
    """Insert pairwise comparison untuk alternatif"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            '''INSERT INTO pairwise_alternatif
               (analisis_id, kriteria_id, alternatif1_id, alternatif2_id, nilai_perbandingan)
               VALUES (%s, %s, %s, %s, %s)''',
            (analisis_id, kriteria_id, alt1_id, alt2_id, float(nilai))
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
```

---

## PHASE 3: Migrasi Routes

### Routes yang Perlu Update:

#### 1. `/kriteria` - Get semua kriteria
```python
@app.route('/kriteria')
def kriteria():
    kriteria_list = get_all_kriteria()
    return render_template('kriteria.html', kriteria=kriteria_list)
```

#### 2. `/hasil` - Menampilkan hasil akhir
```python
@app.route('/hasil')
def hasil():
    # Get dari session atau dari request
    ranking = session.get('ranking', [])
    
    # Insert ke database
    analisis_id = session.get('analisis_id')
    if analisis_id:
        ranking_from_db = get_alternatif_ranking(analisis_id)
        
        # Format untuk template
        formatted_ranking = [
            {
                'rank': r['ranking_posisi'],
                'nama': r['nama_alternatif'],
                'skor': r['total_skor']
            }
            for r in ranking_from_db
        ]
        
        return render_template('hasil.html', ranking=formatted_ranking, analisis_id=analisis_id)
    
    return redirect(url_for('index'))
```

#### 3. `/prediksi` - Create prediksi/rekomendasi
```python
@app.route('/prediksi', methods=['POST'])
def prediksi():
    try:
        analisis_id = session.get('analisis_id')
        nama_terpilih = request.form.get('pilihan')
        alasan = request.form.get('alasan', None)
        
        if not analisis_id or not nama_terpilih:
            return render_template('error.html', error='Data tidak lengkap'), 400
        
        prediksi_id = save_prediksi(analisis_id, nama_terpilih, alasan)
        
        # Update status analisis menjadi final
        update_analisis_status(analisis_id, 'final')
        
        return render_template('prediksi_sukses.html', 
                             pilihan=nama_terpilih,
                             prediksi_id=prediksi_id)
    
    except Exception as e:
        return render_template('error.html', error=str(e)), 500
```

---

## PHASE 4: Update Templates (Jika Diperlukan)

### Contoh: Update history.html

```html
<!-- Lama: Parse JSON di template -->
{% for h in histories %}
    {% set kriteria = h.kriteria | fromjson %}
    {% set ranking = h.ranking | fromjson %}
    <tr>
        <td>{{ h.id }}</td>
        <td>{{ h.created_at }}</td>
        <td>{{ kriteria | length }}</td>
        <td>{{ ranking[0][0] }}</td>
        <td>{{ h.cr | round(4) }}</td>
    </tr>
{% endfor %}

<!-- Baru: Data sudah atomic -->
{% for h in histories %}
    <tr>
        <td>{{ h.id }}</td>
        <td>{{ h.created_at }}</td>
        <td>{{ h.num_kriteria }}</td>
        <td>{{ h.ranking[0].nama_alternatif }}</td>
        <td>{{ h.cr | round(4) }}</td>
    </tr>
{% endfor %}
```

---

## PHASE 5: Testing & Validation

### Checklist Testing:

- [ ] Database BCNF berhasil di-create
- [ ] Data lama berhasil dimigrate
- [ ] Helper functions dapat di-import
- [ ] Route `/kriteria` menampilkan kriteria dengan benar
- [ ] Route untuk input alternatif bekerja
- [ ] Route matrix comparison bekerja
- [ ] Route hasil menampilkan ranking dengan benar
- [ ] Route prediksi dapat save rekomendasi
- [ ] Route history menampilkan data atomicnya
- [ ] Dashboard menampilkan statistik dengan benar
- [ ] Audit log terekam untuk setiap action

### SQL Queries untuk Verifikasi:

```sql
-- 1. Check data integritas
SELECT COUNT(*) FROM kriteria;
SELECT COUNT(*) FROM alternatif;
SELECT COUNT(*) FROM analisis;
SELECT COUNT(*) FROM kriteria_weight;
SELECT COUNT(*) FROM alternatif_ranking;

-- 2. Check foreign key relationships
SELECT a.id, COUNT(kw.id) as weight_count
FROM analisis a
LEFT JOIN kriteria_weight kw ON a.id = kw.analisis_id
GROUP BY a.id;

-- 3. Check views
SELECT * FROM v_analisis_summary;
SELECT * FROM v_top_alternatif;

-- 4. Check audit log
SELECT * FROM audit_log ORDER BY created_at DESC LIMIT 10;
```

---

## PHASE 6: Cleanup (Setelah Verified)

Setelah semua testing selesai dan berjalan normal:

```sql
-- Backup tabel lama (sudah safe di file)
-- Kemudian drop tabel lama
DROP TABLE IF EXISTS analysis_history;
DROP TABLE IF EXISTS prediksi;
-- (Hanya jika sudah 100% yakin data sudah di-migrate)
```

---

## Summary Perubahan

| Aspek | Lama | Baru |
|-------|------|------|
| **Data Storage** | JSON strings | Atomic values |
| **Normalisasi** | Unnormalized | BCNF |
| **Anomali** | Update/Delete Anomaly | Tidak ada |
| **Query Complexity** | JSON parsing | SQL joins |
| **Performance** | Slow (JSON parse) | Fast (indexed) |
| **Data Integrity** | Lemah (text) | Kuat (FK constraints) |
| **Audit** | Manual | Auto via triggers |
| **Scalability** | Limited | Excellent |

---

## Tips & Best Practices

1. **Selalu gunakan helper functions** daripada raw SQL
2. **Selalu log audit** untuk setiap action penting
3. **Validate data** di aplikasi sebelum insert ke DB
4. **Use transactions** untuk operasi multi-step
5. **Create indexes** untuk frequent queries
6. **Monitor performance** setelah migrasi
7. **Keep backups** dalam jangka waktu tertentu

---

## Troubleshooting

### Error: "Foreign Key Constraint Failed"
- Pastikan alternatif/kriteria sudah di-insert terlebih dahulu
- Check apakah ID yang direferensikan ada di master table

### Error: "Duplicate Key"
- Check unique constraints di tabel (analisis_id + kriteria_id, dll)
- Pastikan tidak ada duplikat insert

### Performance Issues
- Add indexes jika query lambat
- Use EXPLAIN untuk analyze query plan
- Check apakah ada missing indexes

---

Dokumen ini adalah referensi lengkap untuk implementasi BCNF. Ikuti phase demi phase untuk migrasi yang smooth!
