import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


class DatasetLoader:
    """
    Modul pemuat, pembersih, dan pemroses dataset untuk pelatihan model AI kantuk.
    Mendukung dataset CSV hasil data_collector.py / extract_from_images.py,
    deduplikasi ketat sebelum split (bebas data leakage), serta augmentasi
    keseimbangan pose pada data latih agar model tidak bias terhadap sudut kepala.
    """

    FEATURE_COLUMNS = [
        'ear_left', 'ear_right', 'ear_avg', 'mar',
        'pitch', 'yaw', 'roll', 'eye_diff',
        'ear_mar_ratio', 'yaw_abs'
    ]

    LABEL_COLUMN = 'label'

    def __init__(self, csv_path=None):
        self.csv_path = csv_path
        self.scaler = StandardScaler()

    def generate_synthetic_baseline_dataset(self, samples_per_class=400, seed=42):
        """
        Menghasilkan dataset fisiologis seimbang lintas sudut pose kepala
        (frontal hingga menoleh/menunduk ringan) agar classifier fokus pada
        pola buka-tutup mata & mulut, bukan pada sudut kamera.
        """
        rng = np.random.default_rng(seed)
        rows = []

        # 1. Kelas TERJAGA (Alert) - mencakup menghadap depan & lirik samping wajar
        for _ in range(samples_per_class):
            ear_l = float(np.clip(rng.normal(0.30, 0.04), 0.23, 0.44))
            ear_r = float(np.clip(ear_l + rng.normal(0.0, 0.015), 0.22, 0.44))
            ear_avg = (ear_l + ear_r) / 2.0
            mar = float(np.clip(rng.normal(0.28, 0.05), 0.15, 0.46))
            pitch = float(rng.normal(2.0, 6.0))
            yaw = float(rng.normal(0.0, 14.0))
            roll = float(rng.normal(0.0, 4.0))
            eye_diff = abs(ear_l - ear_r)
            ear_mar_ratio = ear_avg / (mar + 1e-6)
            yaw_abs = abs(yaw)
            rows.append([ear_l, ear_r, ear_avg, mar, pitch, yaw, roll, eye_diff, ear_mar_ratio, yaw_abs, 'TERJAGA'])

        # 2. Kelas MENGANTUK (Drowsy / Closed Eyes) - mencakup tegak & sedikit menunduk/miring
        for _ in range(samples_per_class):
            ear_l = float(np.clip(rng.normal(0.11, 0.04), 0.02, 0.185))
            ear_r = float(np.clip(ear_l + rng.normal(0.0, 0.012), 0.02, 0.19))
            ear_avg = (ear_l + ear_r) / 2.0
            mar = float(np.clip(rng.normal(0.30, 0.06), 0.15, 0.46))
            pitch = float(rng.normal(5.0, 6.0))  # sedikit menunduk (+pitch)
            yaw = float(rng.normal(0.0, 10.0))
            roll = float(rng.normal(0.0, 4.5))
            eye_diff = abs(ear_l - ear_r)
            ear_mar_ratio = ear_avg / (mar + 1e-6)
            yaw_abs = abs(yaw)
            rows.append([ear_l, ear_r, ear_avg, mar, pitch, yaw, roll, eye_diff, ear_mar_ratio, yaw_abs, 'MENGANTUK'])

        # 3. Kelas MENGUAP (Yawning) - termasuk variasi mata menyempit saat menguap lebar
        for _ in range(samples_per_class // 2):
            ear_l = float(np.clip(rng.normal(0.19, 0.05), 0.09, 0.30))
            ear_r = float(np.clip(ear_l + rng.normal(0.0, 0.015), 0.09, 0.30))
            ear_avg = (ear_l + ear_r) / 2.0
            mar = float(np.clip(rng.normal(0.75, 0.12), 0.56, 1.15))
            pitch = float(rng.normal(0.0, 6.0))
            yaw = float(rng.normal(0.0, 12.0))
            roll = float(rng.normal(0.0, 4.0))
            eye_diff = abs(ear_l - ear_r)
            ear_mar_ratio = ear_avg / (mar + 1e-6)
            yaw_abs = abs(yaw)
            rows.append([ear_l, ear_r, ear_avg, mar, pitch, yaw, roll, eye_diff, ear_mar_ratio, yaw_abs, 'MENGUAP'])

        columns = self.FEATURE_COLUMNS + [self.LABEL_COLUMN]
        return pd.DataFrame(rows, columns=columns)

    def load_data(self, test_size=0.2, random_state=42, debias_train=True):
        """
        Memuat dataset dari CSV dengan deduplikasi ketat sebelum split train/test.
        Saat debias_train=True, menambahkan sampel pose-balanced hanya ke X_train
        agar X_test tetap 100% sampel nyata sementara model latih tidak bias pose.
        """
        using_real_csv = False
        if self.csv_path and os.path.exists(self.csv_path):
            try:
                df = pd.read_csv(self.csv_path)
                df = df.dropna()
                df = df.drop_duplicates(subset=self.FEATURE_COLUMNS, keep='first')
                if len(df) >= 30 and self.LABEL_COLUMN in df.columns:
                    print(f"[DatasetLoader] Berhasil memuat {len(df)} sample unik dari {self.csv_path}")
                    using_real_csv = True
                else:
                    print(f"[DatasetLoader] Sample unik pada CSV ({len(df)}) terlalu sedikit untuk training.")
                    synthetic_df = self.generate_synthetic_baseline_dataset()
                    df = pd.concat([synthetic_df, df], ignore_index=True) if len(df) > 0 else synthetic_df
            except Exception as e:
                print(f"[DatasetLoader] Gagal membaca CSV: {e}. Menggunakan dataset fisiologis.")
                df = self.generate_synthetic_baseline_dataset()
        else:
            print("[DatasetLoader] File CSV belum ditemukan. Menggunakan dataset fisiologis untuk bootstrap.")
            df = self.generate_synthetic_baseline_dataset()

        X = df[self.FEATURE_COLUMNS].values
        y = df[self.LABEL_COLUMN].values

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        # Tambahkan variasi pose seimbang HANYA ke data latih (X_test tetap murni data nyata tanpa bocor)
        if using_real_csv and debias_train:
            aug_df = self.generate_synthetic_baseline_dataset(samples_per_class=250, seed=random_state)
            X_aug = aug_df[self.FEATURE_COLUMNS].values
            y_aug = aug_df[self.LABEL_COLUMN].values
            X_train = np.vstack([X_train, X_aug])
            y_train = np.concatenate([y_train, y_aug])

        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        return X_train_scaled, X_test_scaled, y_train, y_test, self.scaler
