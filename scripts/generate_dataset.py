"""
Generator Dataset Mentah: Parser Chat Orderan UMKM Indonesia ke JSON Terstruktur.

Tugas Anggota 1 (Data Engineer) - Pola A
Menghasilkan ~360 baris data unik dan beragam dalam format JSONL mentah
beserta metadata (kategori, gaya_chat, jumlah_item) untuk kebutuhan EDA & validasi
oleh Anggota 4 serta formatting ke ChatML untuk Anggota 2.
"""

import json
import os
import random
from pathlib import Path

SEED = 42

# ==============================================================================
# MASTER DATA UMKM INDONESIA
# ==============================================================================

CATALOG = {
    "fashion": [
        {
            "nama": "Kaos Polos Cotton Combed",
            "alias": ["kaos polos", "kaos combed", "baju polos", "kaos"],
            "varian": ["Hitam, M", "Hitam, L", "Hitam, XL", "Putih, M", "Putih, L", "Navy, XL", "Sage, L", "Maroon, M", "Abu Misty, L"],
            "catatan": ["jangan salah ukuran ya", "bahan yg 30s", "bahan 24s ya min", None, None, None],
        },
        {
            "nama": "Hoodie Fleece Oversize",
            "alias": ["hoodie", "hoodie oversize", "jaket hoodie", "sweater hoodie"],
            "varian": ["Hitam, XL", "Abu Tua, L", "Cream, M", "Navy, XL", "Coksu, L", "Hijau Botol, L"],
            "catatan": ["yg resleting ya", "tanpa resleting", "packing rapi buat kado", None, None],
        },
        {
            "nama": "Celana Chino Panjang",
            "alias": ["celana chino", "chino panjang", "celana chinos", "chinos"],
            "varian": ["Khaki, 30", "Hitam, 32", "Abu, 31", "Mocca, 30", "Navy, 34", "Cream, 29"],
            "catatan": ["cutting slimfit", "cutting reguler", None, None, None],
        },
        {
            "nama": "Gamis Crinkle Airflow",
            "alias": ["gamis crinkle", "gamis", "gamis airflow", "dress gamis"],
            "varian": ["Sage, L", "Mocca, M", "Hitam, XL", "Dusty Pink, M", "Denim, L", "Terracotta, XL"],
            "catatan": ["busui friendly ya", "yg panjang 140cm", None, None, None],
        },
        {
            "nama": "Jilbab Pashmina Ceruty",
            "alias": ["pashmina", "jilbab pashmina", "hijab pashmina", "kerudung pashmina"],
            "varian": ["Hitam", "Milo", "Broken White", "Dusty Pink", "Taupe", "Sage", "Navy"],
            "catatan": ["tepi jahit rapi", "yg panjang 180cm", None, None, None],
        },
        {
            "nama": "Kemeja Flanel Kotak",
            "alias": ["kemeja flanel", "flanel", "baju flanel", "kemeja kotak"],
            "varian": ["Merah Hitam, L", "Biru Navy, XL", "Hijau Hitam, M", "Abu Putih, L"],
            "catatan": ["lengan panjang", None, None, None],
        },
        {
            "nama": "Totebag Kanvas Resleting",
            "alias": ["totebag", "totebag kanvas", "tas totebag"],
            "varian": ["Broken White", "Hitam", "Cream", "Army"],
            "catatan": ["pakai resleting ya", None, None, None],
        },
        {
            "nama": "Topi Baseball Polos",
            "alias": ["topi baseball", "topi polos", "topi"],
            "varian": ["Hitam", "Navy", "Cream", "Army", "Maroon"],
            "catatan": ["pengait besi", None, None, None],
        },
        {
            "nama": "Rok Plisket Premium",
            "alias": ["rok plisket", "plisket", "rok"],
            "varian": ["Hitam", "Milo", "Coksu", "Abu Muda", "Putih"],
            "catatan": ["yg bahan tebel ga nerawang", None, None, None],
        },
        {
            "nama": "Sandal Selop Karet",
            "alias": ["sandal selop", "sendal selop", "sandal"],
            "varian": ["Hitam, 40", "Hitam, 42", "Cream, 38", "Putih, 39", "Coklat, 41"],
            "catatan": ["pastikan size sesuai ya", None, None, None],
        },
    ],
    "kuliner": [
        {
            "nama": "Ayam Geprek Sambal Bawang",
            "alias": ["ayam geprek", "geprek", "paket ayam geprek"],
            "varian": ["Level 1", "Level 2", "Level 3", "Level 5", "Original", "Keju Mozzarella"],
            "catatan": ["sambel dipisah", "minta dada ya", "minta paha atas", "tanpa timun", "nasi setengah", None, None],
        },
        {
            "nama": "Es Kopi Susu Gula Aren",
            "alias": ["es kopi susu", "kopi susu gula aren", "kopsus aren", "es kopsus"],
            "varian": ["Regular", "Large", "Botol 500ml", "Botol 1L"],
            "catatan": ["less sugar", "less ice", "es dipisah", "normal sugar", "oatmilk", None, None],
        },
        {
            "nama": "Bakso Urat Komplit",
            "alias": ["bakso urat", "baso urat", "bakso komplit"],
            "varian": ["Pedas", "Original", "Jumbo"],
            "catatan": ["kuah dipisah", "tanpa mie kuning", "banyakin seledri", "tanpa bawang goreng", None, None],
        },
        {
            "nama": "Seblak Ceker Komplit",
            "alias": ["seblak ceker", "seblak komplit", "seblak"],
            "varian": ["Level 1", "Level 3", "Level 5", "Sedang"],
            "catatan": ["kuah agak banyak", "tanpa kencur terlalu kuat", "extra kerupuk", None, None],
        },
        {
            "nama": "Nasi Goreng Kampung",
            "alias": ["nasgor kampung", "nasi goreng", "nasgor"],
            "varian": ["Pedas", "Sedang", "Tidak Pedas", "Telur Dadar", "Telur Ceplok"],
            "catatan": ["tanpa acar", "telur setengah matang", "gak pake kecap banyak", None, None],
        },
        {
            "nama": "Dimsum Ayam Udang",
            "alias": ["dimsum ayam", "dimsum", "dimsum mentai"],
            "varian": ["Isi 4", "Isi 8", "Isi 10", "Mentai Isi 6"],
            "catatan": ["saos chili oil banyakin", "minta mayones dipisah", None, None],
        },
        {
            "nama": "Matcha Latte",
            "alias": ["matcha latte", "es matcha", "matcha"],
            "varian": ["Iced Regular", "Iced Large", "Hot"],
            "catatan": ["less sugar", "less ice", "extra matcha", None, None],
        },
        {
            "nama": "Sate Taichan",
            "alias": ["sate taichan", "taichan"],
            "varian": ["Full Daging", "Campur Kulit", "Full Kulit"],
            "catatan": ["sambel dipisah", "tambah lontong", "jeruk nipis extra", None, None],
        },
        {
            "nama": "Martabak Manis",
            "alias": ["martabak manis", "terang bulan", "martabak"],
            "varian": ["Coklat Keju", "Kacang Coklat", "Keju Susu", "Pandan Keju"],
            "catatan": ["potong kecil2", "mentega jangan terlalu banyak", "susu kental manis normal", None, None],
        },
    ],
    "frozen_food": [
        {
            "nama": "Risol Mayo Frozen",
            "alias": ["risol mayo", "risoles mayo", "risol mayo frozen"],
            "varian": ["Isi 5", "Isi 10", "Smoked Beef Isi 6", "Pedas Isi 5"],
            "catatan": ["yg masih beku ya", "packing ice gel", None, None, None],
        },
        {
            "nama": "Baso Aci Tulang Rangu",
            "alias": ["baso aci", "boci tulang rangu", "boci", "bakso aci"],
            "varian": ["Original", "Pedas Jeletot", "Geprek"],
            "catatan": ["pilus jangan sampai lupa", None, None, None],
        },
        {
            "nama": "Cireng Rujak Frozen",
            "alias": ["cireng rujak", "cireng bumbu rujak", "cireng frozen"],
            "varian": ["Isi 10", "Isi 20", "Keju Isi 10"],
            "catatan": ["bumbu rujak pedes", None, None, None],
        },
        {
            "nama": "Pempek Kapal Selam Frozen",
            "alias": ["pempek kapal selam", "pempek frozen", "pempek"],
            "varian": ["Paket Kecil Isi 5", "Paket Besar Isi 3", "Mix Isi 10"],
            "catatan": ["cuko yg pedes ya", "cuko dipisah botol", None, None],
        },
        {
            "nama": "Kebab Mini Frozen",
            "alias": ["kebab mini", "kebab frozen", "kebab"],
            "varian": ["Original Isi 10", "Pedas Isi 10", "Keju Isi 10"],
            "catatan": ["tanpa sayur", None, None, None],
        },
        {
            "nama": "Cimol Bojot",
            "alias": ["cimol bojot", "cimol", "cimol bawang"],
            "varian": ["Original", "Pedas", "Extra Daun Jeruk"],
            "catatan": ["bumbu dipisah ya min", None, None, None],
        },
        {
            "nama": "Corndog Mozzarella Frozen",
            "alias": ["corndog moza", "corndog mozzarella", "corndog"],
            "varian": ["Full Moza", "Sosis Moza", "Coklat"],
            "catatan": ["minta saos tomat sama mayo", None, None, None],
        },
    ],
    "skincare": [
        {
            "nama": "Sunscreen Gel SPF 50",
            "alias": ["sunscreen gel", "sunscreen spf 50", "sunscreen", "ss spf 50"],
            "varian": ["30ml", "50ml"],
            "catatan": ["yg exp masih lama ya", "bubble wrap tebel", None, None],
        },
        {
            "nama": "Serum Niacinamide 10%",
            "alias": ["serum niacinamide", "niacinamide", "serum niac"],
            "varian": ["20ml", "30ml"],
            "catatan": ["pastikan segel utuh", None, None, None],
        },
        {
            "nama": "Moisturizer Ceramide",
            "alias": ["moisturizer ceramide", "moist ceramide", "pelembab ceramide"],
            "varian": ["30g", "50g", "Refill 50g"],
            "catatan": ["packing aman jgn bocor", None, None, None],
        },
        {
            "nama": "Facial Wash Gentle",
            "alias": ["facial wash", "sabun muka gentle", "fw gentle"],
            "varian": ["100ml", "150ml", "Travel 50ml"],
            "catatan": ["yg low pH", None, None, None],
        },
        {
            "nama": "Lip Tint Glossy",
            "alias": ["lip tint", "liptint glossy", "liptint"],
            "varian": ["01 Berry", "02 Peach", "03 Terracotta", "04 Mauve", "05 Brick Red"],
            "catatan": ["jangan ketuker shade ya", None, None, None],
        },
        {
            "nama": "Micellar Water",
            "alias": ["micellar water", "micellar", "pembersih makeup"],
            "varian": ["Pink 125ml", "Biru 125ml", "Pink 400ml"],
            "catatan": ["tutup dilakban biar ga tumpah", None, None, None],
        },
        {
            "nama": "Parfum Eau De Parfum",
            "alias": ["parfum edp", "parfum", "minyak wangi"],
            "varian": ["Vanilla 30ml", "Baccarat 30ml", "Fresh Cotton 50ml", "Woody 50ml"],
            "catatan": ["packing ekstra bubble wrap", None, None, None],
        },
    ],
    "aksesoris_gadget": [
        {
            "nama": "Kabel Data Type-C Fast Charging",
            "alias": ["kabel type c", "kabel data type-c", "kabel charger type c", "kabel fast charging"],
            "varian": ["1 Meter", "2 Meter", "Hitam 1m", "Putih 2m"],
            "catatan": ["yg support 65W ya", "pastikan dites dulu", None, None],
        },
        {
            "nama": "Case HP Silikon",
            "alias": ["case hp", "casing hp", "softcase"],
            "varian": ["iPhone 13 Hitam", "iPhone 14 Clear", "Samsung A54 Navy", "Redmi Note 12 Hitam", "iPhone 11 Lilac"],
            "catatan": ["yg ada pelindung kamera", None, None, None],
        },
        {
            "nama": "Tempered Glass Anti Spy",
            "alias": ["tempered glass", "tg anti spy", "anti gores privacy"],
            "varian": ["iPhone 13", "iPhone 15", "Samsung S23", "Redmi Note 13", "Poco X6"],
            "catatan": ["packing dus biar ga pecah", None, None, None],
        },
        {
            "nama": "Earphone TWS Bluetooth",
            "alias": ["tws", "earphone tws", "headset bluetooth"],
            "varian": ["Putih", "Hitam", "Biru Muda"],
            "catatan": ["cek nyala kiri kanan sebelum kirim", None, None, None],
        },
        {
            "nama": "Powerbank 10000mAh",
            "alias": ["powerbank", "pb 10000mah", "power bank"],
            "varian": ["Hitam", "Putih", "Hijau Pastel"],
            "catatan": ["yg udah ada kabel built-in", None, None, None],
        },
        {
            "nama": "Stand HP Lipat Meja",
            "alias": ["stand hp", "holder hp meja", "dudukan hp"],
            "varian": ["Hitam", "Putih", "Pink"],
            "catatan": ["yg kokoh buat tablet jg", None, None, None],
        },
    ],
    "kue_hampers": [
        {
            "nama": "Brownies Panggang Fudgy",
            "alias": ["brownies panggang", "brownies fudgy", "brownies"],
            "varian": ["20x10 Almond", "20x20 Mix Topping", "20x10 Keju", "20x20 Choco Chip"],
            "catatan": ["potong jadi 18 kotak", "tambah kartu ucapan ultah", "tulisan Happy Birthday di atasnya", None, None],
        },
        {
            "nama": "Nastar Wisman",
            "alias": ["nastar wisman", "nastar", "kue nastar"],
            "varian": ["Toples 250g", "Toples 500g", "Jar 600ml"],
            "catatan": ["packing bubble wrap tebal jgn hancur", None, None, None],
        },
        {
            "nama": "Kastengel Keju Edam",
            "alias": ["kastengel", "kastengel keju", "kue keju"],
            "varian": ["Toples 250g", "Toples 500g"],
            "catatan": ["yg fresh baru matang", None, None, None],
        },
        {
            "nama": "Bolu Gulung Pandan",
            "alias": ["bolu gulung pandan", "bolu gulung", "bolgul pandan"],
            "varian": ["Isi Keju", "Isi Krim Mocca", "Isi Coklat"],
            "catatan": ["kirim pagi ya", None, None, None],
        },
        {
            "nama": "Donat Kentang",
            "alias": ["donat kentang", "donat", "donat kampung"],
            "varian": ["Isi 6 Mix", "Isi 12 Gula Halus", "Isi 6 Meses Keju"],
            "catatan": ["gula halus dipisah", None, None, None],
        },
        {
            "nama": "Hampers Kue Kering",
            "alias": ["hampers kue", "hampers lebaran", "paket hampers"],
            "varian": ["Isi 2 Toples", "Isi 3 Toples", "Isi 4 Toples"],
            "catatan": ["tulis kartu ucapan Dari Keluarga Budi", "pita warna hijau", None, None],
        },
    ],
}

