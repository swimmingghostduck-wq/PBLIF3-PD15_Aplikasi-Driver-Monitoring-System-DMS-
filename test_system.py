import os
import sys

# Auto-switch ke virtual environment jika dijalankan langsung dengan Python global
ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
_VENV_PY = os.path.join(ROOT_DIR, 'venv', 'Scripts', 'python.exe')
if not os.path.exists(_VENV_PY):
    _VENV_PY = os.path.join(ROOT_DIR, 'venv', 'bin', 'python')
if os.path.exists(_VENV_PY) and os.path.abspath(sys.executable).lower() != os.path.abspath(_VENV_PY).lower():
    import subprocess
    sys.exit(subprocess.run([_VENV_PY] + sys.argv).returncode)

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import unittest
import base64
import numpy as np
import cv2

class TestDMSSystem(unittest.TestCase):
    """Pengujian Unit dan Integrasi Otomatis untuk Seluruh Modul DMS."""

    def test_01_imports(self):
        """Memastikan semua pustaka dan modul kustom dapat diimpor tanpa kendala."""
        import cv2
        import mediapipe
        import sklearn
        import torch
        import flask
        import pymysql
        from dms_core.detector import FaceLandmarkDetector
        from dms_core.classifier import DrowsinessClassifier
        from dms_core.tracker import DrowsinessTracker
        from training_suite.dataset_loader import DatasetLoader
        from training_suite.train_sklearn import train_model
        from app import create_app
        self.assertTrue(True)

    def test_02_database_init(self):
        """Memastikan inisialisasi tabel dan akun default berhasil."""
        from init_db import init_database
        from app import create_app
        from app.models import User
        init_database()
        app = create_app()
        with app.app_context():
            admin = User.query.filter_by(username='admin').first()
            driver = User.query.filter((User.username == 'apri') | (User.username == 'driver')).first()
            nayla = User.query.filter_by(username='nayla').first()
            self.assertIsNotNone(admin)
            self.assertIsNotNone(driver)
            self.assertIsNotNone(nayla)
            self.assertTrue(admin.check_password('admin123'))
            self.assertTrue(driver.check_password('driver123'))
            self.assertTrue(nayla.check_password('driver123'))

    def test_03_detector_synthetic_frame(self):
        """Memastikan FaceLandmarkDetector menangani frame kosong & frame gambar dengan aman."""
        from dms_core.detector import FaceLandmarkDetector
        detector = FaceLandmarkDetector()
        
        empty_res = detector.process_frame(None)
        self.assertFalse(empty_res['face_detected'])

        black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        res = detector.process_frame(black_frame)
        self.assertFalse(res['face_detected'])
        self.assertEqual(res['ear_avg'], 0.0)

    def test_04_dataset_loader(self):
        """Memastikan DatasetLoader mampu menghasilkan dataset fisiologis dan normalisasi."""
        from training_suite.dataset_loader import DatasetLoader
        loader = DatasetLoader()
        df = loader.generate_synthetic_baseline_dataset(samples_per_class=50)
        self.assertEqual(len(df), 125)
        self.assertIn('label', df.columns)

        X_train, X_test, y_train, y_test, scaler = loader.load_data()
        self.assertTrue(X_train.shape[0] > 0)
        self.assertEqual(X_train.shape[1], 10)

    def test_05_train_and_evaluate_model(self):
        """Memastikan pipeline training Machine Learning menghasilkan akurasi >= 80% (NFR-05)."""
        from training_suite.train_sklearn import train_model
        from training_suite.evaluate import evaluate_model
        model_path, acc = train_model(model_type='rf')
        self.assertTrue(os.path.exists(model_path))
        self.assertGreaterEqual(acc, 80.0, f"Akurasi ({acc}%) harus memenuhi standar NFR-05 (>= 80%)")

        evaluate_model()
        cm_path = os.path.join(ROOT_DIR, 'models', 'confusion_matrix.png')
        self.assertTrue(os.path.exists(cm_path))

    def test_06_classifier_inference(self):
        """Memastikan classifier memuat model hasil training dan memprediksi status dengan tepat."""
        from dms_core.classifier import DrowsinessClassifier
        model_path = os.path.join(ROOT_DIR, 'models', 'trained_model.joblib')
        clf = DrowsinessClassifier(model_path=model_path)
        self.assertEqual(clf.model_type, 'sklearn')

        mock_drowsy_features = {
            'face_detected': True,
            'ear_avg': 0.12,
            'mar': 0.30,
            'features_vector': [0.12, 0.12, 0.12, 0.30, 0.0, 0.0, 0.0, 0.0, 0.4, 0.0]
        }
        pred = clf.predict(mock_drowsy_features)
        self.assertTrue(pred['is_drowsy'])

    def test_07_tracker_consecutive_frames(self):
        """Memastikan DrowsinessTracker memicu alarm jika mata tertutup melampaui ambang batas."""
        from dms_core.tracker import DrowsinessTracker
        tracker = DrowsinessTracker(drowsy_consec_frames=5)
        
        mock_features = {'face_detected': True, 'yaw': 0.0, 'pitch': 0.0}
        mock_pred = {'is_drowsy': True, 'is_yawning': False, 'status': 'MENGANTUK'}

        # Uji kedipan singkat (frame 1): status harus tetap TERJAGA dan alarm tidak aktif
        blink_status = tracker.update(mock_features, mock_pred)
        self.assertFalse(blink_status['is_alarm_active'])
        self.assertEqual(blink_status['status_label'], 'TERJAGA')

        for _ in range(3):
            status = tracker.update(mock_features, mock_pred)
            self.assertFalse(status['is_alarm_active'])

        status = tracker.update(mock_features, mock_pred)
        self.assertTrue(status['is_alarm_active'])
        self.assertEqual(status['alarm_type'], 'KANTUK')

    def test_07b_distraction_and_head_pose(self):
        """Memastikan estimasi pose kepala (solvePnP) dan deteksi distraksi bekerja presisi."""
        from dms_core.detector import FaceLandmarkDetector
        from dms_core.tracker import DrowsinessTracker
        import numpy as np

        det = FaceLandmarkDetector()
        # Mock 6 titik wajah posisi menatap lurus
        landmarks_pixel = {
            1: (320, 240),
            199: (320, 360),
            33: (240, 180),
            263: (400, 180),
            61: (260, 300),
            291: (380, 300)
        }
        pitch, yaw, roll = det.estimate_head_pose(landmarks_pixel, (480, 640))
        # Sudut menatap lurus harus mendekati 0 derajat (< 5 deg), bebas flip roll +/-180 deg
        self.assertLess(abs(pitch), 5.0)
        self.assertLess(abs(yaw), 5.0)
        self.assertLess(abs(roll), 5.0)

        # Uji konvensi tanda: menunduk -> pitch positif (+), menoleh kanan -> yaw positif (+)
        down_pts = {1: (320, 275), 199: (320, 365), 33: (240, 180), 263: (400, 180), 61: (265, 305), 291: (375, 305)}
        p_down, _, r_down = det.estimate_head_pose(down_pts, (480, 640))
        self.assertGreater(p_down, 10.0)
        self.assertLess(abs(r_down), 5.0)

        # Uji tracker saat menoleh ke kanan (> 22 deg)
        tracker = DrowsinessTracker(distraction_consec_frames=2)
        distracted_features = {'face_detected': True, 'yaw': 30.0, 'pitch': -5.0}
        pred_normal = {'is_drowsy': False, 'is_yawning': False, 'status': 'TERJAGA'}
        tracker.update(distracted_features, pred_normal)
        status = tracker.update(distracted_features, pred_normal)
        self.assertTrue(status['is_alarm_active'])
        self.assertEqual(status['alarm_type'], 'TIDAK_FOKUS')
        self.assertIn('Kanan', status['alarm_message'])

        # Uji saat menoleh terlalu jauh (profil samping) sehingga face_detected = False
        tracker2 = DrowsinessTracker(distraction_consec_frames=2)
        tracker2.update({'face_detected': True, 'yaw': 35.0, 'pitch': 0.0}, pred_normal)
        status_side = tracker2.update({'face_detected': False}, pred_normal)
        self.assertTrue(status_side['is_alarm_active'])
        self.assertEqual(status_side['alarm_type'], 'TIDAK_FOKUS')
        self.assertIn('Kanan', status_side['alarm_message'])

        # Uji saat kembali fokus menatap jalan
        focus_features = {'face_detected': True, 'yaw': 2.0, 'pitch': 0.0}
        tracker.update(focus_features, pred_normal)
        status = tracker.update(focus_features, pred_normal)
        self.assertFalse(status['is_alarm_active'])

        # Uji tracker saat menunduk (melihat ponsel / bawah)
        tracker_nod = DrowsinessTracker(distraction_consec_frames=2)
        nod_features = {'face_detected': True, 'yaw': 0.0, 'pitch': 25.0}
        tracker_nod.update(nod_features, pred_normal)
        status_nod = tracker_nod.update(nod_features, pred_normal)
        self.assertTrue(status_nod['is_alarm_active'])
        self.assertEqual(status_nod['alarm_type'], 'TIDAK_FOKUS')
        self.assertIn('Menunduk', status_nod['alarm_message'])

        # Uji saat wajah benar-benar tidak terdeteksi
        tracker_noface = DrowsinessTracker(distraction_consec_frames=2)
        tracker_noface.update({'face_detected': False}, pred_normal)
        status_nf = tracker_noface.update({'face_detected': False}, pred_normal)
        self.assertTrue(status_nf['is_alarm_active'])
        self.assertEqual(status_nf['alarm_type'], 'WAJAH_HILANG')

        # Uji saat kepala miring/menggaruk kepala tetapi mata tetap fokus ke jalan
        tracker_gaze = DrowsinessTracker(distraction_consec_frames=5)
        scratch_features = {'face_detected': True, 'yaw': 26.0, 'pitch': 15.0, 'is_gaze_forward': True}
        for _ in range(5):
            status_scratch = tracker_gaze.update(scratch_features, pred_normal)
        self.assertFalse(status_scratch['is_alarm_active'])
        self.assertEqual(status_scratch['status_label'], 'TERJAGA')

    def test_08_flask_redirects_to_laravel(self):
        """Memastikan rute web lama pada Flask otomatis mengalihkan (HTTP 302) ke Web Laravel."""
        from app import create_app
        app = create_app()
        app.config['TESTING'] = True
        client = app.test_client()

        r_login = client.get('/auth/login', headers={'Accept': 'text/html'})
        self.assertEqual(r_login.status_code, 302)
        self.assertIn('http://127.0.0.1:8000/login', r_login.headers.get('Location'))

        r_reg = client.get('/auth/register', headers={'Accept': 'text/html'})
        self.assertEqual(r_reg.status_code, 302)
        self.assertIn('http://127.0.0.1:8000/register', r_reg.headers.get('Location'))

        r_admin = client.get('/admin/dashboard', headers={'Accept': 'text/html'})
        self.assertEqual(r_admin.status_code, 302)
        self.assertIn('http://127.0.0.1:8000/admin/dashboard', r_admin.headers.get('Location'))

        r_driver = client.get('/driver/monitor', headers={'Accept': 'text/html'})
        self.assertEqual(r_driver.status_code, 302)
        self.assertIn('http://127.0.0.1:8000/driver/monitor', r_driver.headers.get('Location'))

    def test_09_process_frame_endpoint(self):
        """Memastikan endpoint /driver/process_frame menerima base64 frame dari browser dan merespons JSON."""
        from app import create_app
        app = create_app()
        app.config['TESTING'] = True
        client = app.test_client()

        # Siapkan gambar uji frame
        test_img = np.zeros((480, 640, 3), dtype=np.uint8)
        _, buf = cv2.imencode('.jpg', test_img)
        b64_data = 'data:image/jpeg;base64,' + base64.b64encode(buf).decode('utf-8')

        res = client.post('/driver/process_frame', json={'image': b64_data, 'driver_id': 1})
        self.assertEqual(res.status_code, 200)
        json_data = res.get_json()
        self.assertTrue(json_data['success'])
        self.assertIn('face_detected', json_data)
        self.assertIn('ear_avg', json_data)
        self.assertIn('status_label', json_data)

    def test_10_blink_filter_and_monocular_gaze(self):
        """Memastikan filter kedipan alami (debouncing) dan pelacakan tatapan monokular adaptif berjalan akurat."""
        from dms_core.classifier import DrowsinessClassifier
        from dms_core.tracker import DrowsinessTracker
        from dms_core.detector import FaceLandmarkDetector
        import os

        # 1. Uji Monocular Gaze: saat 1 mata tertutup dan 1 mata terbuka menatap lurus
        det = FaceLandmarkDetector()
        mock_landmarks = [(0, 0)] * 478
        mock_landmarks[33] = (100, 100)
        mock_landmarks[133] = (150, 100)
        mock_landmarks[468] = (125, 100)  # iris kiri tepat di tengah (ratio 0.50)

        mock_landmarks[362] = (200, 100)
        mock_landmarks[263] = (250, 100)
        mock_landmarks[473] = (202, 100)  # iris kanan terpejam/terdistorsi di sudut (ratio ~0.04)

        # Jika mata kanan terpejam (ear_right = 0.08) dan mata kiri terbuka (ear_left = 0.28)
        gaze_h, is_forward = det.calculate_gaze_ratio(mock_landmarks, ear_left=0.28, ear_right=0.08, yaw=0.0, pitch=0.0)
        self.assertTrue(is_forward, "Gaze harus tetap fokus lurus ke depan dengan mengandalkan mata yang terbuka")
        self.assertAlmostEqual(gaze_h, 0.50, delta=0.05)

        # 2. Uji Classifier: tutup satu mata tidak boleh diprediksi MENGANTUK
        model_path = os.path.join(ROOT_DIR, 'models', 'trained_model.joblib')
        clf = DrowsinessClassifier(model_path=model_path)
        one_eye_features = {
            'face_detected': True,
            'ear_left': 0.28,
            'ear_right': 0.06,
            'ear_avg': 0.17,
            'mar': 0.20,
            'features_vector': [0.28, 0.06, 0.17, 0.20, 0.0, 0.0, 0.0, 0.22, 0.85, 0.0]
        }
        pred = clf.predict(one_eye_features)
        self.assertFalse(pred['is_drowsy'], "Tutup 1 mata tidak boleh dianggap kantuk bilateral")
        self.assertEqual(pred['drowsy_score'], 0.0, "Skor kantuk harus 0.0 saat salah satu mata terjaga")

        # 3. Uji Tracker: kedipan normal (frame 1-2) harus 0% skor kantuk, dan buka mata langsung reset instan ke 0%
        tracker = DrowsinessTracker(drowsy_consec_frames=7)
        normal_face = {'face_detected': True, 'yaw': 0.0, 'pitch': 0.0}
        drowsy_pred = {'is_drowsy': True, 'is_yawning': False, 'status': 'MENGANTUK'}
        awake_pred = {'is_drowsy': False, 'is_yawning': False, 'status': 'TERJAGA'}

        # Frame 1 kedipan
        st1 = tracker.update(normal_face, drowsy_pred)
        self.assertEqual(st1['drowsy_progress'], 0)
        self.assertEqual(st1['drowsy_score'], 0.0)
        self.assertEqual(st1['status_label'], 'TERJAGA')

        # Frame 2 kedipan
        st2 = tracker.update(normal_face, drowsy_pred)
        self.assertEqual(st2['drowsy_progress'], 0)
        self.assertEqual(st2['drowsy_score'], 0.0)
        self.assertEqual(st2['status_label'], 'TERJAGA')

        # Frame 3 (mulai terindikasi kantuk > 2 frame)
        st3 = tracker.update(normal_face, drowsy_pred)
        self.assertGreater(st3['drowsy_progress'], 0)
        self.assertEqual(st3['status_label'], 'MENGANTUK')

        # Saat buka mata (frame berikutnya terjaga) -> pemulihan instan ke 0%
        st_awake = tracker.update(normal_face, awake_pred)
        self.assertEqual(st_awake['drowsy_progress'], 0, "Progres harus langsung 0 saat mata terbuka")
        self.assertEqual(st_awake['drowsy_score'], 0.0, "Skor harus langsung 0.0 saat mata terbuka")
        self.assertEqual(st_awake['status_label'], 'TERJAGA')

    def test_11_distraction_does_not_trigger_drowsiness(self):
        """Memastikan menunduk, menoleh, menguap, dan kedip 1 mata tidak salah jadi alarm KANTUK."""
        from dms_core.detector import FaceLandmarkDetector
        from dms_core.classifier import DrowsinessClassifier
        from dms_core.tracker import DrowsinessTracker

        det = FaceLandmarkDetector()
        clf = DrowsinessClassifier(model_path=os.path.join(ROOT_DIR, 'models', 'trained_model.joblib'))

        # 1. Distraksi menunduk dengan mata terbuka (snapshot asli kasus user)
        down_snap = os.path.join(ROOT_DIR, 'app', 'static', 'snapshots', 'alert_drv2_kantuk_20261220_130509_421.jpg')
        if os.path.exists(down_snap):
            r = det.process_frame(cv2.imread(down_snap))
            pr = clf.predict(r)
            self.assertTrue(r['face_detected'])
            self.assertGreater(r['pitch'], 12.0)
            self.assertLess(abs(r['roll']), 15.0)
            self.assertFalse(pr['is_drowsy'], "Menunduk dengan mata terbuka tidak boleh diprediksi MENGANTUK")

            trk = DrowsinessTracker(drowsy_consec_frames=10, distraction_consec_frames=5, pitch_threshold=18.0)
            for _ in range(6):
                st = trk.update(r, pr)
            self.assertTrue(st['is_alarm_active'])
            self.assertEqual(st['alarm_type'], 'TIDAK_FOKUS')

        # 2. Menguap tidak boleh salah jadi KANTUK meski mata menyempit
        yawn_snap = os.path.join(ROOT_DIR, 'app', 'static', 'snapshots', 'alert_drv2_kantuk_20261112_193254_429.jpg')
        if os.path.exists(yawn_snap):
            r = det.process_frame(cv2.imread(yawn_snap))
            pr = clf.predict(r)
            self.assertTrue(pr['is_yawning'])
            self.assertFalse(pr['is_drowsy'])
            self.assertEqual(pr['status'], 'MENGUAP')

        # 3. Kondisi benar-benar tidur harus tetap terdeteksi MENGANTUK + grace window saat drop sesaat
        sleep_snap = os.path.join(ROOT_DIR, 'app', 'static', 'snapshots', 'alert_drv2_kantuk_20261220_130419_780.jpg')
        if os.path.exists(sleep_snap):
            r = det.process_frame(cv2.imread(sleep_snap))
            pr = clf.predict(r)
            self.assertTrue(pr['is_drowsy'])
            trk = DrowsinessTracker(drowsy_consec_frames=5, distraction_consec_frames=18)
            for _ in range(5):
                st = trk.update(r, pr)
            self.assertTrue(st['is_alarm_active'])
            self.assertEqual(st['alarm_type'], 'KANTUK')
            # 2 frame drop-out tidak boleh memutus active_incident
            st_drop = trk.update({'face_detected': False}, clf.predict({'face_detected': False}))
            self.assertEqual(trk.active_incident, 'kantuk')
            self.assertEqual(st_drop['event_phase'], 'ongoing')
            trk.reset()
            self.assertIsNone(trk.active_incident)
            self.assertEqual(trk.closed_eyes_frames, 0)

    def test_12_robust_detection_lowlight_and_profile(self):
        """Memastikan multi-pass detector mendeteksi wajah pada cahaya sangat gelap dan profil samping."""
        from dms_core.detector import FaceLandmarkDetector

        det = FaceLandmarkDetector()
        sample = os.path.join(ROOT_DIR, 'app', 'static', 'snapshots', 'alert_drv2_kantuk_20261102_194754_481.jpg')
        if os.path.exists(sample):
            img = cv2.imread(sample)
            dark = np.clip(img.astype(np.float32) * 0.15, 0, 255).astype(np.uint8)
            res_dark = det.process_frame(dark)
            self.assertTrue(res_dark['face_detected'], "Wajah pada frame sangat gelap harus tetap terdeteksi")

        for fname in ['kaggle_alert_50.jpg', 'kaggle_alert_151.jpg']:
            fpath = os.path.join(ROOT_DIR, 'dataset', 'raw_images', 'TERJAGA', fname)
            if os.path.exists(fpath):
                res_prof = det.process_frame(cv2.imread(fpath))
                self.assertTrue(res_prof['face_detected'], f"Wajah profil samping {fname} harus terdeteksi")

if __name__ == '__main__':
    unittest.main()
