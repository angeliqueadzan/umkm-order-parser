"""
Formatter Dataset Mentah -> Format ChatML (messages) untuk Qwen 2.5 1.5B Instruct.

Tugas Anggota 1 (Data Engineer) - Pola A
Membaca data/raw/umkm_orders_raw.jsonl, memvalidasi skema JSON secara ketat,
mengonversi ke format ChatML (`messages`) siap pakai untuk Unsloth / TRL SFTTrainer,
serta menghasilkan file sample_dummy_10.jsonl untuk dry-run Anggota 2.
"""

import json
from collections import Counter
from pathlib import Path

SYSTEM_PROMPT = (
    "Anda adalah sistem ekstraksi pesanan UMKM Indonesia. Tugas Anda adalah mengubah "
    "pesan chat pembeli menjadi objek JSON yang valid sesuai skema berikut tanpa teks "
    "tambahan, markdown, atau penjelasan apa pun. Jika pesan bukan merupakan pesanan "
    "(misalnya hanya bertanya stok, harga, atau ongkir), kembalikan is_order: false "
    "dengan items: [] dan field lain bernilai null. Field yang tidak disebutkan oleh "
    "pembeli harus diisi null.\n\n"
    "Skema JSON:\n"
    '{"is_order": boolean, "nama_pembeli": string|null, "no_hp": string|null, '
    '"items": [{"nama_produk": string, "varian": string|null, "qty": integer, '
    '"catatan": string|null}], "alamat": string|null, "kurir": string|null, '
    '"metode_bayar": string|null, "catatan_umum": string|null}'
)

REQUIRED_TOP_KEYS = {
    "is_order",
    "nama_pembeli",
    "no_hp",
    "items",
    "alamat",
    "kurir",
    "metode_bayar",
    "catatan_umum",
}

REQUIRED_ITEM_KEYS = {"nama_produk", "varian", "qty", "catatan"}


def validate_output_schema(output: dict, row_id: str) -> None:
    if set(output.keys()) != REQUIRED_TOP_KEYS:
        raise ValueError(f"[{row_id}] Key top-level tidak sesuai: {set(output.keys())}")
    if not isinstance(output["is_order"], bool):
        raise ValueError(f"[{row_id}] is_order harus boolean")
    if not isinstance(output["items"], list):
        raise ValueError(f"[{row_id}] items harus list")

    if output["is_order"]:
        if len(output["items"]) == 0:
            raise ValueError(f"[{row_id}] is_order=True tapi items kosong")
        for idx, item in enumerate(output["items"]):
            if set(item.keys()) != REQUIRED_ITEM_KEYS:
                raise ValueError(f"[{row_id}] item[{idx}] key tidak sesuai: {set(item.keys())}")
            if not isinstance(item["nama_produk"], str) or not item["nama_produk"].strip():
                raise ValueError(f"[{row_id}] item[{idx}].nama_produk harus string non-kosong")
            if not isinstance(item["qty"], int) or item["qty"] < 1:
                raise ValueError(f"[{row_id}] item[{idx}].qty harus integer >= 1")
    else:
        if len(output["items"]) != 0:
            raise ValueError(f"[{row_id}] is_order=False tapi items tidak kosong")


def main():
    base_dir = Path(__file__).resolve().parent.parent
    raw_path = base_dir / "data" / "raw" / "umkm_orders_raw.jsonl"
    out_dir = base_dir / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    train_path = out_dir / "train.jsonl"
    dummy_path = out_dir / "sample_dummy_10.jsonl"

    if not raw_path.exists():
        raise FileNotFoundError(
            f"File mentah tidak ditemukan: {raw_path}. Jalankan generate_dataset.py terlebih dahulu."
        )

    formatted_rows = []
    seen_inputs = set()
    kategori_counter = Counter()
    style_counter = Counter()
    order_counter = Counter()
    total_input_chars = 0

    with raw_path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            row_id = rec.get("id", f"LINE-{line_no}")
            user_text = rec["input"].strip()
            output_obj = rec["output"]
            meta = rec.get("metadata", {})

            if not user_text:
                raise ValueError(f"[{row_id}] input kosong")

            norm_key = user_text.lower()
            if norm_key in seen_inputs:
                raise ValueError(f"[{row_id}] Duplikasi input terdeteksi: {user_text[:60]}")
            seen_inputs.add(norm_key)

            validate_output_schema(output_obj, row_id)

            assistant_json = json.dumps(output_obj, ensure_ascii=False)
            # Double-check valid JSON roundtrip
            json.loads(assistant_json)

            chatml_record = {
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_text},
                    {"role": "assistant", "content": assistant_json},
                ]
            }
            formatted_rows.append(chatml_record)

            kategori_counter[meta.get("kategori", "unknown")] += 1
            style_counter[meta.get("gaya_chat", "unknown")] += 1
            order_counter["order" if output_obj["is_order"] else "non_order"] += 1
            total_input_chars += len(user_text)

    with train_path.open("w", encoding="utf-8") as f:
        for row in formatted_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Ambil 10 sampel pertama untuk dry-run Orang 2
    with dummy_path.open("w", encoding="utf-8") as f:
        for row in formatted_rows[:10]:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("=" * 60)
    print(f"[OK] Validasi & konversi ChatML selesai!")
    print(f"     Total baris valid : {len(formatted_rows)}")
    print(f"     Duplikasi         : 0")
    print(f"     Rata-rata panjang : {total_input_chars / len(formatted_rows):.1f} karakter")
    print(f"     Order vs Non-Order: {dict(order_counter)}")
    print(f"     Per Kategori      : {dict(kategori_counter)}")
    print(f"     Per Gaya Chat     : {dict(style_counter)}")
    print(f"     Output Train      : {train_path}")
    print(f"     Output Dummy (10) : {dummy_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
