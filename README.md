# Calendar Event Parser — Fine-Tuning Local LLM (Qwen 2.5 1.5B)

Proyek **Kelompok 2** — **Fine-Tuning Local LLM** untuk mengekstrak pesan chat grup / pengumuman berbahasa Indonesia yang tidak terstruktur (singkatan, typo, waktu lisan seperti *"jam 4 sore"*) menjadi **objek JSON jadwal terstruktur siap masuk kalender**, sekaligus mendeteksi pesan biasa yang bukan jadwal (`is_event: false`).

## Ringkasan Sistem
- **Kasus:** Text-to-JSON Domain Khusus (Ekstraktor Chat Grup / Pengumuman ke JSON Jadwal Kalender)
- **Backbone Model:** `Qwen 2.5 1.5B Instruct`
- **Metode Fine-Tuning:** QLoRA (4-bit) menggunakan **Unsloth + Hugging Face Transformers + TRL + PEFT**
- **Deployment Lokal:** **Ollama** (format GGUF `q4_k_m`) + **Gradio UI** (perbandingan *Before vs After Fine-Tuning*)

---

## Pembagian Tugas Kelompok 2 (Pola A)

| Peran | Anggota | NIM | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| **Anggota 1** — Data Engineer | Angelique Adzan | 103012300109 | Desain skema JSON jadwal, generator dataset kustom (`360` data), validasi & formatting ChatML (`train.jsonl`, `sample_dummy_10.jsonl`) |
| **Anggota 2** — ML / Fine-Tuning Engineer | *(Pilih: Michelina / Annisa / Imelda)* | *(Isi NIM)* | Fine-tuning QLoRA di Google Colab (Unsloth), eksperimen hyperparameter & kurva loss, export model ke GGUF |
| **Anggota 3** — Deployment & UI Specialist | *(Pilih: Michelina / Annisa / Imelda)* | *(Isi NIM)* | Setup Ollama (`Modelfile` Base & Fine-Tuned), bangun UI Gradio *side-by-side* Before vs After |
| **Anggota 4** — Data Quality, QA & Tech Writer | *(Pilih: Michelina / Annisa / Imelda)* | *(Isi NIM)* | EDA & visualisasi dataset, pembuatan `test.jsonl` (30–50 soal unseen), benchmark evaluasi otomatis, dan laporan tutorial |

*(Anggota Kelompok 2: Michelina Patricia Simangunsong — 103012300223, Annisa Azzahratul Ilmi — 103012300434, Imelda — 103012330535, Angelique Adzan — 103012300109)*

---

## Struktur Repositori

```text
├── data/
│   ├── raw/
│   │   └── calendar_events_raw.jsonl    # Dataset mentah + metadata (untuk EDA)
│   └── processed/
│       ├── train.jsonl                  # 360 baris format ChatML siap training
│       ├── sample_dummy_10.jsonl        # 10 sampel untuk dry-run cepat
│       └── test.jsonl                   # (Anggota 4) 30-50 soal uji unseen
├── scripts/
│   ├── generate_dataset.py              # Generator dataset kustom chat jadwal (seed=42)
│   └── format_to_chatml.py              # Validator skema JSON & konverter ChatML
├── notebooks/                           # (Anggota 2) Notebook fine-tuning Unsloth (.ipynb)
├── deployment/                          # (Anggota 3) Modelfile Ollama & app.py (Gradio UI)
├── evaluation/                          # (Anggota 4) Skrip EDA & evaluasi Before vs After
├── docs/
│   └── DATA_DOCUMENTATION.md            # Spesifikasi skema JSON, System Prompt baku & serah terima
├── .gitignore
└── README.md
```

---

## Alur Replikasi

### 1. Persiapan Dataset (Anggota 1)
Detail lengkap skema JSON, aturan normalisasi waktu/tanggal, dan **System Prompt baku** tersedia di [`docs/DATA_DOCUMENTATION.md`](docs/DATA_DOCUMENTATION.md).

```bash
python scripts/generate_dataset.py
python scripts/format_to_chatml.py
```

### 2. Fine-Tuning QLoRA (Anggota 2)
- Jalankan notebook di folder `notebooks/` menggunakan Google Colab (GPU T4).
- Upload hasil export `.gguf` ke Google Drive / Hugging Face dan cantumkan tautannya di sini:
  - **Link Model GGUF:** *(tambahkan link setelah training selesai)*

### 3. Deployment Lokal dengan Ollama & Gradio (Anggota 3)
- Download file `.gguf`, lalu buat model lokal menggunakan `deployment/Modelfile`.
- Jalankan aplikasi UI Gradio di `deployment/app.py` untuk demo *Before vs After*.

### 4. Evaluasi & Benchmarking (Anggota 4)
- Jalankan skrip EDA dan evaluasi batch pada `data/processed/test.jsonl` di folder `evaluation/`.
