import os
import math
import threading
import urllib.request
import cv2
import numpy as np


class FaceLandmarkDetector:
    """
    Pendeteksi Wajah dan Ekstraksi Landmark menggunakan MediaPipe.
    Mendukung MediaPipe 1.x (mp.tasks.vision.FaceLandmarker) dan versi legacy.
    Fitur utama:
    - Multi-pass adaptive face detection (raw -> CLAHE/gamma low-light -> border padding)
    - EAR 2D & 3D (kompensasi perspektif saat kepala menoleh/menunduk)
    - MAR (Mouth Aspect Ratio) untuk deteksi menguap
    - Head Pose 3D akurat via facial transformation matrix / solvePnP bebas-flip
    - Neural Face Blendshapes (eyeBlink, jawOpen, eyeLookDown, eyeSquint)
    - Pelacakan Gaze horizontal & vertikal (Iris Gaze Tracking)
    """

    # Indeks landmark MediaPipe Face Mesh (468/478 titik)
    LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]

    # Indeks kelopak atas/bawah untuk pelacakan iris vertikal
    LEFT_EYE_VERT = (159, 145)
    RIGHT_EYE_VERT = (386, 374)

    MOUTH_TOP_BOTTOM = (13, 14)
    MOUTH_LEFT_RIGHT = (78, 308)
    MOUTH_VERTICAL_2 = (82, 312)
    MOUTH_VERTICAL_3 = (87, 317)

    # Model 3D wajah dalam koordinat kamera OpenCV (+X kanan, +Y bawah, +Z menjauh ke dalam layar).
    # Hidung paling dekat kamera (Z=0), mata/mulut/dagu lebih dalam (+Z > 0) agar bebas ambiguitas cheirality.
    MODEL_POINTS_3D = np.array([
        (0.0, 0.0, 0.0),          # Hidung (Nose tip) - 1
        (0.0, 330.0, 65.0),       # Dagu (Chin) - 199
        (-225.0, -170.0, 135.0),  # Sudut mata kiri (di gambar) - 33
        (225.0, -170.0, 135.0),   # Sudut mata kanan (di gambar) - 263
        (-150.0, 150.0, 125.0),   # Sudut mulut kiri - 61
        (150.0, 150.0, 125.0)     # Sudut mulut kanan - 291
    ], dtype=np.float64)

    POSE_LANDMARK_IDX = [1, 199, 33, 263, 61, 291]

    # Pre-computed LUT gamma untuk percepatan pemulihan frame gelap (< 0.5 ms)
    _GAMMA_LUT = np.array(
        [np.clip(((i / 255.0) ** 0.62) * 255.0, 0, 255) for i in range(256)],
        dtype=np.uint8
    )

    def __init__(self, model_asset_path=None):
        import mediapipe as mp
        self.mp = mp
        self.use_tasks_api = False
        self.landmarker = None
        self.legacy_mesh = None
        self._lock = threading.Lock()
        self._clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))

        # Tentukan path model task
        if model_asset_path is None:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
            model_asset_path = os.path.join(base_dir, 'models', 'face_landmarker.task')
            if not os.path.exists(model_asset_path):
                alt_path = os.path.join(base_dir, 'face_landmarker.task')
                if os.path.exists(alt_path):
                    model_asset_path = alt_path

        # 1. Coba inisialisasi menggunakan MediaPipe 1.x Tasks API (Modern)
        if hasattr(mp, 'tasks') and hasattr(mp.tasks, 'vision'):
            try:
                if not os.path.exists(model_asset_path):
                    print(f"[*] Mengunduh model face_landmarker.task ke: {model_asset_path}")
                    os.makedirs(os.path.dirname(model_asset_path), exist_ok=True)
                    url = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
                    urllib.request.urlretrieve(url, model_asset_path)

                BaseOptions = mp.tasks.BaseOptions
                FaceLandmarker = mp.tasks.vision.FaceLandmarker
                FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
                VisionRunningMode = mp.tasks.vision.RunningMode

                options = FaceLandmarkerOptions(
                    base_options=BaseOptions(model_asset_path=model_asset_path),
                    running_mode=VisionRunningMode.IMAGE,
                    num_faces=1,
                    min_face_detection_confidence=0.22,
                    min_face_presence_confidence=0.22,
                    min_tracking_confidence=0.22,
                    output_face_blendshapes=True,
                    output_facial_transformation_matrixes=True
                )
                self.landmarker = FaceLandmarker.create_from_options(options)
                self.use_tasks_api = True
            except Exception as e:
                print(f"[WARN] Inisialisasi MediaPipe Tasks gagal: {e}. Mencoba fallback...")

        # 2. Coba fallback ke MediaPipe legacy solutions (jika tersedia)
        if not self.use_tasks_api and hasattr(mp, 'solutions') and hasattr(mp.solutions, 'face_mesh'):
            try:
                self.legacy_mesh = mp.solutions.face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.25,
                    min_tracking_confidence=0.25
                )
            except Exception as e:
                print(f"[WARN] Inisialisasi legacy face_mesh gagal: {e}")

    @staticmethod
    def _euclidean_dist(p1, p2):
        """Menghitung jarak Euclidean antara dua titik (x, y) atau (x, y, z)."""
        if len(p1) >= 3 and len(p2) >= 3:
            return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2 + (p1[2] - p2[2]) ** 2)
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def calculate_ear(self, eye_points):
        """
        Menghitung Eye Aspect Ratio (EAR) sesuai formula Soukupova & Cech:
        EAR = (|p2 - p6| + |p3 - p5|) / (2 * |p1 - p4|)
        """
        vertical_1 = self._euclidean_dist(eye_points[1], eye_points[5])
        vertical_2 = self._euclidean_dist(eye_points[2], eye_points[4])
        horizontal = self._euclidean_dist(eye_points[0], eye_points[3])

        if horizontal == 0:
            return 0.0
        return (vertical_1 + vertical_2) / (2.0 * horizontal)

    def calculate_mar(self, landmarks_pixel):
        """
        Menghitung Mouth Aspect Ratio (MAR):
        Rasio bukaan vertikal mulut terhadap lebar horizontal bibir.
        """
        top_bottom = self._euclidean_dist(
            landmarks_pixel[self.MOUTH_TOP_BOTTOM[0]],
            landmarks_pixel[self.MOUTH_TOP_BOTTOM[1]]
        )
        v2 = self._euclidean_dist(
            landmarks_pixel[self.MOUTH_VERTICAL_2[0]],
            landmarks_pixel[self.MOUTH_VERTICAL_2[1]]
        )
        v3 = self._euclidean_dist(
            landmarks_pixel[self.MOUTH_VERTICAL_3[0]],
            landmarks_pixel[self.MOUTH_VERTICAL_3[1]]
        )
        horizontal = self._euclidean_dist(
            landmarks_pixel[self.MOUTH_LEFT_RIGHT[0]],
            landmarks_pixel[self.MOUTH_LEFT_RIGHT[1]]
        )

        if horizontal == 0:
            return 0.0
        return (top_bottom + v2 + v3) / (2.0 * horizontal)

    @staticmethod
    def _euler_from_rmat(rmat):
        """
        Dekomposisi sudut Euler bersih (derajat) dari matriks rotasi 3x3:
        - pitch > 0 : Menunduk (ke bawah), pitch < 0 : Mendongak (ke atas)
        - yaw > 0   : Menoleh Kanan, yaw < 0 : Menoleh Kiri
        - roll      : Kemiringan kepala (~0 saat tegak)
        """
        sy = math.sqrt(rmat[0, 0] ** 2 + rmat[1, 0] ** 2)
        if sy > 1e-6:
            pitch = math.degrees(math.atan2(rmat[2, 1], rmat[2, 2]))
            yaw = math.degrees(math.atan2(-rmat[2, 0], sy))
            roll = math.degrees(math.atan2(rmat[1, 0], rmat[0, 0]))
        else:
            pitch = math.degrees(math.atan2(-rmat[1, 2], rmat[1, 1]))
            yaw = math.degrees(math.atan2(-rmat[2, 0], sy))
            roll = 0.0
        return float(pitch), float(yaw), float(roll)

    def estimate_head_pose(self, landmarks_pixel, image_shape):
        """
        Estimasi orientasi kepala pengemudi (Pitch, Yaw, Roll) dalam derajat
        menggunakan Perspective-n-Point (cv2.solvePnP) dengan inisialisasi Z > 0
        agar bebas dari pembalikan cheirality +/-180 derajat.
        """
        h, w = image_shape[:2]

        image_points = np.array([
            landmarks_pixel[idx][:2] for idx in self.POSE_LANDMARK_IDX
        ], dtype=np.float64)

        focal_length = float(w)
        center = (w / 2.0, h / 2.0)
        camera_matrix = np.array([
            [focal_length, 0.0, center[0]],
            [0.0, focal_length, center[1]],
            [0.0, 0.0, 1.0]
        ], dtype=np.float64)

        dist_coeffs = np.zeros((4, 1), dtype=np.float64)
        rvec0 = np.zeros((3, 1), dtype=np.float64)
        tvec0 = np.array([[0.0], [0.0], [1800.0]], dtype=np.float64)

        success, rvec, tvec = cv2.solvePnP(
            self.MODEL_POINTS_3D,
            image_points,
            camera_matrix,
            dist_coeffs,
            rvec=rvec0,
            tvec=tvec0,
            useExtrinsicGuess=True,
            flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success or float(tvec[2, 0]) <= 0.0:
            success, rvec, tvec = cv2.solvePnP(
                self.MODEL_POINTS_3D,
                image_points,
                camera_matrix,
                dist_coeffs,
                flags=cv2.SOLVEPNP_SQPNP
            )

        if not success:
            return 0.0, 0.0, 0.0

        rmat, _ = cv2.Rodrigues(rvec)
        return self._euler_from_rmat(rmat)

    def _enhance_low_light(self, frame):
        """Meningkatkan kontras dan pencahayaan frame gelap/backlight untuk pemulihan deteksi wajah."""
        work = frame
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if float(gray.mean()) < 95.0:
            work = cv2.LUT(frame, self._GAMMA_LUT)
        lab = cv2.cvtColor(work, cv2.COLOR_BGR2LAB)
        l_chan, a_chan, b_chan = cv2.split(lab)
        l_enhanced = self._clahe.apply(l_chan)
        return cv2.cvtColor(cv2.merge((l_enhanced, a_chan, b_chan)), cv2.COLOR_LAB2BGR)

    def _run_tasks_detect(self, bgr_img):
        """Menjalankan inferensi MediaPipe Tasks secara thread-safe."""
        rgb = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
        mp_image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        with self._lock:
            return self.landmarker.detect(mp_image)

    def calculate_gaze_metrics(self, landmarks_pixel, ear_left=None, ear_right=None,
                               yaw=0.0, pitch=0.0, look_down=None, blink_min=None,
                               blink_left=None, blink_right=None):
        """
        Menghitung rasio arah pandangan mata horizontal (gaze_h) dan vertikal (gaze_v).
        Mendukung pelacakan monokular adaptif dan deteksi tatapan menunduk ke bawah.
        """
        if len(landmarks_pixel) < 478:
            return 0.50, 0.50, True

        p33 = landmarks_pixel[33]
        p133 = landmarks_pixel[133]
        p468 = landmarks_pixel[468]

        p362 = landmarks_pixel[362]
        p263 = landmarks_pixel[263]
        p473 = landmarks_pixel[473]

        left_width = max(1, abs(p133[0] - p33[0]))
        right_width = max(1, abs(p263[0] - p362[0]))

        left_h = max(0.0, min(1.0, (p468[0] - min(p33[0], p133[0])) / left_width))
        right_h = max(0.0, min(1.0, (p473[0] - min(p362[0], p263[0])) / right_width))

        # Rasio vertikal iris (hanya dihitung bila titik kelopak atas-bawah valid)
        l_top, l_bot = landmarks_pixel[self.LEFT_EYE_VERT[0]], landmarks_pixel[self.LEFT_EYE_VERT[1]]
        r_top, r_bot = landmarks_pixel[self.RIGHT_EYE_VERT[0]], landmarks_pixel[self.RIGHT_EYE_VERT[1]]

        left_v_valid = (l_top != (0, 0) and l_bot != (0, 0) and abs(l_bot[1] - l_top[1]) >= 2)
        right_v_valid = (r_top != (0, 0) and r_bot != (0, 0) and abs(r_bot[1] - r_top[1]) >= 2)

        left_v = ((p468[1] - min(l_top[1], l_bot[1])) / abs(l_bot[1] - l_top[1])) if left_v_valid else 0.50
        right_v = ((p473[1] - min(r_top[1], r_bot[1])) / abs(r_bot[1] - r_top[1])) if right_v_valid else 0.50

        if blink_left is not None and blink_right is not None:
            left_open = (blink_left < 0.55)
            right_open = (blink_right < 0.55)
        else:
            left_open = (ear_left is None) or (ear_left >= 0.16)
            right_open = (ear_right is None) or (ear_right >= 0.16)

        if left_open and right_open:
            gaze_h = round((left_h + right_h) / 2.0, 3)
            gaze_v = round((left_v + right_v) / 2.0, 3) if (left_v_valid and right_v_valid) else 0.50
            horiz_ok = (0.33 <= gaze_h <= 0.67)
            vert_ok = (not (left_v_valid and right_v_valid)) or (gaze_v >= 0.22)
            if (left_v_valid and right_v_valid) and pitch >= 14.0 and gaze_v < 0.28:
                vert_ok = False
            # Jika iris menatap jauh ke bawah disertai sinyal look_down tinggi namun mata tidak terpejam rapat
            if look_down is not None and blink_min is not None:
                if look_down >= 0.55 and gaze_v < 0.30 and blink_min < 0.52:
                    vert_ok = False
            is_gaze_forward = bool(horiz_ok and vert_ok)
        elif left_open and not right_open:
            gaze_h = round(float(left_h), 3)
            gaze_v = round(float(left_v), 3) if left_v_valid else 0.50
            is_gaze_forward = bool((0.33 <= gaze_h <= 0.67) and ((not left_v_valid) or gaze_v >= 0.20))
        elif right_open and not left_open:
            gaze_h = round(float(right_h), 3)
            gaze_v = round(float(right_v), 3) if right_v_valid else 0.50
            is_gaze_forward = bool((0.33 <= gaze_h <= 0.67) and ((not right_v_valid) or gaze_v >= 0.20))
        else:
            # Kedua mata menyempit/terpejam: tentukan fokus dari orientasi kepala
            gaze_h = 0.50
            gaze_v = 0.50
            is_gaze_forward = bool(abs(yaw) < 18.0 and -16.0 < pitch < 14.0)

        return float(gaze_h), float(gaze_v), is_gaze_forward

    def calculate_gaze_ratio(self, landmarks_pixel, ear_left=None, ear_right=None, yaw=0.0, pitch=0.0):
        """Antarmuka kompatibel yang mengembalikan (gaze_h, is_gaze_forward)."""
        gaze_h, _, is_gaze_forward = self.calculate_gaze_metrics(
            landmarks_pixel, ear_left=ear_left, ear_right=ear_right, yaw=yaw, pitch=pitch
        )
        return gaze_h, is_gaze_forward

    def process_frame(self, frame):
        """
        Memproses 1 frame video kamera secara komprehensif dengan pemulihan multi-tahap:
        Pass 1: Deteksi langsung pada frame asli
        Pass 2: Pemulihan low-light/kontras (CLAHE + Gamma) jika Pass 1 gagal
        Pass 3: Pemulihan border padding (wajah dekat/profil samping ekstrem) jika Pass 2 gagal
        """
        if frame is None:
            return {
                'face_detected': False,
                'status_message': 'Frame kosong'
            }

        h, w = frame.shape[:2]
        raw_landmarks = None
        blendshapes = {}
        transform_matrix = None
        coord_offset_x = 0
        coord_offset_y = 0
        coord_w = w
        coord_h = h
        detection_pass = 0

        # 1. Deteksi via MediaPipe Tasks API (Multi-Pass)
        if self.use_tasks_api and self.landmarker is not None:
            try:
                detection_result = self._run_tasks_detect(frame)
                if detection_result.face_landmarks:
                    raw_landmarks = detection_result.face_landmarks[0]
                    detection_pass = 1
                elif float(frame.std()) >= 3.0:
                    # Pass 2: Pemulihan kondisi gelap / backlight
                    enhanced = self._enhance_low_light(frame)
                    detection_result = self._run_tasks_detect(enhanced)
                    if detection_result.face_landmarks:
                        raw_landmarks = detection_result.face_landmarks[0]
                        detection_pass = 2
                    else:
                        # Pass 3: Pemulihan wajah terlalu dekat / di tepi / menoleh ekstrem via border padding simetris
                        pad = max(32, int(min(h, w) * 0.167))
                        pad_y, pad_x = pad, pad
                        padded = cv2.copyMakeBorder(
                            enhanced, pad_y, pad_y, pad_x, pad_x,
                            cv2.BORDER_CONSTANT, value=(0, 0, 0)
                        )
                        detection_result = self._run_tasks_detect(padded)
                        if detection_result.face_landmarks:
                            raw_landmarks = detection_result.face_landmarks[0]
                            coord_offset_x = pad_x
                            coord_offset_y = pad_y
                            coord_w = w + 2 * pad_x
                            coord_h = h + 2 * pad_y
                            detection_pass = 3

                if raw_landmarks is not None:
                    if getattr(detection_result, 'face_blendshapes', None):
                        blendshapes = {
                            b.category_name: float(b.score)
                            for b in detection_result.face_blendshapes[0]
                        }
                    if getattr(detection_result, 'facial_transformation_matrixes', None):
                        transform_matrix = detection_result.facial_transformation_matrixes[0]
            except Exception as e:
                print(f"[FaceLandmarkDetector] Error Tasks detect: {e}")

        # 2. Deteksi via MediaPipe Legacy Solutions (jika Tasks tidak tersedia)
        elif self.legacy_mesh is not None:
            try:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb_frame.flags.writeable = False
                with self._lock:
                    res = self.legacy_mesh.process(rgb_frame)
                if res.multi_face_landmarks:
                    raw_landmarks = res.multi_face_landmarks[0].landmark
                    detection_pass = 1
            except Exception as e:
                print(f"[FaceLandmarkDetector] Error Legacy detect: {e}")

        if raw_landmarks is None:
            return {
                'face_detected': False,
                'status_message': 'Wajah tidak terdeteksi',
                'ear_left': 0.0,
                'ear_right': 0.0,
                'ear_avg': 0.0,
                'ear_3d_left': 0.0,
                'ear_3d_right': 0.0,
                'ear_3d_avg': 0.0,
                'mar': 0.0,
                'pitch': 0.0,
                'yaw': 0.0,
                'roll': 0.0,
                'gaze_h': 0.50,
                'gaze_v': 0.50,
                'is_gaze_forward': False,
                'has_blendshapes': False,
                'blink_left': 0.0,
                'blink_right': 0.0,
                'blink_min': 0.0,
                'blink_avg': 0.0,
                'squint_avg': 0.0,
                'look_down': 0.0,
                'jaw_open': 0.0,
                'detection_pass': 0,
                'features_vector': []
            }

        # Konversi koordinat (mengembalikan offset padding jika berasal dari Pass 3)
        landmarks_pixel = [
            (
                int(round(pt.x * coord_w - coord_offset_x)),
                int(round(pt.y * coord_h - coord_offset_y))
            )
            for pt in raw_landmarks
        ]
        landmarks_3d = [
            (
                float(pt.x * coord_w - coord_offset_x),
                float(pt.y * coord_h - coord_offset_y),
                float(pt.z * coord_w)
            )
            for pt in raw_landmarks
        ]

        # Ekstraksi titik mata kiri dan kanan (2D untuk overlay & EAR standar, 3D untuk kompensasi sudut)
        left_eye_pts = [landmarks_pixel[i] for i in self.LEFT_EYE_IDX]
        right_eye_pts = [landmarks_pixel[i] for i in self.RIGHT_EYE_IDX]
        left_eye_3d = [landmarks_3d[i] for i in self.LEFT_EYE_IDX]
        right_eye_3d = [landmarks_3d[i] for i in self.RIGHT_EYE_IDX]

        ear_left = self.calculate_ear(left_eye_pts)
        ear_right = self.calculate_ear(right_eye_pts)
        ear_avg = (ear_left + ear_right) / 2.0

        ear_3d_left = self.calculate_ear(left_eye_3d)
        ear_3d_right = self.calculate_ear(right_eye_3d)
        ear_3d_avg = (ear_3d_left + ear_3d_right) / 2.0

        # Ekstraksi bukaan mulut (MAR)
        mar = self.calculate_mar(landmarks_pixel)

        # Ekstraksi pose kepala (Pitch, Yaw, Roll)
        # Prioritaskan matriks transformasi 3D MediaPipe; gunakan solvePnP yang sudah dikalibrasi sebagai fallback
        if transform_matrix is not None:
            angles, _, _, _, _, _ = cv2.RQDecomp3x3(transform_matrix[:3, :3])
            pitch = float(angles[0])
            yaw = float(-angles[1])
            roll = float(angles[2])
        else:
            pitch, yaw, roll = self.estimate_head_pose(landmarks_pixel, (h, w))

        # Ekstraksi sinyal neural Face Blendshapes
        has_blendshapes = len(blendshapes) > 0
        blink_left = blendshapes.get('eyeBlinkLeft', 0.0)
        blink_right = blendshapes.get('eyeBlinkRight', 0.0)
        blink_min = min(blink_left, blink_right)
        blink_avg = (blink_left + blink_right) / 2.0
        squint_avg = (blendshapes.get('eyeSquintLeft', 0.0) + blendshapes.get('eyeSquintRight', 0.0)) / 2.0
        look_down = (blendshapes.get('eyeLookDownLeft', 0.0) + blendshapes.get('eyeLookDownRight', 0.0)) / 2.0
        jaw_open = blendshapes.get('jawOpen', 0.0)

        # Ekstraksi arah pandangan mata (Iris Gaze Adaptif 2D: horizontal + vertikal)
        gaze_h, gaze_v, is_gaze_forward = self.calculate_gaze_metrics(
            landmarks_pixel,
            ear_left=ear_left,
            ear_right=ear_right,
            yaw=yaw,
            pitch=pitch,
            look_down=look_down if has_blendshapes else None,
            blink_min=blink_min if has_blendshapes else None,
            blink_left=blink_left if has_blendshapes else None,
            blink_right=blink_right if has_blendshapes else None
        )

        eye_diff = abs(ear_left - ear_right)
        ear_mar_ratio = ear_avg / (mar + 1e-6)
        yaw_abs = abs(yaw)

        features_vector = [
            ear_left, ear_right, ear_avg, mar,
            pitch, yaw, roll, eye_diff, ear_mar_ratio, yaw_abs
        ]

        xs = [pt[0] for pt in landmarks_pixel]
        ys = [pt[1] for pt in landmarks_pixel]
        bbox = (max(0, min(xs)), max(0, min(ys)), min(w, max(xs)), min(h, max(ys)))

        return {
            'face_detected': True,
            'status_message': 'Wajah terdeteksi normal',
            'landmarks_pixel': landmarks_pixel,
            'left_eye_pts': left_eye_pts,
            'right_eye_pts': right_eye_pts,
            'ear_left': round(ear_left, 4),
            'ear_right': round(ear_right, 4),
            'ear_avg': round(ear_avg, 4),
            'ear_3d_left': round(ear_3d_left, 4),
            'ear_3d_right': round(ear_3d_right, 4),
            'ear_3d_avg': round(ear_3d_avg, 4),
            'mar': round(mar, 4),
            'pitch': round(pitch, 2),
            'yaw': round(yaw, 2),
            'roll': round(roll, 2),
            'gaze_h': gaze_h,
            'gaze_v': gaze_v,
            'is_gaze_forward': is_gaze_forward,
            'has_blendshapes': has_blendshapes,
            'blink_left': round(blink_left, 4),
            'blink_right': round(blink_right, 4),
            'blink_min': round(blink_min, 4),
            'blink_avg': round(blink_avg, 4),
            'squint_avg': round(squint_avg, 4),
            'look_down': round(look_down, 4),
            'jaw_open': round(jaw_open, 4),
            'detection_pass': detection_pass,
            'features_vector': features_vector,
            'bbox': bbox
        }