NAMES = [
    "Rina", "Budi Santoso", "Siti Nurhaliza", "Dimas Pratama", "Aulia Putri",
    "Fajar Nugroho", "Nadia Kusuma", "Rizky Ramadhan", "Dewi Lestari", "Hendra Wijaya",
    "Putri Ayu", "Reza Mahendra", "Intan Permata", "Bagas Saputra", "Tari Wulandari",
    "Yusuf Hakim", "Anisa Rahma", "Galih Setiawan", "Lina Marlina", "Arif Hidayat",
    "Maya Sari", "Ilham Kurniawan", "Nabila Zahra", "Kevin Tanuwijaya", "Salsaabila",
    "Taufik Ismail", "Vina Oktaviani", "Dandi Permana", "Melati Puspa", "Raka Aditya",
    "Citra Kirana", "Eko Prasetyo", "Wulan Guritno", "Bayu Segara", "fitri handayani",
    "Agung Laksono", "Shinta Dewi", "Farhan Akbar", "Tiara Andini", "Iqbal Maulana",
]

ADDRESSES = [
    "Jl. Melati No. 5, Coblong, Bandung",
    "Jl. Telekomunikasi No. 1, Bojongsoang, Kab. Bandung",
    "Perum Buah Batu Regency Blok C4 No. 12, Bandung",
    "Kost Putri Mawar, Jl. Sukabirus No. 23, Dayeuhkolot, Bandung",
    "Jl. Sudirman No. 45, Jakarta Selatan",
    "Apartemen Kalibata City Tower Damar Lt. 8, Jakarta Selatan",
    "Jl. Margonda Raya No. 108, Depok",
    "Komplek Bintaro Jaya Sektor 7 Blok B2, Tangerang Selatan",
    "Jl. Ahmad Yani No. 88, Bekasi Barat",
    "Jl. Pajajaran No. 17, Bogor Tengah",
    "Jl. Malioboro No. 32, Yogyakarta",
    "Jl. Kaliurang KM 7, Sleman, DIY",
    "Jl. Pemuda No. 54, Semarang Tengah",
    "Jl. Darmo Permai Selatan No. 19, Surabaya",
    "Perum Graha Famili Blok F10, Surabaya Barat",
    "Jl. Soekarno Hatta No. 77, Malang",
    "Jl. Diponegoro No. 14, Denpasar, Bali",
    "Jl. Pettarani No. 21, Makassar",
    "Jl. Gatot Subroto No. 66, Medan",
    "Jl. Merdeka No. 12, RT 03/RW 05, Cimahi",
    "Gg. Hj. Umar No. 9, Sukapura, Bandung",
    "Jl. Antapani Lama No. 41, Bandung",
    "Jl. Dago Asri II No. 8, Bandung",
    "Perum Citra Indah Blok M5 No. 3, Jonggol, Bogor",
    "Jl. Raya Darmo No. 102, Surabaya",
    "Kost Putra Jaya Jl. Pogung Baru No. 15, Sleman",
    "Jl. Veteran No. 28, Solo",
    "Jl. Slamet Riyadi No. 90, Surakarta",
    "Jl. Teuku Umar No. 11, Bandar Lampung",
    "Jl. Jend. Sudirman No. 50, Palembang",
]

