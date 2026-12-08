"""
Generator Dataset Mentah: Ekstraktor Chat Grup / Pengumuman ke JSON Jadwal (Calendar Event Parser).

Tugas Anggota 1 (Data Engineer) - Pola A
Menghasilkan 360 baris data unik (330 event lintas 6 kategori + 30 non-event)
dalam format JSONL mentah beserta metadata (kategori, gaya_chat) untuk EDA & validasi
oleh Anggota 4 serta formatting ke ChatML untuk Anggota 2.
"""

import json
import random
from pathlib import Path

SEED = 42

# ==============================================================================
# MASTER DATA JADWAL & PENGUMUMAN INDONESIA
# ==============================================================================

EVENTS_BY_CATEGORY = {
    "kuliah_akademik": [
        {"nama": "Kelas Pengganti Machine Learning", "alias": ["kelas pengganti ML", "kls pengganti machine learning", "kuliah pengganti ML"]},
        {"nama": "Kuis Algoritma dan Struktur Data", "alias": ["kuis ASD", "quiz struktur data", "kuis algoritma"]},
        {"nama": "Praktikum Basis Data", "alias": ["praktikum basdat", "prak basis data", "lab basdat"]},
        {"nama": "Bimbingan Skripsi", "alias": ["bimbingan skripsi", "bimbingan TA", "konsultasi skripsi"]},
        {"nama": "Presentasi Proyek Besar GenAI", "alias": ["presentasi tubes GenAI", "demo proyek GenAI", "presentasi besar GenAI"]},
        {"nama": "Asistensi Pemrograman Web", "alias": ["asistensi pemweb", "asistensi web", "tutor pemweb"]},
        {"nama": "Ujian Tengah Semester Kalkulus", "alias": ["UTS Kalkulus", "ujian tengah semester kalkulus"]},
        {"nama": "Responsi Sistem Operasi", "alias": ["responsi sisop", "responsi OS", "responsi sistem operasi"]},
    ],
    "organisasi_kampus": [
        {"nama": "Rapat Koordinasi Panitia Ospek", "alias": ["rapat panitia ospek", "rakor ospek", "rapat koordinasi ospek"]},
        {"nama": "Technical Meeting Lomba Hackathon", "alias": ["TM lomba hackathon", "technical meeting hackathon", "TM hackathon"]},
        {"nama": "Rapat Bulanan Himpunan Informatika", "alias": ["rapat himpunan", "rapat bulanan HMIF", "rakor hima"]},
        {"nama": "Briefing Open Recruitment UKM", "alias": ["briefing oprec UKM", "briefing panitia oprec", "rapat oprec"]},
        {"nama": "Evaluasi Program Kerja Divisi Acara", "alias": ["evaluasi proker acara", "eval divisi acara", "rapat evaluasi proker"]},
        {"nama": "Gladi Bersih Seminar Nasional", "alias": ["gladi bersih semnas", "GR seminar nasional", "gladi resik acara"]},
        {"nama": "Wawancara Calon Pengurus BEM", "alias": ["wawancara BEM", "interview calon pengurus BEM", "seleksi BEM"]},
    ],
    "kerja_kantor": [
        {"nama": "Weekly Sync Tim Produk", "alias": ["weekly sync tim produk", "sync mingguan produk", "meeting weekly produk"]},
        {"nama": "Sprint Review dan Demo", "alias": ["sprint review", "demo sprint", "review sprint"]},
        {"nama": "Daily Standup Engineering", "alias": ["daily standup", "standup tim eng", "standup pagi"]},
        {"nama": "Presentasi Proposal Klien", "alias": ["presentasi klien", "pitching proposal klien", "meeting sama klien"]},
        {"nama": "Townhall Perusahaan Q4", "alias": ["townhall Q4", "townhall kantor", "all hands meeting"]},
        {"nama": "Onboarding Karyawan Baru", "alias": ["onboarding anak baru", "sesi onboarding", "orientasi karyawan baru"]},
        {"nama": "Review Desain UI/UX Aplikasi", "alias": ["design review", "review UI/UX", "bahas desain aplikasi"]},
    ],
    "komunitas_seminar": [
        {"nama": "Webinar Pengenalan Local LLM", "alias": ["webinar local LLM", "webinar AI & LLM", "sharing session LLM"]},
        {"nama": "Workshop UI/UX Figma Dasar", "alias": ["workshop figma", "workshop UI/UX", "pelatihan figma"]},
        {"nama": "Bootcamp Python untuk Data Science", "alias": ["bootcamp python", "kelas data science", "bootcamp DS"]},
        {"nama": "Talkshow Karir Software Engineer", "alias": ["talkshow karir SWE", "talkshow tech career", "bedah karir IT"]},
        {"nama": "Meetup Komunitas Open Source Bandung", "alias": ["meetup open source", "kopdar komunitas OSS", "meetup dev bandung"]},
        {"nama": "Kelas Persiapan Sertifikasi Cloud", "alias": ["kelas sertifikasi cloud", "study jam cloud", "belajar bareng cloud"]},
    ],
    "nongkrong_sosial": [
        {"nama": "Kerja Kelompok Tugas Akhir", "alias": ["kerkel tugas", "kerja kelompok", "nugas bareng"]},
        {"nama": "Main Futsal Bareng Angkatan", "alias": ["futsal bareng", "main futsal", "sparing futsal"]},
        {"nama": "Buka Puasa Bersama Kelas", "alias": ["bukber kelas", "buka bersama", "bukber angkatan"]},
        {"nama": "Badminton Rutin Mingguan", "alias": ["badminton bareng", "tepok bulu", "mabar badminton"]},
        {"nama": "Makan Malam Perpisahan Magang", "alias": ["dinner perpisahan", "makan malam bareng", "farewell dinner"]},
        {"nama": "Nongkrong & Ngopi Bareng", "alias": ["ngopi bareng", "nongkrong santai", "kumpul ngopi"]},
    ],
    "keluarga_rt": [
        {"nama": "Kerja Bakti Lingkungan RT 03", "alias": ["kerja bakti RT 03", "gotong royong warga", "bersih-bersih komplek"]},
        {"nama": "Arisan Bulanan Ibu-Ibu RT", "alias": ["arisan RT", "arisan bulanan ibu2", "kumpul arisan"]},
        {"nama": "Rapat Persiapan 17 Agustusan", "alias": ["rapat panitia 17an", "rapat karang taruna 17an", "bahas lomba 17 agustus"]},
        {"nama": "Pengajian Rutin Malam Jumat", "alias": ["pengajian rutin", "yasinan warga", "pengajian malam jumat"]},
        {"nama": "Kumpul Keluarga Besar", "alias": ["kumpul keluarga besar", "silaturahmi keluarga", "makan siang keluarga"]},
        {"nama": "Posyandu Balita RW 05", "alias": ["posyandu RW 05", "jadwal posyandu", "imunisasi posyandu"]},
    ],
}

