import os
import sys
import pandas as pd
import numpy as np
import shutil

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def clean_dataset(csv_path=None, auto_fix=True):
    if csv_path is None:
        csv_path = os.path.join(ROOT_DIR, 'dataset', 'dataset_features.csv')

    if not os.path.exists(csv_path):
        print(f"[ERROR] File dataset tidak ditemukan: {csv_path}")
        return

    print("=" * 60)
    print("      DMS DATASET SANITIZER & ANOMALY CLEANER")
    print("=" * 60)
    print(f"Memeriksa: {csv_path}\n")

    df = pd.read_csv(csv_path)
    total_awal = len(df)
    print(f"Total baris data saat ini: {total_awal}")
    print("Distribusi kelas awal:")
    for lbl, count in df['label'].value_counts().items():
        print(f"  - {lbl:12s}: {count} sampel")

    # 1. Deteksi baris duplikat (mencegah data leakage saat train/test split)
    feature_cols = [c for c in df.columns if c != 'label']
    is_dup = df.duplicated(subset=feature_cols, keep='first')

    # 2. Deteksi anomali fisiologis kontradiktif:
    # Anomali A: Dilabeli MENGUAP padahal mulut tertutup (MAR < 0.45)
    mislabeled_yawn = (df['label'] == 'MENGUAP') & (df['mar'] < 0.45)

    # Anomali B: Dilabeli MENGANTUK padahal mata terbuka lebar (EAR > 0.22)
    mislabeled_drowsy = (df['label'] == 'MENGANTUK') & (df['ear_avg'] > 0.22)

    # Anomali C: Dilabeli TERJAGA padahal kedua mata tertutup (EAR < 0.19)
    mislabeled_awake_closed = (df['label'] == 'TERJAGA') & (df['ear_avg'] < 0.19)

    # Anomali D: Nilai NaN / Inf
    has_nan = df.isna().any(axis=1) | ~np.isfinite(df[feature_cols]).all(axis=1)

    bad_rows = is_dup | mislabeled_yawn | mislabeled_drowsy | mislabeled_awake_closed | has_nan
    jumlah_anomali = int(bad_rows.sum())

    print("\n[HASIL PEMERIKSAAN]")
    print(f"  - Duplikat fitur (data leakage)                      : {int(is_dup.sum())} baris")
    print(f"  - Salah label MENGUAP (mulut tertutup MAR < 0.45)    : {int(mislabeled_yawn.sum())} baris")
    print(f"  - Salah label MENGANTUK (mata terbuka EAR > 0.22)    : {int(mislabeled_drowsy.sum())} baris")
    print(f"  - Salah label TERJAGA (mata tertutup EAR < 0.19)     : {int(mislabeled_awake_closed.sum())} baris")
    print(f"  - Baris korup / NaN / Inf                            : {int(has_nan.sum())} baris")
    print(f"  Total anomali / duplikat ditemukan                   : {jumlah_anomali} baris")

    if jumlah_anomali == 0:
        print("\n[V] Dataset Anda 100% BERSIH! Tidak ada data duplikat atau kontradiktif.")
        return

    if auto_fix:
        bak_path = csv_path + ".bak"
        shutil.copyfile(csv_path, bak_path)
        print(f"\n[*] Cadangan dataset tersimpan di: {bak_path}")

        df_clean = df[~bad_rows].copy()
        df_clean.to_csv(csv_path, index=False)
        print(f"[+] Berhasil membuang {jumlah_anomali} baris anomali/duplikat.")
        print(f"[+] Total data bersih tersisa: {len(df_clean)} sampel.")
        print("\nDistribusi kelas setelah pembersihan:")
        for lbl, count in df_clean['label'].value_counts().items():
            print(f"  - {lbl:12s}: {count} sampel")
        print("\n[SELESAI] Dataset telah bersih. Anda siap melatih model kembali!")


if __name__ == '__main__':
    clean_dataset()
