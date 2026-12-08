# Dokumentasi Dataset — Parser Chat Orderan UMKM ke JSON

**Peran:** Anggota 1 (Data Engineer — Pembuat & Formatter Dataset Training) — Pola A  
**Backbone Target:** `Qwen 2.5 1.5B Instruct` (Format ChatML / `messages`)

---

## 1. Struktur File Hasil Kerja Anggota 1

```text
├── data/
│   ├── raw/
│   │   └── umkm_orders_raw.jsonl        # 360 baris data mentah + metadata (untuk EDA Anggota 4)
│   └── processed/
│       ├── train.jsonl                  # 360 baris format ChatML siap training Unsloth/TRL
│       └── sample_dummy_10.jsonl        # 10 sampel pertama untuk dry-run cepat Anggota 2
├── scripts/
│   ├── generate_dataset.py              # Generator dataset kustom UMKM (reproducible, seed=42)
│   └── format_to_chatml.py              # Validator skema JSON & konverter ke format ChatML
└── docs/
    └── DATA_DOCUMENTATION.md            # Dokumen ini (panduan serah terima tim)
```

---

## 2. System Prompt Baku (WAJIB SAMA di Semua Tahap)

Gunakan teks *system prompt* berikut secara identik pada **Fine-Tuning (Anggota 2)**, **Ollama `Modelfile` (Anggota 3)**, dan **Evaluasi `test.jsonl` (Anggota 4)**:

```text
Anda adalah sistem ekstraksi pesanan UMKM Indonesia. Tugas Anda adalah mengubah pesan chat pembeli menjadi objek JSON yang valid sesuai skema berikut tanpa teks tambahan, markdown, atau penjelasan apa pun. Jika pesan bukan merupakan pesanan (misalnya hanya bertanya stok, harga, atau ongkir), kembalikan is_order: false dengan items: [] dan field lain bernilai null. Field yang tidak disebutkan oleh pembeli harus diisi null.

Skema JSON:
{"is_order": boolean, "nama_pembeli": string|null, "no_hp": string|null, "items": [{"nama_produk": string, "varian": string|null, "qty": integer, "catatan": string|null}], "alamat": string|null, "kurir": string|null, "metode_bayar": string|null, "catatan_umum": string|null}
```

---

## 3. Skema Output JSON & Aturan Normalisasi

Setiap respons `assistant` berupa **JSON valid murni** (tanpa markdown fence ` ```json ` atau teks pembuka) dengan tepat 8 *top-level keys*:

| Field | Tipe | Aturan Normalisasi |
| :--- | :--- | :--- |
| `is_order` | `boolean` | `true` untuk pesan orderan; `false` untuk chat tanya stok/ongkir/sapaan/komplain |
| `nama_pembeli` | `string \| null` | Nama penerima/pembeli jika disebutkan, selain itu `null` |
| `no_hp` | `string \| null` | Nomor HP/WA dinormalisasi ke digit bersih diawali `08...` (tanpa spasi/strip/`+62`), atau `null` |
| `items` | `array<object>` | Daftar barang dipesan (`[]` jika `is_order: false`). Tiap item berisi: `nama_produk` (`string`), `varian` (`string \| null`), `qty` (`integer >= 1`), `catatan` (`string \| null`) |
| `alamat` | `string \| null` | Alamat pengiriman sesuai pesan, atau `null` |
| `kurir` | `string \| null` | Dinormalisasi ke: `JNE`, `J&T`, `SiCepat`, `AnterAja`, `GoSend`, `GrabExpress`, `SPX`, `Pos Indonesia`, `Pickup`, atau `null` |
| `metode_bayar` | `string \| null` | Dinormalisasi ke: `COD`, `Transfer`, `QRIS`, `E-Wallet`, atau `null` |
| `catatan_umum` | `string \| null` | Catatan pengiriman/packing umum di luar catatan per item, atau `null` |

---

## 4. Ringkasan Statistik Dataset

* **Total baris valid:** `360` baris (`0` duplikasi, 100% lolos validasi skema JSON)
* **Rata-rata panjang input:** `168.2` karakter
* **Proporsi Order vs Non-Order:** `330` order (`91.7%`) dan `30` non-order (`8.3%`)
* **Distribusi Kategori UMKM (seimbang):**
  * `fashion`: 55
  * `kuliner`: 55
  * `frozen_food`: 55
  * `skincare`: 55
  * `aksesoris_gadget`: 55
  * `kue_hampers`: 55
  * `non_order`: 30
* **Distribusi Gaya Chat:**
  * `santai_wa`: 86
  * `singkat_typo`: 69
  * `multi_item_kompleks`: 40
  * `form_wa`: 39
  * `parsial_minimal`: 35
  * `sopan_formal`: 32
  * `bukan_order`: 30
  * `angka_kata`: 29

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
* Gunakan `data/raw/umkm_orders_raw.jsonl` (yang sudah memuat field `metadata`) untuk membuat **skrip EDA + visualisasi grafik distribusi** (kategori, gaya chat, jumlah item, panjang teks) untuk masuk ke laporan.
* Buat file **`data/processed/test.jsonl`** berisi **30–50 contoh chat baru (unseen)** yang belum ada di `train.jsonl` (pastikan pakai *System Prompt* & skema JSON yang persis sama di Bagian 2 & 3) untuk benchmark **Base Model vs Fine-Tuned Model**.