LOCATIONS_BY_CATEGORY = {
    "kuliah_akademik": [
        "TULT 0708", "Gedung GKU Lt. 3 Ruang 305", "Lab Komputer IF-2", "Ruang Rapat Dekanat",
        "Zoom Meeting", "Google Meet", "Perpustakaan Open Library", "Auditorium Damar",
    ],
    "organisasi_kampus": [
        "Sekretariat HMIF", "TULT 0612", "Student Center Lt. 2", "Gazebo Fakultas Informatika",
        "Zoom Meeting", "Discord Server Panitia", "Aula Gedung Bangkit",
    ],
    "kerja_kantor": [
        "Meeting Room B Lt. 4", "Zoom Meeting", "Google Meet", "Microsoft Teams",
        "Ruang Konferensi Utama", "Co-working Space Dago", "Kantor Cabang Sudirman",
    ],
    "komunitas_seminar": [
        "Zoom Meeting", "YouTube Live", "Auditorium Telkom University", "Bandung Creative Hub",
        "Google Meet", "Ruang Seminar Gedung A",
    ],
    "nongkrong_sosial": [
        "Kafe Kopi Kenangan Bojongsoang", "Lapangan Futsal Progresif", "GOR Badminton Buah Batu",
        "Warkop Upnormal Cihampelas", "Restoran Ampera Soekarno Hatta", "Kantin Asrama Putra",
    ],
    "keluarga_rt": [
        "Balai Warga RT 03", "Masjid Al-Ikhlas Komplek", "Rumah Pak RT (Blok C4)",
        "Lapangan Voli RW 05", "Rumah Nenek di Antapani", "Pendopo Kelurahan",
    ],
}

