# kode_awal_k1.py — Kelompok 1: Prediksi Keterlambatan Pengembalian Buku
# Bagian 1 membangkitkan data sintetis; Bagian 2 menjalankan baseline + 3 model.
from pathlib import Path
import numpy as np
import pandas as pd

# ===== Bagian 1: data sintetis transaksi peminjaman =====
rng = np.random.default_rng(1)
n = 1200
jenis = rng.choice(['mahasiswa', 'dosen', 'staf'], n, p=[0.8, 0.12, 0.08])
kategori = rng.choice(['teks', 'referensi', 'fiksi', 'jurnal'], n,
                      p=[0.5, 0.2, 0.2, 0.1])
jumlah_buku = rng.integers(1, 6, n)
batas_hari = np.where(jenis == 'mahasiswa', 7, 14)
riwayat_pinjam = rng.integers(0, 30, n)
riwayat_telat = rng.binomial(riwayat_pinjam, rng.beta(2, 6, n))
akhir_semester = (rng.random(n) < 0.3).astype(int)
jarak_km = rng.gamma(2, 4, n).round(1)
rasio_telat = np.where(riwayat_pinjam > 0,
                       riwayat_telat / np.maximum(riwayat_pinjam, 1), 0.2)
z = (-2.7 + 3.0 * rasio_telat + 0.25 * (jumlah_buku - 2) + 0.9 * akhir_semester
     + 0.04 * jarak_km - 0.6 * (jenis == 'dosen') + 0.3 * (kategori == 'teks'))
terlambat = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
df = pd.DataFrame({
    'id_anggota': [f'A{10000 + i}' for i in range(n)],
    'jenis_anggota': jenis,
    'kategori_buku': kategori,
    'jumlah_buku': jumlah_buku,
    'batas_hari': batas_hari,
    'riwayat_pinjam': riwayat_pinjam,
    'riwayat_telat': riwayat_telat,
    'akhir_semester': akhir_semester,
    'jarak_km': jarak_km,
    'terlambat': terlambat
})

out_path = Path(__file__).resolve().parent / 'peminjaman_buku.csv'
df.to_csv(out_path, index=False)
print('Jumlah data:', len(df), '| proporsi terlambat:', df.terlambat.mean().round(3))

# ===== Bagian 2: baseline dan perbandingan model (5-fold CV) =====
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier

KATEGORIK = ['jenis_anggota', 'kategori_buku']
NUMERIK = ['jumlah_buku', 'batas_hari', 'riwayat_pinjam', 'riwayat_telat',
           'akhir_semester', 'jarak_km']
X, y = df[KATEGORIK + NUMERIK], df['terlambat']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
prep = ColumnTransformer([('kat', OneHotEncoder(handle_unknown='ignore'), KATEGORIK),
                          ('num', StandardScaler(), NUMERIK)])
models = {
    'Baseline': DummyClassifier(strategy='most_frequent'),
    'LogReg': make_pipeline(prep, LogisticRegression(class_weight='balanced')),
    'RandomForest': make_pipeline(prep, RandomForestClassifier(
        n_estimators=200, min_samples_leaf=5, class_weight='balanced',
        random_state=42)),
    'MLP': make_pipeline(prep, MLPClassifier(hidden_layer_sizes=(8,), max_iter=2000,
                                             random_state=42)),
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
for nama, m in models.items():
    h = cross_validate(m, X_train, y_train, cv=cv,
                       scoring=['precision', 'recall', 'f1'])
    print(f'{nama:13s}', ' '.join(f'{s}={h["test_"+s].mean():.3f}'
                                   for s in ['precision', 'recall', 'f1']))