COURIERS = [
    ("JNE", ["jne", "JNE", "jne reg", "JNE YES", "jne reguler"]),
    ("J&T", ["jnt", "J&T", "j&t", "JNT Express"]),
    ("SiCepat", ["sicepat", "SiCepat", "si cepat", "sicepat halu"]),
    ("AnterAja", ["anteraja", "AnterAja", "anter aja"]),
    ("GoSend", ["gosend", "gosen", "GoSend", "gojek", "gosend sameday", "gosend instant"]),
    ("GrabExpress", ["grab", "grabexpress", "grab express", "grab sameday"]),
    ("SPX", ["spx", "SPX", "shopee express"]),
    ("Pos Indonesia", ["pos", "pos indonesia", "kantor pos"]),
    ("Pickup", ["ambil sendiri", "pickup", "pick up", "ambil di toko"]),
]

PAYMENTS = [
    ("COD", ["cod", "COD", "bayar di tempat", "bayar ditempat", "cash on delivery"]),
    ("Transfer", ["tf", "trf", "transfer", "tf bca", "transfer bri", "tf mandiri", "transfer bank"]),
    ("QRIS", ["qris", "QRIS", "scan qris", "bayar qris"]),
    ("E-Wallet", ["gopay", "ovo", "dana", "shopeepay", "bayar pake dana", "pake gopay", "tf ovo"]),
]