PICS = [
    "Budi", "Bu Ratna", "Pak Hendra", "Kak Nisa", "Rizky", "Dina", "Pak RT",
    "Mba Tari", "Mas Fajar", "Aulia", "Bang Reza", "Teh Sinta", "Kevin",
    "Dimas", "Pak Agus", "Bu Dewi", "Panitia Acara", "Ketua Kelas",
]

NOTES_BY_CATEGORY = {
    "kuliah_akademik": ["bawa laptop", "wajib hadir", "open book", "jangan telat", "kumpulkan laporan sebelum mulai", "absen dibuka 15 menit", None, None],
    "organisasi_kampus": ["pakai PDH/jahim", "bawa laptop dan catatan progres", "wajib datang semua divisi", "konsumsi disediakan", "link menyusul di grup", None, None],
    "kerja_kantor": ["siapkan update progres masing-masing", "slide presentasi dikumpulkan H-1", "wajib on-cam", "agenda terlampir di email", None, None],
    "komunitas_seminar": ["gratis e-sertifikat", "kuota terbatas", "instal Python sebelumnya", "link Zoom dikirim 30 menit sebelum acara", None, None],
    "nongkrong_sosial": ["patungan 35rb per orang", "dresscode hitam/putih", "bawa raket sendiri", "jangan ngaret ya", "bayar di tempat", None, None],
    "keluarga_rt": ["bawa peralatan kebersihan", "iuran 20rb", "ajak anggota keluarga", "snack disediakan panitia", None, None],
}

# (raw_text_variants, normalized_date)
DATES = [
    (["besok", "bsk", "besok ya"], "Besok"),
    (["lusa"], "Lusa"),
    (["hari ini", "hr ini", "nanti"], "Hari ini"),
    (["Jumat ini", "jumat besok"], "Jumat ini"),
    (["Sabtu depan", "sabtu besok"], "Sabtu depan"),
    (["Minggu pagi", "hari Minggu"], "Minggu"),
    (["12 Desember 2026", "12/12/2026", "tgl 12 Des 2026"], "2026-12-12"),
    (["15 Desember 2026", "15/12/2026", "15 Des 2026"], "2026-12-15"),
    (["18 Desember 2026", "18-12-2026", "tgl 18 Des 2026"], "2026-12-18"),
    (["20 Desember 2026", "20/12/2026", "20 Des 2026"], "2026-12-20"),
    (["5 Januari 2027", "05/01/2027", "tgl 5 Jan 2027"], "2027-01-05"),
    (["10 Januari 2027", "10/01/2027", "10 Jan 2027"], "2027-01-10"),
    (["14 Februari 2027", "14/02/2027", "14 Feb 2027"], "2027-02-14"),
    (["Senin, 14 Desember", "Senin 14 Des"], "Senin, 14 Desember"),
    (["Rabu, 16 Desember", "Rabu 16 Des"], "Rabu, 16 Desember"),
    (["Kamis, 17 Desember", "Kamis 17 Des"], "Kamis, 17 Desember"),
    (["Sabtu, 19 Desember", "Sabtu 19 Des"], "Sabtu, 19 Desember"),
]

