"""
dummy_data.py — Generator 150 Data Dummy Anggota Tetap & Kalender Akademik UNP 2026/2027
Sesuai REVISI-KALENDER-AKADEMIK-2026-2027.pdf (SK Rektor UNP No. 286/UN35/DT.02.01/2026).

Komposisi Data Dummy:
- 100 Mahasiswa : A10501 - A10600 (semester 1-8, jarak <= 25 km, riwayat pinjam & telat)
-  20 Dosen     : A10101 - A10120 (rentang A10101-A10199, jarak <= 25 km, riwayat pinjam & telat)
-  30 Staf      : A10201 - A10230 (rentang A10201-A10299, jarak <= 25 km, riwayat pinjam & telat)
"""
from __future__ import annotations

from datetime import date, datetime
import random

MAHASISWA_FIRST = [
    "Rizky", "Nadia", "Fajar", "Siti", "Dimas", "Indah", "Raihan", "Rayhan", "Aulia", "Putri",
    "Bagas", "Lutfi", "Zahra", "Hafiz", "Dinda", "Farhan", "Nabila", "Ilham", "Anisa", "Taufik",
    "Mutiara", "Alif", "Shinta", "Yoga", "Citra", "Rafi", "Salma", "Bintang", "Kevin", "Adinda",
    "Arif", "Vina", "Iqbal", "Risma", "Galih", "Syifa", "Eko", "Tari", "Naufal", "Bella",
    "Rendy", "Maya", "Yusuf", "Intan", "Fikri", "Laras", "Bayu", "Salsa", "Dwi", "Amira",
]

MAHASISWA_LAST = [
    "Pratama", "Putri", "Nugroho", "Rahmawati", "Saputra", "Azzahra", "Ikhsan", "Oesman", "Permata", "Lestari",
    "Mahendra", "Hakim", "Ramadhani", "Fauzan", "Kusuma", "Wijaya", "Sari", "Hidayat", "Maharani", "Kurniawan",
    "Syahputra", "Anggraini", "Firmansyah", "Puspita", "Setiawan", "Wulandari", "Yulianto", "Fitriani", "Alamsyah", "Kartika",
]

DOSEN_NAMES = [
    "Dr. Ahmad Fauzi, M.Kom.",
    "Prof. Dr. Hendra Wijaya, M.T.",
    "Dr. Yeka Hendriyani, S.Kom., M.Kom.",
    "Dr. Rahmat Hidayat, M.Sc.",
    "Dra. Ratna Dewi, M.Pd.",
    "Dr. Irwan Nasution, M.Si.",
    "Dr. Sri Wahyuni, M.Kom.",
    "Dr. Fadli Rahman, M.Eng.",
    "Drs. Syafrizal, M.Pd.",
    "Dr. Ellyza Fitri, M.Si.",
    "Dr. Zulkifli Amin, M.T.",
    "Dr. Gusniarti, M.Kom.",
    "Dr. Dedi Kurnia, S.T., M.T.",
    "Dr. Marlina Putri, M.Pd.",
    "Dr. Ridwan Hakim, M.Sc.",
    "Dr. Yanti Oktavia, M.Si.",
    "Dr. M. Ridho Pratama, M.Kom.",
    "Dr. Nurhayati, M.Pd.",
    "Dr. Ardiansyah, S.Kom., M.Cs.",
    "Dr. Vera Yunita, M.T.",
]

STAF_NAMES = [
    "Budi Santoso", "Aulia Sari", "Hendra Gunawan", "Rina Marlina", "Agus Salim",
    "Dewi Sartika", "Surya Darma", "Fitri Handayani", "Andi Wijaya", "Nurul Hidayah",
    "Rudi Hartono", "Lina Marlina", "Yogi Pratama", "Eka Putri", "Dedi Suryadi",
    "Mira Kusuma", "Ferry Kurniawan", "Wulan Dari", "Joko Susilo", "Tika Rahayu",
    "Imam Syafi'i", "Yuni Astuti", "Herianto Putra", "Nia Kurniawati", "Bambang Irawan",
    "Desi Ratnasari", "Adi Nugraha", "Sari Mulyani", "Rizal Efendi", "Ratih Puspita",
]

MONTH_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}

DAY_ID = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu",
}