GENERAL_NOTES = [
    "kirim sore ya min",
    "tolong dikirim hari ini",
    "packing bubble wrap tebal",
    "jangan lupa struknya",
    "kalau kosong kabarin dulu ya",
    "titip di satpam kalau ga ada orang",
    "telepon dulu sebelum kurir sampai",
    "buat kado, harga jangan dicantumin",
    "kirim besok pagi jam 9",
    "minta free ongkir kalau bisa hehe",
    "pastikan barang dicek dulu sebelum kirim",
    "alamat patokannya depan masjid",
]

GREETINGS_SANTAI = [
    "Halo min,", "Halo kak,", "Min,", "Kak,", "Permisi kak,", "P min,",
    "Assalamualaikum kak,", "Siang min,", "Pagi kak,", "Malam min,",
    "Halo gan,", "Sis,", "Bang,", "Teh,", "Mas,",
]

GREETINGS_FORMAL = [
    "Selamat pagi admin,", "Selamat siang admin,", "Selamat sore admin,",
    "Halo admin,", "Permisi admin,", "Assalamualaikum warahmatullahi wabarakatuh,",
]

QTY_WORDS = [
    (1, ["1", "satu", "sebiji", "sebungkus", "1 pcs", "1 buah"]),
    (2, ["2", "dua", "2 pcs", "2 buah", "2 biji"]),
    (3, ["3", "tiga", "3 pcs", "3 buah"]),
    (4, ["4", "empat", "4 pcs"]),
    (5, ["5", "lima", "5 pcs"]),
    (6, ["6", "enam", "setengah lusin", "6 pcs"]),
    (12, ["12", "selusin", "1 lusin"]),
]