# (raw_start, norm_start, raw_end_or_None, norm_end_or_None)
TIMES_STANDARD = [
    ("08.00 WIB", "08:00", "10.00 WIB", "10:00"),
    ("09:00", "09:00", "11:00", "11:00"),
    ("09.30 WIB", "09:30", "11.30 WIB", "11:30"),
    ("10.00", "10:00", "12.00", "12:00"),
    ("13.00 WIB", "13:00", "15.00 WIB", "15:00"),
    ("13:30", "13:30", "15:30", "15:30"),
    ("14.00 WIB", "14:00", "16.00 WIB", "16:00"),
    ("15.30", "15:30", "17.00", "17:00"),
    ("16.30 WIB", "16:30", "18.00 WIB", "18:00"),
    ("19.00 WIB", "19:00", "21.00 WIB", "21:00"),
    ("19:30", "19:30", "21:00", "21:00"),
    ("20.00 WIB", "20:00", "22.00 WIB", "22:00"),
]

TIMES_LISAN = [
    ("jam 8 pagi", "08:00", "jam 10 pagi", "10:00"),
    ("jam 9 pagi", "09:00", None, None),
    ("setengah 10 pagi", "09:30", None, None),
    ("jam 1 siang", "13:00", "jam 3 sore", "15:00"),
    ("setengah 2 siang", "13:30", None, None),
    ("jam 2 siang", "14:00", "jam 4 sore", "16:00"),
    ("jam 3 sore", "15:00", "jam 5 sore", "17:00"),
    ("jam 4 sore", "16:00", None, None),
    ("setengah 5 sore", "16:30", "jam 6 sore", "18:00"),
    ("jam 7 malam", "19:00", "jam 9 malam", "21:00"),
    ("setengah 8 malam", "19:30", None, None),
    ("jam 8 malem", "20:00", "jam 10 malem", "22:00"),
]

NON_EVENT_CHATS = [
    "guys tugas matkul ML udah ada yg kelar blm?",
    "wkwkwk ngakak banget sih ini",
    "min link absennya kok error ya di aku?",
    "otw ya bentar lagi nyampe nih",
    "makasih banyak infonya kak!",
    "halo semuanya, ada yg punya catatan kuliah kemarin gak?",
    "izin bertanya pak, untuk format laporan pakai Times New Roman ya?",
    "siap laksanakan komandan!",
    "yg tadi nitip gorengan transfer ke gopay aku ya",
    "punten, ada yg lihat botol minum warna biru di lab?",
    "alhamdulillah nilai UTS udah keluar guys",
    "mantap banget presentasinya tadi!",
    "maaf baru bales, hp aku tadi lowbat",
    "boleh minta tolong share PPT materi pertemuan 7?",
    "aku izin gabisa ikut dulu ya, lagi kurang enak badan",
    "udah aku upload ke Google Drive ya file-nya",
    "semangat semuanya buat UAS minggu depan!",
    "btw wifi kampus lagi lemot gak sih hari ini?",
    "noted kak, terima kasih banyak",
    "ada yg mau bareng pulang ke arah buah batu?",
    "tolong cek email masing-masing ya sudah saya kirim revisinya",
    "kalian kelompok berapa aja nih?",
    "oke siap, ditunggu kabarnya ya",
    "maaf salah kirim grup hehe",
    "halo pak, nilai praktikum modul 4 belum muncul di iGracias",
    "barusan hujan deres banget di bojongsoang",
    "jangan lupa isi kuesioner evaluasi dosen ya teman-teman",
    "siapa yg kemarin pinjem charger type-c aku?",
    "keren banget hasilnya, lanjutkan guys!",
    "sama-sama, semoga lancar ya urusannya",
]


