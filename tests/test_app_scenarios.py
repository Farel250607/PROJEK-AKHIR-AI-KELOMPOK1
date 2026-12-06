"""
test_app_scenarios.py — QA & Ethics Officer (Kelompok 1)
Menguji 6 skenario uji aplikasi sesuai Bagian 8 Panduan Proyek Kelompok 1:
1. Anggota berisiko (mahasiswa, 5 buku teks, akhir_semester=1, riwayat telat 8 dari 10)
2. Anggota tepat waktu (dosen, 1 buku referensi, riwayat telat 0 dari 20)
3. Anggota baru (riwayat_pinjam = 0)
4. Input tidak valid (jumlah_buku = -2 atau jenis_anggota kosong -> HTTP 400)
5. Kategori baru (kategori_buku = "majalah" -> tidak crash, dicatat di log)
6. Log tersimpan (lima permintaan berturut-turut -> 5 baris baru di SQLite & /riwayat)
"""
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "app"))

from app import create_app  # noqa: E402


def run_all_scenarios():
    test_db = ROOT_DIR / "tests" / "test_prediksi_log.db"
    if test_db.exists():
        test_db.unlink()

    flask_app = create_app(db_path=test_db)
    client = flask_app.test_client()

    results = []

    # Skenario 1: Anggota berisiko
    r1 = client.post(
        "/predict",
        json={
            "id_anggota": "A10001",
            "jenis_anggota": "mahasiswa",
            "kategori_buku": "teks",
            "jumlah_buku": 5,
            "batas_hari": 7,
            "riwayat_pinjam": 10,
            "riwayat_telat": 8,
            "akhir_semester": 1,
            "jarak_km": 10.0,
        },
    )
    d1 = r1.get_json()
    pass1 = (
        r1.status_code == 200
        and d1["label"] == "terlambat"
        and d1["probabilitas"] >= d1["threshold"]
        and d1["tombol_pengingat_aktif"] is True
    )
    results.append(
        {
            "no": 1,
            "skenario": "Anggota berisiko",
            "status_code": r1.status_code,
            "hasil": f"label={d1['label']}, prob={d1['probabilitas']}, pengingat_aktif={d1['tombol_pengingat_aktif']}",
            "lulus": pass1,
            "detail": d1,
        }
    )

    # Skenario 2: Anggota tepat waktu
    r2 = client.post(
        "/predict",
        json={
            "id_anggota": "A10002",
            "jenis_anggota": "dosen",
            "kategori_buku": "referensi",
            "jumlah_buku": 1,
            "batas_hari": 14,
            "riwayat_pinjam": 20,
            "riwayat_telat": 0,
            "akhir_semester": 0,
            "jarak_km": 2.0,
        },
    )
    d2 = r2.get_json()
    pass2 = r2.status_code == 200 and d2["label"] == "tidak terlambat" and d2["tombol_pengingat_aktif"] is False
    results.append(
        {
            "no": 2,
            "skenario": "Anggota tepat waktu",
            "status_code": r2.status_code,
            "hasil": f"label={d2['label']}, prob={d2['probabilitas']}, pengingat_aktif={d2['tombol_pengingat_aktif']}",
            "lulus": pass2,
            "detail": d2,
        }
    )

    # Skenario 3: Anggota baru (riwayat_pinjam = 0)
    r3 = client.post(
        "/predict",
        json={
            "id_anggota": "A10003",
            "jenis_anggota": "mahasiswa",
            "kategori_buku": "fiksi",
            "jumlah_buku": 2,
            "batas_hari": 7,
            "riwayat_pinjam": 0,
            "riwayat_telat": 0,
            "akhir_semester": 0,
            "jarak_km": 4.0,
        },
    )
    d3 = r3.get_json()
    pass3 = r3.status_code == 200 and "probabilitas" in d3 and "label" in d3
    results.append(
        {
            "no": 3,
            "skenario": "Anggota baru (riwayat_pinjam=0)",
            "status_code": r3.status_code,
            "hasil": f"label={d3['label']}, prob={d3['probabilitas']}, rasio_efektif={d3['input']['rasio_telat_efektif']}",
            "lulus": pass3,
            "detail": d3,
        }
    )

    # Skenario 4: Input tidak valid (jumlah_buku = -2 atau jenis_anggota kosong)
    r4a = client.post(
        "/predict",
        json={
            "id_anggota": "A10004",
            "jenis_anggota": "mahasiswa",
            "kategori_buku": "teks",
            "jumlah_buku": -2,
            "batas_hari": 7,
            "riwayat_pinjam": 5,
            "riwayat_telat": 1,
            "akhir_semester": 0,
            "jarak_km": 3.0,
        },
    )
    r4b = client.post(
        "/predict",
        json={
            "id_anggota": "A10004",
            "jenis_anggota": "",
            "kategori_buku": "teks",
            "jumlah_buku": 2,
            "batas_hari": 7,
            "riwayat_pinjam": 5,
            "riwayat_telat": 1,
            "akhir_semester": 0,
            "jarak_km": 3.0,
        },
    )
    d4a, d4b = r4a.get_json(), r4b.get_json()
    pass4 = r4a.status_code == 400 and r4b.status_code == 400 and bool(d4a.get("errors")) and bool(d4b.get("errors"))
    results.append(
        {
            "no": 4,
            "skenario": "Input tidak valid (jumlah_buku=-2 & jenis_anggota='')",
            "status_code": f"{r4a.status_code} & {r4b.status_code}",
            "hasil": f"4a={d4a['errors'][0]} | 4b={d4b['errors'][0]}",
            "lulus": pass4,
            "detail": {"case_negative_book": d4a, "case_empty_member": d4b},
        }
    )

    # Skenario 5: Kategori baru (kategori_buku = "majalah")
    r5 = client.post(
        "/predict",
        json={
            "id_anggota": "A10005",
            "jenis_anggota": "staf",
            "kategori_buku": "majalah",
            "jumlah_buku": 2,
            "batas_hari": 14,
            "riwayat_pinjam": 4,
            "riwayat_telat": 1,
            "akhir_semester": 0,
            "jarak_km": 5.0,
        },
    )
    d5 = r5.get_json()
    pass5 = (
        r5.status_code == 200
        and "kategori baru" in d5.get("catatan_input", "")
        and d5.get("log_id") is not None
    )
    results.append(
        {
            "no": 5,
            "skenario": "Kategori baru (kategori_buku='majalah')",
            "status_code": r5.status_code,
            "hasil": f"label={d5['label']}, prob={d5['probabilitas']}, catatan={d5['catatan_input']}",
            "lulus": pass5,
            "detail": d5,
        }
    )

    # Skenario 6: Log tersimpan (lima permintaan berturut-turut -> 5 baris baru & /riwayat menampilkannya)
    before_count = client.get("/riwayat?format=json").get_json()["jumlah"]
    for i in range(5):
        resp = client.post(
            "/predict",
            json={
                "id_anggota": f"A2000{i}",
                "jenis_anggota": "mahasiswa",
                "kategori_buku": "teks",
                "jumlah_buku": 2 + (i % 3),
                "batas_hari": 7,
                "riwayat_pinjam": 8,
                "riwayat_telat": i,
                "akhir_semester": i % 2,
                "jarak_km": 3.5 + i,
            },
        )
        assert resp.status_code == 200
    after_resp = client.get("/riwayat?format=json").get_json()
    after_count = after_resp["jumlah"]
    html_riwayat = client.get("/riwayat")
    pass6 = (after_count - before_count == 5) and html_riwayat.status_code == 200
    results.append(
        {
            "no": 6,
            "skenario": "Log tersimpan (5 permintaan berturut-turut)",
            "status_code": html_riwayat.status_code,
            "hasil": f"baris_sebelum={before_count}, baris_sesudah={after_count} (+{after_count - before_count})",
            "lulus": pass6,
            "detail": {"before": before_count, "after": after_count, "latest_log_id": after_resp["riwayat"][0]["id"]},
        }
    )

    passed = sum(1 for r in results if r["lulus"])
    summary = {"total": len(results), "lulus": passed, "scenarios": results}

    out_path = ROOT_DIR / "reports" / "test_scenarios_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"=== HASIL UJI 6 SKENARIO APLIKASI: {passed}/{len(results)} LULUS ===")
    for r in results:
        status = "LULUS" if r["lulus"] else "GAGAL"
        print(f"  [{status}] Skenario {r['no']} ({r['skenario']}): {r['hasil']}")

    assert passed == 6, f"Hanya {passed}/6 skenario lulus!"


if __name__ == "__main__":
    run_all_scenarios()