NON_ORDER_CHATS = [
    "min kaos polos hitam size L masih ready gak?",
    "kak ini buka sampe jam berapa ya?",
    "halo admin, ongkir ke surabaya kira-kira berapa ya?",
    "permisi min, resi pesanan saya kemarin kok belum update ya?",
    "kak brownies panggang tahan berapa hari di suhu ruang?",
    "min bisa COD gak ke daerah bekasi?",
    "halo kak, bedanya bahan 24s sama 30s apa ya?",
    "p min",
    "assalamualaikum kak, mau tanya dulu boleh?",
    "harga grosir minimal beli berapa pcs ya min?",
    "kak, gamis crinkle warna sage ada yg ukuran XXL gak?",
    "min toko offline-nya di bandung sebelah mana ya?",
    "terima kasih kak paketnya sudah sampai dengan aman!",
    "halo min, kalau pesan hari ini dikirim kapan?",
    "kak lip tint shade 03 cocok buat kulit sawo matang gak?",
    "min maaf mau cancel pesanan yg tadi bisa?",
    "kak ada promo gratis ongkir hari ini gak?",
    "halo sis, risol mayo isi 10 harganya berapa?",
    "min kabel type-c ini bisa buat samsung a54 gak?",
    "kak tolong cek dm instagram ya saya udah kirim bukti transfer",
    "permisi, produk sunscreen ini sudah BPOM belum?",
    "min bakso aci pedes banget gak level standarnya?",
    "kak pashmina broken white nerawang gak bahannya?",
    "halo, apakah menerima reseller atau dropship?",
    "min barang saya salah kirim warna nih, gimana retur-nya?",
    "kak donat kentang bisa request tanpa topping gula?",
    "siang min, kalau ambil langsung ke toko bisa jam berapa?",
    "kak powerbank 10000mah garansinya berapa bulan?",
    "halo admin, nastar wisman ready stock atau PO dulu ya?",
    "min minta pricelist hampers lebaran dong",
]