def build_event_record(rng: random.Random, kategori: str, style: str) -> dict:
    ev = rng.choice(EVENTS_BY_CATEGORY[kategori])
    alias = rng.choice(ev["alias"])
    nama_acara = ev["nama"]

    if style == "parsial_minimal":
        has_date = rng.random() < 0.75
        has_time = rng.random() < 0.65
        has_end = has_time and (rng.random() < 0.2)
        has_loc = rng.random() < 0.5
        has_pic = rng.random() < 0.2
        has_note = rng.random() < 0.25
    elif style == "broadcast_resmi":
        has_date = True
        has_time = True
        has_end = rng.random() < 0.8
        has_loc = True
        has_pic = rng.random() < 0.85
        has_note = rng.random() < 0.65
    else:
        has_date = rng.random() < 0.9
        has_time = rng.random() < 0.85
        has_end = has_time and (rng.random() < 0.45)
        has_loc = rng.random() < 0.8
        has_pic = rng.random() < 0.55
        has_note = rng.random() < 0.5

    if has_date:
        date_variants, date_norm = rng.choice(DATES)
        date_raw = rng.choice(date_variants)
    else:
        date_raw, date_norm = None, None

    if has_time:
        if style == "waktu_lisan":
            t_start_raw, t_start_norm, t_end_raw, t_end_norm = rng.choice(TIMES_LISAN)
            if not has_end or t_end_raw is None:
                t_end_raw, t_end_norm = None, None
        else:
            t_start_raw, t_start_norm, t_end_raw, t_end_norm = rng.choice(TIMES_STANDARD)
            if not has_end:
                t_end_raw, t_end_norm = None, None
    else:
        t_start_raw, t_start_norm, t_end_raw, t_end_norm = None, None, None, None

    lokasi = rng.choice(LOCATIONS_BY_CATEGORY[kategori]) if has_loc else None
    pic = rng.choice(PICS) if has_pic else None
    catatan = rng.choice(NOTES_BY_CATEGORY[kategori]) if has_note else None

    # Build time string
    if t_start_raw and t_end_raw:
        sep = rng.choice([" - ", " s.d. ", " sampai ", " s/d "])
        time_phrase = f"{t_start_raw}{sep}{t_end_raw}"
    elif t_start_raw:
        prefix = "" if t_start_raw.startswith(("jam ", "setengah ")) else rng.choice(["jam ", "pukul "])
        time_phrase = f"{prefix}{t_start_raw}"
    else:
        time_phrase = None

    # Render chat according to style
    if style == "broadcast_resmi":
        header = rng.choice([
            "Assalamualaikum Wr. Wb. Diinformasikan kepada seluruh peserta/anggota mengenai jadwal kegiatan berikut:",
            "[PENGUMUMAN] Mohon perhatian, berikut detail jadwal kegiatan:",
            "Halo teman-teman, mengingatkan agenda berikut ya:",
            "INFO KEGIATAN:",
        ])
        lines = [header, f"Acara: {nama_acara}"]
        if date_raw:
            lines.append(f"Hari/Tanggal: {date_raw}")
        if time_phrase:
            lines.append(f"Waktu: {time_phrase}")
        if lokasi:
            lines.append(f"Tempat: {lokasi}")
        if pic:
            lines.append(f"CP/PIC: {pic}")
        if catatan:
            lines.append(f"Catatan: {catatan}")
        chat = "\n".join(lines)

    elif style == "singkat_typo":
        greet = rng.choice(["guys ", "ges ", "temen2 ", "info ", "woy ", "all "])
        chunks = [f"{greet}ada {alias}"]
        if date_raw:
            chunks.append(date_raw.lower())
        if time_phrase:
            chunks.append(time_phrase.lower())
        if lokasi:
            chunks.append(rng.choice(["di ", "lok ", "tempat "]) + lokasi)
        if pic:
            chunks.append(rng.choice(["cp ", "hub ", "pic "]) + pic)
        if catatan:
            chunks.append(catatan.lower())
        chat = " ".join(chunks)

    elif style == "pengumuman_dosen":
        greet = rng.choice(["Selamat pagi mahasiswa,", "Selamat siang semuanya,", "Perhatian untuk seluruh kelas,", "Assalamualaikum, diinfokan"])
        parts = [f"{greet} jadwal {alias} dilaksanakan"]
        if date_raw:
            parts.append(f"pada {date_raw}")
        if time_phrase:
            parts.append(time_phrase)
        if lokasi:
            parts.append(f"di {lokasi}")
        sentence = " ".join(parts) + "."
        extras = []
        if pic:
            extras.append(f"Koordinasi dapat menghubungi {pic}.")
        if catatan:
            extras.append(f"Harap diperhatikan: {catatan}.")
        chat = " ".join([sentence] + extras)

    elif style == "parsial_minimal":
        lead = rng.choice(["Guys jangan lupa ", "Reminder ", "Info ", "Nanti ada "])
        parts = [f"{lead}{alias}"]
        if date_raw:
            parts.append(date_raw)
        if time_phrase:
            parts.append(time_phrase)
        if lokasi:
            parts.append(f"di {lokasi}")
        if pic:
            parts.append(f"CP {pic}")
        if catatan:
            parts.append(f"({catatan})")
        chat = " ".join(parts)

    else:
        # santai_grup & waktu_lisan
        greet = rng.choice(["Guys,", "Halo semuanya,", "Teman-teman,", "Info dong guys,", "Eh gaes,", "Halo rek,", "All,"])
        verb = rng.choice(["kita ada", "jangan lupa ada", "jadi ya", "nanti ada", "yuk ikut"])
        parts = [f"{greet} {verb} {alias}"]
        if date_raw:
            parts.append(date_raw)
        if time_phrase:
            parts.append(time_phrase)
        if lokasi:
            parts.append(f"di {lokasi}")
        main_sent = " ".join(parts) + "."
        extras = []
        if catatan:
            extras.append(f"Oh iya, {catatan} ya.")
        if pic:
            extras.append(rng.choice([f"Kalau ada yg ditanyain bisa chat {pic}.", f"CP: {pic}.", f"Konfirmasi kehadiran ke {pic} ya."]))
        chat = " ".join([main_sent] + extras)

    target = {
        "is_event": True,
        "nama_acara": nama_acara,
        "tanggal": date_norm,
        "waktu_mulai": t_start_norm,
        "waktu_selesai": t_end_norm,
        "lokasi": lokasi,
        "pic": pic,
        "catatan": catatan,
    }

    return {
        "input": chat.strip(),
        "output": target,
        "metadata": {
            "kategori": kategori,
            "gaya_chat": style,
        },
    }


