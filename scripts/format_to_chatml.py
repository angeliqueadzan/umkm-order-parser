"""
Formatter Dataset Mentah -> Format ChatML (messages) untuk Qwen 2.5 1.5B Instruct.

Tugas Anggota 1 (Data Engineer) - Pola A
Membaca data/raw/calendar_events_raw.jsonl, memvalidasi skema JSON secara ketat,
mengonversi ke format ChatML (`messages`) siap pakai untuk Unsloth / TRL SFTTrainer,
serta menghasilkan file sample_dummy_10.jsonl untuk dry-run Anggota 2.
"""

import json
import re
from collections import Counter
from pathlib import Path

SYSTEM_PROMPT = (
    "Anda adalah sistem ekstraksi jadwal kegiatan dari pesan chat grup berbahasa Indonesia. "
    "Tugas Anda adalah mengubah pesan pengumuman atau undangan menjadi objek JSON yang valid "
    "sesuai skema berikut tanpa teks tambahan, markdown, atau penjelasan apa pun. "
    "Normalisasikan waktu ke format 24-jam HH:MM (misalnya 'jam 4 sore' menjadi '16:00') dan "
    "tanggal lengkap ke format YYYY-MM-DD jika tahun disebutkan. Jika pesan bukan merupakan "
    "jadwal atau pengumuman kegiatan, kembalikan is_event: false dengan seluruh field lain bernilai null. "
    "Field yang tidak disebutkan dalam pesan harus diisi null.\n\n"
    "Skema JSON:\n"
    '{"is_event": boolean, "nama_acara": string|null, "tanggal": string|null, '
    '"waktu_mulai": string|null, "waktu_selesai": string|null, "lokasi": string|null, '
    '"pic": string|null, "catatan": string|null}'
)

REQUIRED_KEYS = {
    "is_event",
    "nama_acara",
    "tanggal",
    "waktu_mulai",
    "waktu_selesai",
    "lokasi",
    "pic",
    "catatan",
}

TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def validate_output_schema(output: dict, row_id: str) -> None:
    if set(output.keys()) != REQUIRED_KEYS:
        raise ValueError(f"[{row_id}] Key tidak sesuai: {set(output.keys())}")
    if not isinstance(output["is_event"], bool):
        raise ValueError(f"[{row_id}] is_event harus boolean")

    if output["is_event"]:
        if not isinstance(output["nama_acara"], str) or not output["nama_acara"].strip():
            raise ValueError(f"[{row_id}] is_event=True tapi nama_acara kosong")
        for time_key in ("waktu_mulai", "waktu_selesai"):
            val = output[time_key]
            if val is not None and not TIME_RE.match(val):
                raise ValueError(f"[{row_id}] {time_key} tidak berformat HH:MM: {val}")
    else:
        for k in REQUIRED_KEYS - {"is_event"}:
            if output[k] is not None:
                raise ValueError(f"[{row_id}] is_event=False tapi {k} bukan null: {output[k]}")


def main():
    base_dir = Path(__file__).resolve().parent.parent
    raw_path = base_dir / "data" / "raw" / "calendar_events_raw.jsonl"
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
    event_counter = Counter()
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
            event_counter["event" if output_obj["is_event"] else "non_event"] += 1
            total_input_chars += len(user_text)

    with train_path.open("w", encoding="utf-8") as f:
        for row in formatted_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    with dummy_path.open("w", encoding="utf-8") as f:
        for row in formatted_rows[:10]:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("=" * 60)
    print("[OK] Validasi & konversi ChatML selesai!")
    print(f"     Total baris valid : {len(formatted_rows)}")
    print("     Duplikasi         : 0")
    print(f"     Rata-rata panjang : {total_input_chars / len(formatted_rows):.1f} karakter")
    print(f"     Event vs Non-Event: {dict(event_counter)}")
    print(f"     Per Kategori      : {dict(kategori_counter)}")
    print(f"     Per Gaya Chat     : {dict(style_counter)}")
    print(f"     Output Train      : {train_path}")
    print(f"     Output Dummy (10) : {dummy_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
