import os
import joblib
import numpy as np


class DrowsinessClassifier:
    """
    Mesin Inferensi Deteksi Kantuk & Menguap Multi-Modal.
    Menggabungkan:
    1. Model Scikit-Learn (.joblib) / PyTorch (.pt) terlatih pada fitur geometris bersih
    2. Kompensasi 3D EAR & Neural Face Blendshapes (eyeBlink, jawOpen, eyeLookDown)
    3. Penjaga fisiologis agar distraksi menunduk/menoleh, menguap, dan kedip 1 mata
       tidak salah diklasifikasikan sebagai kantuk.
    """

    LABEL_TERJAGA = 'TERJAGA'
    LABEL_MENGANTUK = 'MENGANTUK'
    LABEL_MATA_TERTUTUP = 'MATA_TERTUTUP'
    LABEL_MENGUAP = 'MENGUAP'

    def __init__(self, model_path=None, ear_thresh=0.21, mar_thresh=0.56):
        self.ear_thresh = ear_thresh
        self.mar_thresh = mar_thresh
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.rich_model = None
        self.rich_scaler = None
        self.rich_features = None
        self.model_type = 'geometric_baseline'
        self.model_name = 'Aturan Geometris (Baseline)'

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def load_model(self, model_path):
        """Memuat model kustom dari disk (.joblib atau .pt)."""
        if not os.path.exists(model_path):
            print(f"[DMS Classifier] File model {model_path} tidak ditemukan. Menggunakan baseline.")
            return False

        try:
            if model_path.endswith('.joblib') or model_path.endswith('.pkl'):
                bundle = joblib.load(model_path)
                if isinstance(bundle, dict):
                    self.model = bundle.get('model')
                    self.scaler = bundle.get('scaler')
                    self.rich_model = bundle.get('rich_model')
                    self.rich_scaler = bundle.get('rich_scaler')
                    self.rich_features = bundle.get('rich_features')
                    self.model_name = bundle.get('name', 'Scikit-Learn Classifier')
                else:
                    self.model = bundle
                    self.scaler = None
                    self.rich_model = None
                    self.rich_scaler = None
                    self.rich_features = None
                    self.model_name = 'Scikit-Learn Classifier'

                self.model_type = 'sklearn'
                self.model_path = model_path
                # Gunakan 1 thread saat inferensi single-frame agar tidak terkena overhead thread-pool (~60ms -> ~7ms)
                if self.model is not None and hasattr(self.model, 'n_jobs'):
                    self.model.n_jobs = 1
                print(f"[DMS Classifier] Model Scikit-Learn berhasil dimuat: {self.model_name}")
                return True

            elif model_path.endswith('.pt') or model_path.endswith('.pth'):
                import torch
                checkpoint = torch.load(model_path, map_location='cpu')
                self.model = checkpoint.get('model_state_dict', checkpoint)
                self.scaler = checkpoint.get('scaler', None)
                self.model_name = checkpoint.get('name', 'PyTorch Neural Network')
                self.model_type = 'pytorch'
                self.model_path = model_path
                print(f"[DMS Classifier] Model PyTorch berhasil dimuat: {self.model_name}")
                return True
        except Exception as e:
            print(f"[DMS Classifier] Gagal memuat model {model_path}: {e}. Kembali ke baseline.")
            self.model = None
            self.model_type = 'geometric_baseline'
            return False

    def _predict_sklearn_probs(self, features_vector):
        """Menjalankan inferensi model Scikit-Learn (1 pass) dan mengembalikan (pred_label, drowsy_proba, yawn_proba, max_proba)."""
        X = np.array(features_vector, dtype=np.float32).reshape(1, -1)
        if self.scaler is not None:
            X = self.scaler.transform(X)

        drowsy_proba = 0.0
        yawn_proba = 0.0
        max_proba = 0.5

        if hasattr(self.model, 'predict_proba'):
            probas = self.model.predict_proba(X)[0]
            classes = getattr(self.model, 'classes_', [])
            best_idx = int(np.argmax(probas))
            pred_label = str(classes[best_idx]).upper() if len(classes) > best_idx else str(best_idx)
            max_proba = float(probas[best_idx])
            for idx, cls_obj in enumerate(classes):
                cls_name = str(cls_obj).upper()
                if 'MENGANTUK' in cls_name or 'DROWSY' in cls_name or 'CLOSED' in cls_name or cls_name == '1':
                    drowsy_proba = max(drowsy_proba, float(probas[idx]))
                elif 'MENGUAP' in cls_name or 'YAWN' in cls_name or cls_name == '2':
                    yawn_proba = max(yawn_proba, float(probas[idx]))
        else:
            pred = self.model.predict(X)[0]
            pred_label = str(pred).upper()

        return pred_label, drowsy_proba, yawn_proba, max_proba

    def predict(self, features_dict):
        """
        Melakukan prediksi kondisi driver berdasarkan hasil ekstraksi fitur.
        """
        if not features_dict.get('face_detected', False):
            return {
                'status': 'WAJAH_TIDAK_TERDETEKSI',
                'drowsy_score': 0.0,
                'is_drowsy': False,
                'is_yawning': False,
                'method': self.model_name
            }

        ear_avg = float(features_dict.get('ear_avg', 0.0))
        ear_left = float(features_dict.get('ear_left', ear_avg))
        ear_right = float(features_dict.get('ear_right', ear_avg))
        ear_3d_avg = float(features_dict.get('ear_3d_avg', ear_avg))
        ear_3d_left = float(features_dict.get('ear_3d_left', ear_left))
        ear_3d_right = float(features_dict.get('ear_3d_right', ear_right))
        mar = float(features_dict.get('mar', 0.0))
        pitch = float(features_dict.get('pitch', 0.0))
        yaw = float(features_dict.get('yaw', 0.0))
        gaze_v = float(features_dict.get('gaze_v', 0.5))

        has_blendshapes = bool(features_dict.get('has_blendshapes', False))
        blink_left = float(features_dict.get('blink_left', 0.0))
        blink_right = float(features_dict.get('blink_right', 0.0))
        blink_min = min(blink_left, blink_right)
        blink_avg = (blink_left + blink_right) / 2.0
        blink_diff = abs(blink_left - blink_right)
        jaw_open = float(features_dict.get('jaw_open', 0.0))
        look_down = float(features_dict.get('look_down', 0.0))

        features_vector = features_dict.get('features_vector', [])

        # 1. Inferensi ML Scikit-Learn sebagai sinyal dasar (jika tersedia)
        ml_pred_label = ''
        ml_drowsy_proba = 0.0
        ml_max_proba = 0.0
        has_ml = (self.model_type == 'sklearn' and self.model is not None and len(features_vector) > 0)

        if has_ml:
            try:
                ml_pred_label, ml_drowsy_proba, _, ml_max_proba = self._predict_sklearn_probs(features_vector)
            except Exception as e:
                print(f"[DMS Classifier] Error inferensi model: {e}. Menggunakan fallback.")
                has_ml = False

        # 2. Deteksi Menguap (gabungan MAR geometris + jawOpen neural)
        ml_says_yawn = ('YAWN' in ml_pred_label or 'MENGUAP' in ml_pred_label)
        is_yawning = (mar >= self.mar_thresh) or (has_blendshapes and jaw_open >= 0.45) or (
            ml_says_yawn and (mar >= 0.48 or (has_blendshapes and jaw_open >= 0.35))
        )

        max_ear_2d = max(ear_left, ear_right)
        max_ear_3d = max(ear_3d_left, ear_3d_right)

        # 3. Mode Multi-Modal Akurasi Tinggi (saat MediaPipe neural blendshapes & 3D EAR tersedia)
        if has_blendshapes:
            # Kedip satu mata (wink) / oklusi unilateral bukan kantuk
            is_single_eye_wink = (
                (blink_diff >= 0.22 and blink_min < 0.40 and max_ear_3d >= 0.13) or
                (max_ear_2d >= 0.23 and blink_min < 0.42)
            )
            # Tatapan melirik ke bawah (iris terlihat di bawah) dengan mata masih terbuka
            is_gaze_peeking_down = (gaze_v < 0.28 and look_down >= 0.42 and blink_min < 0.50)

            if is_single_eye_wink:
                is_drowsy = False
            elif is_yawning:
                # Saat menguap, pipi terangkat sehingga mata menyempit alami; hanya kantuk jika terpejam rapat
                is_drowsy = (blink_min >= 0.62 and ear_3d_avg <= 0.11)
            elif pitch >= 12.0 or abs(yaw) >= 18.0 or is_gaze_peeking_down:
                # Zona distraksi (menunduk / menoleh): EAR 2D/3D turun akibat perspektif kelopak mata!
                # Wajib konfirmasi penutupan mata neural bilateral yang tegas agar distraksi tidak dianggap ngantuk.
                is_drowsy = (blink_min >= 0.58 and ear_3d_avg <= 0.125)
            else:
                # Kepala menghadap lurus ke depan:
                strong_blink = (blink_min >= 0.50 and ear_3d_avg <= 0.155)
                # Dukungan kabin gelap / mata sayu berat saat kepala tegak
                low_light_drowsy = (
                    ear_3d_avg <= 0.165 and max_ear_3d < 0.19 and
                    (blink_avg >= 0.36 or (blink_avg >= 0.26 and ml_drowsy_proba >= 0.55))
                )
                is_drowsy = strong_blink or low_light_drowsy

            if not is_drowsy:
                drowsy_score = 0.0
            else:
                ear_component = max(0.0, min(1.0, (0.18 - ear_3d_avg) / 0.12))
                raw_score = max(blink_min, 0.5 * blink_avg + 0.5 * ear_component, ml_drowsy_proba if ml_drowsy_proba > 0 else 0.0)
                drowsy_score = round(float(max(0.50, min(1.0, raw_score))), 3)

            status = self.LABEL_MENGANTUK if is_drowsy else (self.LABEL_MENGUAP if is_yawning else self.LABEL_TERJAGA)
            return {
                'status': status,
                'drowsy_score': drowsy_score,
                'is_drowsy': is_drowsy,
                'is_yawning': is_yawning,
                'method': self.model_name
            }

        # 4. Mode Kompatibilitas Scikit-Learn / Baseline Geometris (saat blendshapes tidak disertakan, mis. unit test)
        if has_ml:
            is_drowsy = ('MENGANTUK' in ml_pred_label or 'DROWSY' in ml_pred_label or 'CLOSED' in ml_pred_label or ml_pred_label == '1')

            # Proteksi fisiologis bilateral & distraksi
            if ear_avg >= 0.20 or max_ear_2d >= 0.21:
                is_drowsy = False
            elif is_yawning and ear_avg > 0.12:
                is_drowsy = False
            elif (pitch >= 12.0 or abs(yaw) >= 18.0) and ear_avg > 0.13:
                is_drowsy = False
            elif ear_avg <= 0.16 and max_ear_2d < 0.18 and abs(yaw) < 18.0 and pitch < 12.0 and not is_yawning:
                is_drowsy = True

            score_val = max(ml_drowsy_proba, ml_max_proba) if is_drowsy else 0.0
            drowsy_score = round(float(score_val), 3) if is_drowsy else 0.0
            status = self.LABEL_MENGANTUK if is_drowsy else (self.LABEL_MENGUAP if is_yawning else self.LABEL_TERJAGA)

            return {
                'status': status,
                'drowsy_score': drowsy_score,
                'is_drowsy': is_drowsy,
                'is_yawning': is_yawning,
                'method': self.model_name
            }

        # 5. Fallback Heuristik Baseline Geometris Murni
        is_eyes_closed = (ear_avg < self.ear_thresh) and (max_ear_2d < 0.20) and not is_yawning
        if not is_eyes_closed:
            drowsy_score = 0.0
        else:
            if ear_avg <= 0.10:
                drowsy_score = 1.0
            else:
                drowsy_score = max(0.0, min(1.0, (self.ear_thresh - ear_avg) / (self.ear_thresh - 0.10)))

        if is_eyes_closed and is_yawning:
            status = self.LABEL_MENGANTUK
        elif is_eyes_closed:
            status = self.LABEL_MATA_TERTUTUP
        elif is_yawning:
            status = self.LABEL_MENGUAP
        else:
            status = self.LABEL_TERJAGA

        return {
            'status': status,
            'drowsy_score': round(float(drowsy_score), 3),
            'is_drowsy': is_eyes_closed,
            'is_yawning': is_yawning,
            'method': self.model_name
        }
