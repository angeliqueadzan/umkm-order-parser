# Dokumentasi Dataset — Ekstraktor Chat Grup / Pengumuman ke JSON Jadwal

**Peran:** Anggota 1 (Data Engineer — Pembuat & Formatter Dataset Training) — Pola A  
**Backbone Target:** `Qwen 2.5 1.5B Instruct` (Format ChatML / `messages`)

---

## 1. Struktur File Hasil Kerja Anggota 1

```text
├── data/
│   ├── raw/
│   │   └── calendar_events_raw.jsonl    # 360 baris data mentah + metadata (untuk EDA Anggota 4)
│   └── processed/
│       ├── train.jsonl                  # 360 baris format ChatML siap training Unsloth/TRL
│       └── sample_dummy_10.jsonl        # 10 sampel pertama untuk dry-run cepat Anggota 2
├── scripts/
│   ├── generate_dataset.py              # Generator dataset kustom chat jadwal (reproducible, seed=42)
│   └── format_to_chatml.py              # Validator skema JSON & konverter ke format ChatML
└── docs/
    └── DATA_DOCUMENTATION.md            # Dokumen ini (panduan serah terima tim)
```

---

## 2. System Prompt Baku (WAJIB SAMA di Semua Tahap)

Gunakan teks *system prompt* berikut secara identik pada **Fine-Tuning (Anggota 2)**, **Ollama `Modelfile` (Anggota 3)**, dan **Evaluasi `test.jsonl` (Anggota 4)**:

```text
Anda adalah sistem ekstraksi jadwal kegiatan dari pesan chat grup berbahasa Indonesia. Tugas Anda adalah mengubah pesan pengumuman atau undangan menjadi objek JSON yang valid sesuai skema berikut tanpa teks tambahan, markdown, atau penjelasan apa pun. Normalisasikan waktu ke format 24-jam HH:MM (misalnya 'jam 4 sore' menjadi '16:00') dan tanggal lengkap ke format YYYY-MM-DD jika tahun disebutkan. Jika pesan bukan merupakan jadwal atau pengumuman kegiatan, kembalikan is_event: false dengan seluruh field lain bernilai null. Field yang tidak disebutkan dalam pesan harus diisi null.

Skema JSON:
{"is_event": boolean, "nama_acara": string|null, "tanggal": string|null, "waktu_mulai": string|null, "waktu_selesai": string|null, "lokasi": string|null, "pic": string|null, "catatan": string|null}
```

---

## 3. Skema Output JSON & Aturan Normalisasi

Setiap respons `assistant` berupa **JSON valid murni** (tanpa markdown fence ` ```json ` atau teks pembuka) dengan tepat 8 *top-level keys*:

| Field | Tipe | Aturan Normalisasi |
| :--- | :--- | :--- |
| `is_event` | `boolean` | `true` untuk pesan jadwal/undangan/pengumuman kegiatan; `false` untuk obrolan biasa/sapaan/tanya-tanya |
| `nama_acara` | `string \| null` | Nama kegiatan/agenda yang dirapikan, atau `null` jika `is_event: false` |
| `tanggal` | `string \| null` | Format `YYYY-MM-DD` jika tanggal + tahun disebutkan eksplisit (misal `15 Des 2026` → `2026-12-15`), atau teks hari/tanggal singkat yang bersih jika relatif/tanpa tahun (misal `Besok`, `Senin, 14 Desember`), atau `null` |
| `waktu_mulai` | `string \| null` | Format 24-jam `HH:MM` (misal `jam 4 sore` → `16:00`, `setengah 8 malam` → `19:30`), atau `null` |
| `waktu_selesai` | `string \| null` | Format 24-jam `HH:MM` jika rentang waktu disebutkan, selain itu `null` |
| `lokasi` | `string \| null` | Nama ruangan, tempat fisik, atau platform online (`Zoom Meeting`, `Google Meet`, `TULT 0708`, dll.), atau `null` |
| `pic` | `string \| null` | Nama narahubung / CP / penanggung jawab jika disebutkan, selain itu `null` |
| `catatan` | `string \| null` | Informasi tambahan penting (`bawa laptop`, `wajib hadir`, `dresscode`, dll.), atau `null` |

---

## 4. Ringkasan Statistik Dataset

* **Total baris valid:** `360` baris (`0` duplikasi, 100% lolos validasi skema JSON & regex waktu `HH:MM`)
* **Rata-rata panjang input:** `112.8` karakter
* **Proporsi Event vs Non-Event:** `330` event (`91.7%`) dan `30` non-event (`8.3%`)
* **Distribusi Kategori (seimbang):**
  * `kuliah_akademik`: 55
  * `organisasi_kampus`: 55
  * `kerja_kantor`: 55
  * `komunitas_seminar`: 55
  * `nongkrong_sosial`: 55
  * `keluarga_rt`: 55
  * `non_event`: 30
* **Distribusi Gaya Chat:**
  * `santai_grup`: 82
  * `singkat_typo`: 70
  * `broadcast_resmi`: 57
  * `waktu_lisan`: 52
  * `parsial_minimal`: 36
  * `pengumuman_dosen`: 33
  * `bukan_event`: 30

---

## 5. Cara Menjalankan Ulang Pipeline (Replikasi)

```bash
python scripts/generate_dataset.py
python scripts/format_to_chatml.py
```

---

## 6. Panduan Serah Terima ke Tim

### Untuk Anggota 2 (ML / Fine-Tuning Engineer)
* **Dry-run awal:** pakai `data/processed/sample_dummy_10.jsonl` dulu di Colab Unsloth untuk memastikan kode training + export GGUF jalan tanpa error.
* **Training penuh:** load `data/processed/train.jsonl` menggunakan `datasets.load_dataset("json", data_files="train.jsonl", split="train")`, lalu terapkan `tokenizer.apply_chat_template(example["messages"], tokenize=False)` pada kolom `messages`.

### Untuk Anggota 4 (Data Quality, QA & Tech Writer)
* Gunakan `data/raw/calendar_events_raw.jsonl` (yang sudah memuat field `metadata`) untuk membuat **skrip EDA + visualisasi grafik distribusi** (kategori, gaya chat, panjang teks, proporsi field `null`) untuk masuk ke laporan.
* Buat file **`data/processed/test.jsonl`** berisi **30–50 contoh chat jadwal & non-jadwal baru (unseen)** yang belum ada di `train.jsonl` (pastikan pakai *System Prompt* & skema JSON yang persis sama di Bagian 2 & 3) untuk benchmark **Base Model vs Fine-Tuned Model**.