def generate_dummy_members(seed: int = 20261214) -> list[dict]:
    """Membangkitkan tepat 150 data dummy tetap (100 Mahasiswa A10501-A10600, 20 Dosen A10101-A10120, 30 Staf A10201-A10230)."""
    rng = random.Random(seed)
    members: list[dict] = []

    # 1. 100 Mahasiswa (A10501 - A10600), semester 1 - 8, jarak <= 25 km
    used_names: set[str] = set()
    for idx in range(100):
        kode = f"A{10501 + idx}"
        if idx == 0:
            nama = "Rizky Pratama"
            semester = 5
            jarak_km = 12.0
            pinjam = 10
            telat = 2
        elif idx == 2:
            nama = "Siti Rahmawati"
            semester = 1
            jarak_km = 5.0
            pinjam = 0
            telat = 0
        else:
            nama = f"{MAHASISWA_FIRST[idx % len(MAHASISWA_FIRST)]} {MAHASISWA_LAST[(idx * 7 + idx // 10) % len(MAHASISWA_LAST)]}"
            while nama in used_names:
                nama = f"{rng.choice(MAHASISWA_FIRST)} {rng.choice(MAHASISWA_LAST)}"
            semester = rng.randint(1, 8)
            jarak_km = round(rng.uniform(0.5, 25.0), 1)
            pinjam = 0 if idx in (10, 25, 48, 77) else rng.randint(1, 24)
            max_telat = min(pinjam, max(0, int(round(pinjam * rng.uniform(0.0, 0.72)))))
            telat = rng.randint(0, max_telat) if pinjam > 0 else 0
        used_names.add(nama)
        members.append({
            "id_anggota": kode,
            "nama_anggota": nama,
            "jenis_anggota": "mahasiswa",
            "semester": semester,
            "jarak_km": jarak_km,
            "riwayat_pinjam": pinjam,
            "riwayat_telat": telat,
            "is_dummy": 1,
        })

    # 2. 20 Dosen (A10101 - A10120 dari rentang A10101 - A10199), jarak <= 25 km
    for idx in range(20):
        kode = f"A{10101 + idx}"
        nama = DOSEN_NAMES[idx]
        if idx == 0:
            jarak_km = 3.0
            pinjam = 20
            telat = 0
        else:
            jarak_km = round(rng.uniform(0.8, 25.0), 1)
            pinjam = rng.randint(3, 28)
            telat = rng.randint(0, min(4, pinjam))
        members.append({
            "id_anggota": kode,
            "nama_anggota": nama,
            "jenis_anggota": "dosen",
            "semester": None,
            "jarak_km": jarak_km,
            "riwayat_pinjam": pinjam,
            "riwayat_telat": telat,
            "is_dummy": 1,
        })

    # 3. 30 Staf (A10201 - A10230 dari rentang A10201 - A10299), jarak <= 25 km
    for idx in range(30):
        kode = f"A{10201 + idx}"
        nama = STAF_NAMES[idx]
        jarak_km = round(rng.uniform(0.6, 25.0), 1)
        pinjam = rng.randint(1, 22)
        telat = rng.randint(0, min(6, pinjam))
        members.append({
            "id_anggota": kode,
            "nama_anggota": nama,
            "jenis_anggota": "staf",
            "semester": None,
            "jarak_km": jarak_km,
            "riwayat_pinjam": pinjam,
            "riwayat_telat": telat,
            "is_dummy": 1,
        })

    return members