def random_phone(rng: random.Random) -> tuple[str, str]:
    """Return (raw_text_phone, clean_phone)."""
    prefixes = ["0812", "0813", "0821", "0822", "0852", "0856", "0857", "0877", "0878", "0896", "0819"]
    prefix = rng.choice(prefixes)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    clean = prefix + rest
    style = rng.choice(["plain", "dash", "space", "plus62"])
    if style == "plain":
        return clean, clean
    elif style == "dash":
        return f"{clean[:4]}-{clean[4:8]}-{clean[8:]}", clean
    elif style == "space":
        return f"{clean[:4]} {clean[4:8]} {clean[8:]}", clean
    else:
        return f"+62{clean[1:]}", clean


def sample_items(rng: random.Random, kategori: str, count: int, use_words: bool = False):
    """Sample distinct products from a category (or mixed)."""
    pool = list(CATALOG[kategori])
    # Sometimes mix with another category for realistic multi-item orders
    if count > 1 and rng.random() < 0.15:
        other_kat = rng.choice(list(CATALOG.keys()))
        pool = pool + list(CATALOG[other_kat])

    chosen = rng.sample(pool, k=min(count, len(pool)))
    items_json = []
    items_text_parts = []

    for prod in chosen:
        alias = rng.choice(prod["alias"])
        varian = rng.choice(prod["varian"]) if rng.random() < 0.85 else None
        catatan = rng.choice(prod["catatan"]) if rng.random() < 0.4 else None

        if use_words:
            qty_val, word_opts = rng.choice(QTY_WORDS)
            qty_str = rng.choice(word_opts)
        else:
            qty_val = rng.choices([1, 2, 3, 4, 5, 6], weights=[40, 30, 15, 7, 5, 3])[0]
            qty_str = str(qty_val)

        items_json.append({
            "nama_produk": prod["nama"],
            "varian": varian,
            "qty": qty_val,
            "catatan": catatan,
        })

        # Build natural item phrase
        phrase_style = rng.choice(["qty_after", "qty_before", "x_notation"])
        var_text = f" {varian}" if varian else ""
        note_text = f" ({catatan})" if catatan else ""

        if phrase_style == "qty_before":
            part = f"{qty_str} {alias}{var_text}{note_text}"
        elif phrase_style == "x_notation" and qty_str.isdigit():
            part = f"{alias}{var_text} x{qty_str}{note_text}"
        else:
            qty_suffix = f"{qty_str} pcs" if qty_str.isdigit() else qty_str
            part = f"{alias}{var_text} ({qty_suffix}){note_text}" if (varian and any(c.isdigit() for c in varian)) else f"{alias}{var_text} {qty_suffix}{note_text}"

        items_text_parts.append(part)

    return items_json, items_text_parts


def join_items_text(parts: list[str], rng: random.Random) -> str:
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        sep = rng.choice([" sama ", " sm ", " dan ", ", ", " + "])
        return sep.join(parts)
    sep = rng.choice([", ", " + "])
    last_sep = rng.choice([", sama ", ", dan ", " sm "])
    return sep.join(parts[:-1]) + last_sep + parts[-1]