def generate_dataset(total_events: int = 330) -> list[dict]:
    rng = random.Random(SEED)
    categories = list(EVENTS_BY_CATEGORY.keys())
    styles = [
        "santai_grup",
        "singkat_typo",
        "broadcast_resmi",
        "pengumuman_dosen",
        "parsial_minimal",
        "waktu_lisan",
    ]
    style_weights = [24, 20, 18, 12, 12, 14]

    records = []
    seen = set()

    attempts = 0
    while len(records) < total_events and attempts < total_events * 10:
        attempts += 1
        kategori = categories[len(records) % len(categories)]
        style = rng.choices(styles, weights=style_weights, k=1)[0]
        rec = build_event_record(rng, kategori, style)
        norm_in = rec["input"].lower()
        if norm_in not in seen:
            seen.add(norm_in)
            records.append(rec)

    for chat in NON_EVENT_CHATS:
        norm_in = chat.strip().lower()
        if norm_in not in seen:
            seen.add(norm_in)
            records.append({
                "input": chat.strip(),
                "output": {
                    "is_event": False,
                    "nama_acara": None,
                    "tanggal": None,
                    "waktu_mulai": None,
                    "waktu_selesai": None,
                    "lokasi": None,
                    "pic": None,
                    "catatan": None,
                },
                "metadata": {
                    "kategori": "non_event",
                    "gaya_chat": "bukan_event",
                },
            })

    rng.shuffle(records)
    return records


def main():
    base_dir = Path(__file__).resolve().parent.parent
    out_path = base_dir / "data" / "raw" / "calendar_events_raw.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    records = generate_dataset(total_events=330)

    with out_path.open("w", encoding="utf-8") as f:
        for idx, rec in enumerate(records, start=1):
            rec_with_id = {"id": f"EVT-{idx:04d}", **rec}
            f.write(json.dumps(rec_with_id, ensure_ascii=False) + "\n")

    print(f"[OK] Berhasil generate {len(records)} data mentah -> {out_path}")


if __name__ == "__main__":
    main()