# Jadwal resmi berdasarkan REVISI-KALENDER-AKADEMIK-2026-2027.pdf
# Lampiran SK Rektor UNP Nomor: 286/UN35/DT.02.01/2026 tanggal 2 April 2026
# Catatan: Di PDF tertera typo "22 Des. 2027 - 9 Jan. 2026" untuk UAS Ganjil yang merujuk ke 22 Des 2026 - 9 Jan 2027
# (selaras dengan Entri Nilai 23 Des 2026 - 12 Jan 2027 dan Pengaksesan LHS 14 Jan 2027).
UNP_CALENDAR_PERIODS = [
    # --- SEMESTER GANJIL (JULI - DESEMBER 2026) ---
    (date(2026, 6, 26), date(2026, 7, 11), "Semester Ganjil 2026/2027", "Pembayaran SPP & Pendaftaran KRS Online", "26 Juni – 11 Juli 2026", 0),
    (date(2026, 7, 12), date(2026, 8, 25), "Semester Ganjil 2026/2027", "Pengurusan Cuti & Persiapan Perkuliahan Ganjil", "14 Juli – 25 Agustus 2026", 0),
    (date(2026, 8, 26), date(2026, 10, 12), "Semester Ganjil 2026/2027", "Kuliah Tatap Muka (Awal Semester Ganjil)", "26 Agustus – 12 Oktober 2026", 0),
    (date(2026, 10, 13), date(2026, 10, 17), "Semester Ganjil 2026/2027", "Ujian Tengah Semester (UTS) Ganjil", "13 – 17 Oktober 2026", 0),
    (date(2026, 10, 18), date(2026, 11, 30), "Semester Ganjil 2026/2027", "Kuliah Tatap Muka (Pasca-UTS Ganjil)", "18 Oktober – 30 November 2026", 0),
    (date(2026, 12, 1), date(2026, 12, 12), "Semester Ganjil 2026/2027", "Akhir Kuliah Tatap Muka (Menjelang Minggu Tenang & UAS)", "1 – 12 Desember 2026", 1),
    (date(2026, 12, 13), date(2026, 12, 14), "Semester Ganjil 2026/2027", "Jelang Minggu Tenang UAS & Upacara Wisuda Periode 145/147", "13 – 14 Desember 2026", 1),
    (date(2026, 12, 15), date(2026, 12, 19), "Semester Ganjil 2026/2027", "Minggu Tenang Ujian Akhir Semester (UAS) Ganjil", "15 – 19 Desember 2026", 1),
    (date(2026, 12, 20), date(2026, 12, 21), "Semester Ganjil 2026/2027", "Persiapan Ujian Akhir Semester (UAS) Ganjil", "20 – 21 Desember 2026", 1),
    (date(2026, 12, 22), date(2027, 1, 9), "Semester Ganjil 2026/2027", "Ujian Akhir Semester (UAS) Ganjil & Entri Nilai", "22 Des 2026 – 9 Jan 2027", 1),
    # --- SEMESTER GENAP (JANUARI - JUNI 2027) ---
    (date(2027, 1, 10), date(2027, 1, 23), "Semester Genap 2026/2027", "Pembayaran SPP, Pengaksesan LHS & Pendaftaran KRS Genap", "10 – 23 Januari 2027", 0),
    (date(2027, 1, 24), date(2027, 2, 7), "Semester Genap 2026/2027", "Pengurusan Cuti Kuliah & KKN Awal Tahun", "24 Jan – 7 Feb 2027", 0),
    (date(2027, 2, 8), date(2027, 4, 4), "Semester Genap 2026/2027", "Kuliah Tatap Muka (Awal Semester Genap)", "8 Feb – 4 Apr 2027", 0),
    (date(2027, 4, 5), date(2027, 4, 10), "Semester Genap 2026/2027", "Ujian Tengah Semester (UTS) Genap", "5 – 10 April 2027", 0),
    (date(2027, 4, 11), date(2027, 5, 24), "Semester Genap 2026/2027", "Kuliah Tatap Muka (Pasca-UTS Genap)", "11 Apr – 24 Mei 2027", 0),
    (date(2027, 5, 25), date(2027, 6, 6), "Semester Genap 2026/2027", "Akhir Kuliah Tatap Muka (Menjelang Minggu Tenang Genap)", "25 Mei – 6 Juni 2027", 1),
    (date(2027, 6, 7), date(2027, 6, 12), "Semester Genap 2026/2027", "Minggu Tenang Ujian Akhir Semester (UAS) Genap", "7 – 12 Juni 2027", 1),
    (date(2027, 6, 13), date(2027, 6, 13), "Semester Genap 2026/2027", "Persiapan Ujian Akhir Semester (UAS) Genap", "13 Juni 2027", 1),
    (date(2027, 6, 14), date(2027, 6, 26), "Semester Genap 2026/2027", "Ujian Akhir Semester (UAS) Genap & Entri Nilai", "14 – 26 Juni 2027", 1),
    (date(2027, 6, 27), date(2027, 8, 2), "Semester Genap 2026/2027", "Entri Nilai, Pengaksesan LHS & Pelaporan PDDikti", "27 Juni – 2 Agt 2027", 0),
]


def get_unp_academic_calendar(target_date: date | str | None = None) -> dict:
    """Mengembalikan informasi periode & fase Kalender Akademik UNP 2026/2027 untuk tanggal tertentu."""
    now = datetime.now()
    if isinstance(target_date, str) and target_date.strip():
        try:
            d = datetime.strptime(target_date.strip()[:10], "%Y-%m-%d").date()
        except ValueError:
            d = now.date()
    elif isinstance(target_date, datetime):
        d = target_date.date()
    elif isinstance(target_date, date):
        d = target_date
    else:
        d = now.date()

    matched = None
    for start_d, end_d, sem_name, activity, span_str, is_uas in UNP_CALENDAR_PERIODS:
        if start_d <= d <= end_d:
            matched = {
                "semester_akademik": sem_name,
                "kegiatan": activity,
                "rentang": span_str,
                "akhir_semester": is_uas,
            }
            break

    if matched is None:
        # Fallback terstruktur jika tanggal di luar rentang SK 2026/2027
        sem_name = "Semester Ganjil" if d.month >= 7 or d.month == 1 else "Semester Genap"
        is_uas = 1 if (d.month == 12 or (d.month == 6 and d.day >= 7)) else 0
        matched = {
            "semester_akademik": f"{sem_name} ({d.year})",
            "kegiatan": "Masa Akhir Semester / UAS" if is_uas else "Masa Perkuliahan / Administrasi Akademik",
            "rentang": f"{MONTH_ID[d.month]} {d.year}",
            "akhir_semester": is_uas,
        }

    return {
        "tanggal": d.strftime("%Y-%m-%d"),
        "tanggal_id": f"{DAY_ID[d.weekday()]}, {d.day} {MONTH_ID[d.month]} {d.year}",
        "waktu": now.strftime("%H:%M:%S"),
        "sk_rektor": "SK Rektor UNP No. 286/UN35/DT.02.01/2026",
        **matched,
    }