def build_chat(rng: random.Random, kategori: str, style: str) -> dict:
    # Determine number of items
    if style == "multi_item_kompleks":
        n_items = rng.choice([2, 3, 4])
    elif style == "parsial_minimal":
        n_items = rng.choices([1, 2], weights=[75, 25])[0]
    else:
        n_items = rng.choices([1, 2, 3], weights=[50, 35, 15])[0]

    use_words = style == "angka_kata"
    items_json, items_parts = sample_items(rng, kategori, n_items, use_words=use_words)
    items_text = join_items_text(items_parts, rng)

    # Decide which optional fields are present based on style
    if style == "parsial_minimal":
        has_name = rng.random() < 0.25
        has_phone = rng.random() < 0.15
        has_addr = rng.random() < 0.35
        has_courier = rng.random() < 0.25
        has_payment = rng.random() < 0.45
        has_gen_note = rng.random() < 0.15
    elif style == "form_wa":
        has_name = True
        has_phone = rng.random() < 0.9
        has_addr = True
        has_courier = rng.random() < 0.85
        has_payment = rng.random() < 0.85
        has_gen_note = rng.random() < 0.4
    else:
        has_name = rng.random() < 0.7
        has_phone = rng.random() < 0.55
        has_addr = rng.random() < 0.85
        has_courier = rng.random() < 0.7
        has_payment = rng.random() < 0.8
        has_gen_note = rng.random() < 0.35

    nama = rng.choice(NAMES) if has_name else None
    phone_raw, phone_clean = random_phone(rng) if has_phone else (None, None)
    alamat = rng.choice(ADDRESSES) if has_addr else None
    if has_courier:
        kurir_std, kurir_aliases = rng.choice(COURIERS)
        kurir_raw = rng.choice(kurir_aliases)
    else:
        kurir_std, kurir_raw = None, None
    if has_payment:
        pay_std, pay_aliases = rng.choice(PAYMENTS)
        pay_raw = rng.choice(pay_aliases)
    else:
        pay_std, pay_raw = None, None
    catatan_umum = rng.choice(GENERAL_NOTES) if has_gen_note else None

    # Render chat text according to style
    if style == "singkat_typo":
        prefix = rng.choice(["min psn ", "kak order ", "mau psn ", "psn ", "min mau ", "order "])
        chunks = [f"{prefix}{items_text}"]
        if alamat:
            chunks.append(rng.choice(["krm ke ", "kirim ", "almt "]) + alamat.lower())
        if kurir_raw:
            chunks.append(rng.choice(["pake ", "via ", "ekspedisi "]) + kurir_raw.lower())
        if pay_raw:
            chunks.append(rng.choice(["byr ", "bayar ", ""]) + pay_raw.lower())
        if nama:
            chunks.append(rng.choice(["an ", "a/n ", "nama "]) + nama.lower())
        if phone_raw:
            chunks.append(rng.choice(["hp ", "wa ", ""]) + phone_raw)
        if catatan_umum:
            chunks.append(catatan_umum.lower())
        chat = " ".join(chunks)

    elif style == "form_wa":
        lines = [rng.choice(["Halo min mau order:", "Form Order:", "Kak ini format orderan saya ya", "Order kak:"])]
        if nama:
            lines.append(f"Nama: {nama}")
        if phone_raw:
            lines.append(f"No HP/WA: {phone_raw}")
        lines.append("Pesanan: " + ", ".join(items_parts))
        if alamat:
            lines.append(f"Alamat: {alamat}")
        if kurir_raw:
            lines.append(f"Kurir: {kurir_raw}")
        if pay_raw:
            lines.append(f"Pembayaran: {pay_raw}")
        if catatan_umum:
            lines.append(f"Catatan: {catatan_umum}")
        chat = "\n".join(lines)

    elif style == "sopan_formal":
        greet = rng.choice(GREETINGS_FORMAL)
        verb = rng.choice(["saya ingin memesan", "saya mau order", "mohon diproses pesanan"])
        sentences = [f"{greet} {verb} {items_text}."]
        if alamat and kurir_raw:
            sentences.append(f"Mohon dikirim ke {alamat} menggunakan {kurir_raw}.")
        elif alamat:
            sentences.append(f"Alamat pengiriman di {alamat}.")
        elif kurir_raw:
            sentences.append(f"Pengiriman melalui {kurir_raw}.")
        if pay_raw:
            sentences.append(f"Untuk pembayaran via {pay_raw}.")
        if nama and phone_raw:
            sentences.append(f"Atas nama {nama}, nomor WhatsApp {phone_raw}.")
        elif nama:
            sentences.append(f"Atas nama {nama}.")
        elif phone_raw:
            sentences.append(f"Nomor yang bisa dihubungi {phone_raw}.")
        if catatan_umum:
            sentences.append(f"Tambahan catatan: {catatan_umum}.")
        chat = " ".join(sentences)

    elif style == "parsial_minimal":
        greet = rng.choice(["Min ", "Kak ", "", "Halo kak, "])
        verb = rng.choice(["mau pesan ", "order ", "beli ", "psn "])
        parts = [f"{greet}{verb}{items_text}"]
        if alamat:
            parts.append(f"kirim ke {alamat}")
        if kurir_raw:
            parts.append(f"via {kurir_raw}")
        if pay_raw:
            parts.append(f"bayar {pay_raw}")
        if nama:
            parts.append(f"an {nama}")
        if phone_raw:
            parts.append(f"wa {phone_raw}")
        if catatan_umum:
            parts.append(catatan_umum)
        chat = ", ".join(parts)

    else:
        # santai_wa, multi_item_kompleks, angka_kata
        greet = rng.choice(GREETINGS_SANTAI)
        verb = rng.choice(["mau order", "mau pesan", "pesan dong", "order", "aku mau beli"])
        tail = rng.choice([" ya.", " dong.", "."])
        parts = [f"{greet} {verb} {items_text}{tail}"]
        if alamat and kurir_raw:
            parts.append(f"Kirim ke {alamat} pake {kurir_raw}.")
        elif alamat:
            parts.append(f"Alamatnya di {alamat}.")
        elif kurir_raw:
            parts.append(f"Pake {kurir_raw} ya.")
        if pay_raw:
            parts.append(rng.choice([f"Bayarnya {pay_raw} ya.", f"Pembayaran {pay_raw}.", f"Nanti aku {pay_raw}."]))
        if nama and phone_raw:
            parts.append(f"Atas nama {nama} ({phone_raw}).")
        elif nama:
            parts.append(f"Penerima {nama}.")
        elif phone_raw:
            parts.append(f"No WA {phone_raw}.")
        if catatan_umum:
            parts.append(f"Oh iya, {catatan_umum}.")
        chat = " ".join(parts)

    target = {
        "is_order": True,
        "nama_pembeli": nama,
        "no_hp": phone_clean,
        "items": items_json,
        "alamat": alamat,
        "kurir": kurir_std,
        "metode_bayar": pay_std,
        "catatan_umum": catatan_umum,
    }

    return {
        "input": chat.strip(),
        "output": target,
        "metadata": {
            "kategori": kategori,
            "gaya_chat": style,
            "jumlah_item": len(items_json),
        },
    }


def generate_dataset(total_orders: int = 330) -> list[dict]:
    rng = random.Random(SEED)
    categories = list(CATALOG.keys())
    styles = [
        "singkat_typo",
        "santai_wa",
        "form_wa",
        "sopan_formal",
        "parsial_minimal",
        "multi_item_kompleks",
        "angka_kata",
    ]
    style_weights = [20, 24, 14, 10, 12, 12, 8]

    records = []
    seen_inputs = set()

    # 1. Generate valid order chats
    attempts = 0
    while len(records) < total_orders and attempts < total_orders * 10:
        attempts += 1
        kategori = categories[len(records) % len(categories)]
        style = rng.choices(styles, weights=style_weights, k=1)[0]
        rec = build_chat(rng, kategori, style)
        norm_in = rec["input"].lower()
        if norm_in not in seen_inputs:
            seen_inputs.add(norm_in)
            records.append(rec)

    # 2. Add non-order / inquiry chats
    for chat in NON_ORDER_CHATS:
        norm_in = chat.strip().lower()
        if norm_in not in seen_inputs:
            seen_inputs.add(norm_in)
            records.append({
                "input": chat.strip(),
                "output": {
                    "is_order": False,
                    "nama_pembeli": None,
                    "no_hp": None,
                    "items": [],
                    "alamat": None,
                    "kurir": None,
                    "metode_bayar": None,
                    "catatan_umum": None,
                },
                "metadata": {
                    "kategori": "non_order",
                    "gaya_chat": "bukan_order",
                    "jumlah_item": 0,
                },
            })

    rng.shuffle(records)
    return records


def main():
    base_dir = Path(__file__).resolve().parent.parent
    out_path = base_dir / "data" / "raw" / "umkm_orders_raw.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    records = generate_dataset(total_orders=330)

    with out_path.open("w", encoding="utf-8") as f:
        for idx, rec in enumerate(records, start=1):
            rec_with_id = {"id": f"ORD-{idx:04d}", **rec}
            f.write(json.dumps(rec_with_id, ensure_ascii=False) + "\n")

    print(f"[OK] Berhasil generate {len(records)} data mentah -> {out_path}")


if __name__ == "__main__":
    main()
