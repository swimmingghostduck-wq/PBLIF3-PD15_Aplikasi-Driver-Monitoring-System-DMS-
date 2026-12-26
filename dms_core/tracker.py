import time


class DrowsinessTracker:
    """
    Pelacak status kewaspadaan pengemudi dan manajemen durasi kondisi berbahaya.
    Memenuhi kebutuhan:
    - FR-05: Deteksi kondisi pengemudi mengantuk
    - FR-06: Deteksi pengemudi tidak fokus / menoleh ke samping / menunduk terlalu lama
    - NFR-03: Memberikan peringatan dalam waktu maksimal 3 detik
    - Smart Lifecycle: 1 insiden = 1 snapshot bukti awal + akumulasi durasi berkelanjutan
    - Fast Recovery: Alarm langsung padam seketika pengemudi fokus kembali ke jalan
    - Grace Window & Anti-Cross-Contamination: Dropout sesaat tidak memutus insiden aktif,
      dan distraksi menunduk/menoleh tidak memicu alarm kantuk palsu.
    """

    def __init__(self,
                 drowsy_consec_frames=10,
                 distraction_consec_frames=18,
                 yaw_threshold=23.0,
                 pitch_threshold=18.0):
        self.drowsy_consec_frames = drowsy_consec_frames
        self.distraction_consec_frames = distraction_consec_frames
        self.yaw_threshold = yaw_threshold
        self.pitch_threshold = pitch_threshold
        self.reset()

    def reset(self):
        """Mereset seluruh state pelacakan untuk sesi kamera baru."""
        self.closed_eyes_frames = 0
        self.yawn_frames = 0
        self.distraction_frames = 0
        self.no_face_frames = 0

        self.closed_eyes_start_time = 0.0
        self.distraction_start_time = 0.0
        self.yawn_start_time = 0.0

        self.smooth_yaw = 0.0
        self.smooth_pitch = 0.0
        self.last_yaw = 0.0
        self.last_pitch = 0.0
        self.last_direction = 'Tengah'
        self.is_gaze_forward = True
        self._has_pose_init = False

        self.is_alarm_active = False
        self.alarm_type = None
        self.alarm_message = ''

        self.active_incident = None
        self.incident_start_time = 0.0
        self.post_incident_cooldown = 4.0
        self.incident_cooldown_until = 0.0
        self.active_log_id = None

        self.total_drowsy_events = 0
        self.total_distraction_events = 0
        self.total_yawn_events = 0

    def update(self, features_dict, prediction_dict):
        """
        Memperbarui status tracker pada setiap frame video.
        Mengembalikan dictionary berisi status alarm, siklus insiden, dan metrik real-time.
        """
        current_time = time.time()
        should_record_event = False
        new_event_type = None
        event_phase = None
        incident_duration = 0.0

        # 1. Periksa apakah wajah terdeteksi
        if not features_dict.get('face_detected', False):
            self.no_face_frames += 1

            was_really_turning = (self.distraction_frames >= 1) or (abs(self.last_yaw) >= self.yaw_threshold)
            was_really_nodding = (self.distraction_frames >= 1) or (self.last_pitch >= self.pitch_threshold)

            if was_really_turning or was_really_nodding:
                self.distraction_frames += 1
                if self.distraction_start_time == 0.0:
                    self.distraction_start_time = current_time

                # Perlahan redam pose terakhir jika wajah hilang sangat lama
                if self.no_face_frames > 15:
                    self.last_yaw *= 0.90
                    self.last_pitch *= 0.90

                if self.distraction_frames >= self.distraction_consec_frames:
                    self.is_alarm_active = True
                    self.alarm_type = 'TIDAK_FOKUS'
                    if was_really_nodding and not was_really_turning:
                        self.alarm_message = 'PERINGATAN: Terlalu Lama Menunduk! Tetap Fokus Menatap Jalan!'
                    else:
                        direction = self.last_direction if self.last_direction in ['Kanan', 'Kiri'] else 'Samping'
                        self.alarm_message = f'PERINGATAN: Terlalu Lama Menoleh ke {direction}! Fokus Menatap Jalan!'

                    if self.active_incident is None and current_time > self.incident_cooldown_until:
                        self.active_incident = 'tidak_fokus'
                        self.incident_start_time = current_time - (self.distraction_consec_frames / 12.0)
                        self.total_distraction_events += 1
                        should_record_event = True
                        new_event_type = 'tidak_fokus'
                        event_phase = 'start'
                    elif self.active_incident == 'tidak_fokus':
                        event_phase = 'ongoing'
                        new_event_type = 'tidak_fokus'

                    incident_duration = max(1.5, current_time - self.incident_start_time) if self.incident_start_time > 0 else 2.0
                    return self._build_status(features_dict, prediction_dict, should_record_event, new_event_type, event_phase, incident_duration)

            if self.no_face_frames >= self.distraction_consec_frames:
                self.is_alarm_active = True
                self.alarm_type = 'WAJAH_HILANG'
                self.alarm_message = 'PERINGATAN: Wajah Pengemudi Tidak Terdeteksi! Menghadap ke Jalan!'
                if self.active_incident is None and current_time > self.incident_cooldown_until:
                    self.active_incident = 'tidak_fokus'
                    self.incident_start_time = current_time - (self.distraction_consec_frames / 12.0)
                    self.total_distraction_events += 1
                    should_record_event = True
                    new_event_type = 'tidak_fokus'
                    event_phase = 'start'
                elif self.active_incident == 'tidak_fokus':
                    event_phase = 'ongoing'
                    new_event_type = 'tidak_fokus'
                incident_duration = max(1.5, current_time - self.incident_start_time) if self.incident_start_time > 0 else 2.0
            else:
                # Grace window 3 frame untuk drop-out sesaat agar insiden aktif tidak langsung putus
                if self.no_face_frames <= 3 and self.active_incident is not None:
                    event_phase = 'ongoing'
                    new_event_type = self.active_incident
                    incident_duration = max(1.5, current_time - self.incident_start_time) if self.incident_start_time > 0 else 2.0
                else:
                    self.is_alarm_active = False
                    self.alarm_type = None
                    self.alarm_message = 'Mencari posisi wajah pengemudi...'
                    if self.active_incident is not None:
                        event_phase = 'end'
                        new_event_type = self.active_incident
                        self.incident_cooldown_until = current_time + self.post_incident_cooldown
                        self.active_incident = None

                    if self.incident_start_time > 0:
                        incident_duration = max(1.5, current_time - self.incident_start_time)
                        if event_phase == 'end':
                            self.incident_start_time = 0.0
                    else:
                        incident_duration = 2.0

            return self._build_status(features_dict, prediction_dict, should_record_event, new_event_type, event_phase, incident_duration)

        # Wajah terdeteksi normal
        self.no_face_frames = 0
        yaw = float(features_dict.get('yaw', 0.0))
        pitch = float(features_dict.get('pitch', 0.0))
        is_drowsy_pred = bool(prediction_dict.get('is_drowsy', False))
        is_yawning_pred = bool(prediction_dict.get('is_yawning', False))

        # Cek arah pandangan mata (Iris Gaze Priority)
        is_gaze_forward = features_dict.get('is_gaze_forward', None)
        if is_gaze_forward is None:
            is_gaze_forward = (abs(yaw) < 20.0 and abs(pitch) < 18.0)
        self.is_gaze_forward = bool(is_gaze_forward)

        # EMA filter pada pose kepala (alpha=0.55 agar responsif saat kepala menoleh atau kembali lurus)
        if not self._has_pose_init:
            self.smooth_yaw = yaw
            self.smooth_pitch = pitch
            self._has_pose_init = True
        else:
            alpha = 0.55
            self.smooth_yaw = alpha * yaw + (1.0 - alpha) * self.smooth_yaw
            self.smooth_pitch = alpha * pitch + (1.0 - alpha) * self.smooth_pitch

        self.last_yaw = self.smooth_yaw
        self.last_pitch = self.smooth_pitch

        # 2. Evaluasi Distraksi (Prioritas orientasi kepala ekstrem + arah tatapan iris)
        # Jika sudut kepala ekstrem (menunduk >= pitch_threshold, mendongak <= -20, atau menoleh >= 32),
        # tetap dihitung tidak fokus meskipun iris tampak di tengah kelopak mata.
        head_extreme = (
            abs(self.smooth_yaw) >= 32.0 or
            self.smooth_pitch >= self.pitch_threshold or
            self.smooth_pitch <= -20.0
        )

        if self.is_gaze_forward and not head_extreme:
            self.last_direction = 'Tengah'
            is_distracted = False
        else:
            if self.smooth_yaw >= self.yaw_threshold:
                self.last_direction = 'Kanan'
                is_distracted = True
            elif self.smooth_yaw <= -self.yaw_threshold:
                self.last_direction = 'Kiri'
                is_distracted = True
            elif self.smooth_pitch >= self.pitch_threshold:
                self.last_direction = 'Bawah (Menunduk)'
                is_distracted = True
            elif self.smooth_pitch <= -20.0:
                self.last_direction = 'Atas'
                is_distracted = True
            elif not self.is_gaze_forward:
                # Mata melirik / menunduk ke bawah tanpa putaran kepala besar
                gaze_v = float(features_dict.get('gaze_v', 0.5))
                if gaze_v < 0.28 or self.smooth_pitch >= 10.0:
                    self.last_direction = 'Bawah (Menunduk)'
                elif float(features_dict.get('gaze_h', 0.5)) > 0.65:
                    self.last_direction = 'Kiri'
                elif float(features_dict.get('gaze_h', 0.5)) < 0.35:
                    self.last_direction = 'Kanan'
                else:
                    self.last_direction = 'Samping'
                is_distracted = True
            else:
                self.last_direction = 'Tengah'
                is_distracted = False

        if is_distracted:
            self.distraction_frames += 1
            if self.distraction_start_time == 0.0:
                self.distraction_start_time = current_time
        else:
            # FAST RECOVERY: Pengemudi sudah menghadap & fokus ke depan
            self.distraction_frames = 0
            self.distraction_start_time = 0.0

        # 3. Evaluasi Kantuk / Mata Tertutup (dengan proteksi agar distraksi tidak membajak alarm kantuk)
        in_distraction_pose = (
            abs(self.smooth_yaw) >= 20.0 or
            self.smooth_pitch >= 15.0 or
            self.smooth_pitch <= -18.0
        )

        if is_drowsy_pred:
            # Jika kepala sedang jelas menoleh/menunduk jauh, hanya akui kantuk bila mata benar-benar tertutup
            # (classifier sudah memverifikasi neural blink; namun bila tidak ada blendshapes, cegah balapan)
            if in_distraction_pose and not features_dict.get('has_blendshapes', False):
                self.closed_eyes_frames = max(0, self.closed_eyes_frames - 1)
                if self.closed_eyes_frames == 0:
                    self.closed_eyes_start_time = 0.0
            else:
                self.closed_eyes_frames += 1
                if self.closed_eyes_start_time == 0.0:
                    self.closed_eyes_start_time = current_time
        else:
            self.closed_eyes_frames = 0
            self.closed_eyes_start_time = 0.0

        # 4. Evaluasi Menguap
        if is_yawning_pred:
            self.yawn_frames += 1
            if self.yawn_start_time == 0.0:
                self.yawn_start_time = current_time
        else:
            self.yawn_frames = max(0, self.yawn_frames - 2)
            if self.yawn_frames == 0:
                self.yawn_start_time = 0.0

        # 5. Evaluasi Ambang Batas Peringatan (Alarm Triggers & Smart Lifecycle)
        is_drowsy_time_met = (
            self.closed_eyes_start_time > 0 and
            (current_time - self.closed_eyes_start_time) >= 1.1 and
            self.closed_eyes_frames >= 4
        )
        is_distraction_time_met = (
            self.distraction_start_time > 0 and
            (current_time - self.distraction_start_time) >= 2.2 and
            self.distraction_frames >= 7
        )

        # A. TIDAK FOKUS diprioritaskan jika pengemudi aktif terdistraksi & mata tidak sedang terpejam kuat
        distract_alarm_ready = (
            (self.distraction_frames >= self.distraction_consec_frames or is_distraction_time_met)
            and is_distracted
            and self.last_direction != 'Tengah'
        )
        drowsy_alarm_ready = (self.closed_eyes_frames >= self.drowsy_consec_frames or is_drowsy_time_met)

        if drowsy_alarm_ready and (not is_distracted or is_drowsy_pred):
            self.is_alarm_active = True
            self.alarm_type = 'KANTUK'
            self.alarm_message = 'BAHAYA: Anda Terdeteksi Mengantuk! Segera Buka Mata!'

            if self.active_incident is None and current_time > self.incident_cooldown_until:
                self.active_incident = 'kantuk'
                self.incident_start_time = current_time - (self.drowsy_consec_frames / 12.0)
                self.total_drowsy_events += 1
                should_record_event = True
                new_event_type = 'kantuk'
                event_phase = 'start'
            elif self.active_incident == 'kantuk':
                event_phase = 'ongoing'
                new_event_type = 'kantuk'

        elif distract_alarm_ready:
            self.is_alarm_active = True
            self.alarm_type = 'TIDAK_FOKUS'
            if 'Bawah' in self.last_direction:
                self.alarm_message = 'PERINGATAN: Terlalu Lama Menunduk! Tetap Fokus Menatap Jalan!'
            elif self.last_direction in ['Kanan', 'Kiri']:
                self.alarm_message = f'PERINGATAN: Terlalu Lama Menoleh ke {self.last_direction}! Fokus Menatap Jalan!'
            else:
                self.alarm_message = f'PERINGATAN: Tetap Fokus Menatap Jalan! ({self.last_direction})'

            if self.active_incident is None and current_time > self.incident_cooldown_until:
                self.active_incident = 'tidak_fokus'
                self.incident_start_time = current_time - (self.distraction_consec_frames / 12.0)
                self.total_distraction_events += 1
                should_record_event = True
                new_event_type = 'tidak_fokus'
                event_phase = 'start'
            elif self.active_incident == 'tidak_fokus':
                event_phase = 'ongoing'
                new_event_type = 'tidak_fokus'

        elif self.yawn_frames >= 10:
            self.is_alarm_active = True
            self.alarm_type = 'MENGUAP'
            self.alarm_message = 'Peringatan: Terdeteksi Menguap Berulang Kali, Pertimbangkan Istirahat.'

            if self.active_incident is None and current_time > self.incident_cooldown_until:
                self.active_incident = 'menguap'
                self.incident_start_time = current_time - (self.yawn_frames / 12.0)
                self.total_yawn_events += 1
                should_record_event = True
                new_event_type = 'menguap'
                event_phase = 'start'
            elif self.active_incident == 'menguap':
                event_phase = 'ongoing'
                new_event_type = 'menguap'

        else:
            self.is_alarm_active = False
            self.alarm_type = None
            self.alarm_message = 'Kondisi Pengemudi: Waspada & Fokus'

            if self.active_incident is not None:
                event_phase = 'end'
                new_event_type = self.active_incident
                self.incident_cooldown_until = current_time + self.post_incident_cooldown
                self.active_incident = None

        if self.incident_start_time > 0:
            incident_duration = max(1.5, current_time - self.incident_start_time)
            if event_phase == 'end':
                self.incident_start_time = 0.0
        else:
            incident_duration = 2.0

        return self._build_status(features_dict, prediction_dict, should_record_event, new_event_type, event_phase, incident_duration)

    def _build_status(self, features_dict, prediction_dict, should_record_event, new_event_type, event_phase=None, incident_duration=2.0):
        """Menyusun struktur data status komprehensif untuk dirender di UI dan dicatat di database."""
        warning_frame_thresh = max(3, int(self.distraction_consec_frames * 0.55))

        # Filter Kedipan Normal (Blink Debounce): 1-2 frame diabaikan
        is_normal_blink = (self.closed_eyes_frames <= 2)

        if self.is_alarm_active:
            status_label = self.alarm_type
        elif not is_normal_blink and self.closed_eyes_frames >= 3:
            status_label = 'MENGANTUK'
        elif self.distraction_frames >= warning_frame_thresh:
            status_label = 'TIDAK_FOKUS'
        elif self.no_face_frames >= warning_frame_thresh:
            status_label = 'TIDAK_FOKUS'
        elif prediction_dict.get('is_yawning', False) or self.yawn_frames >= 6:
            status_label = 'MENGUAP'
        else:
            status_label = 'TERJAGA'

        current_time = time.time()
        if is_normal_blink or self.closed_eyes_start_time == 0.0:
            drowsy_progress = 0
            drowsy_score = 0.0
        else:
            time_pct = int(((current_time - self.closed_eyes_start_time) / 1.1) * 100) if self.closed_eyes_start_time > 0 else 0
            frame_pct = int(((self.closed_eyes_frames - 2) / max(1, self.drowsy_consec_frames - 2)) * 100)
            drowsy_progress = min(100, max(frame_pct, time_pct))
            drowsy_score = round(drowsy_progress / 100.0, 2)

        if self.distraction_frames == 0 or self.last_direction == 'Tengah':
            distraction_progress = 0
        else:
            distract_time_pct = int(((current_time - self.distraction_start_time) / 2.2) * 100) if self.distraction_start_time > 0 else 0
            distract_frame_pct = int((self.distraction_frames / max(1, self.distraction_consec_frames)) * 100)
            distraction_progress = min(100, max(distract_frame_pct, distract_time_pct))

        return {
            'is_alarm_active': self.is_alarm_active,
            'alarm_type': self.alarm_type,
            'alarm_message': self.alarm_message,
            'closed_eyes_frames': self.closed_eyes_frames,
            'distraction_frames': self.distraction_frames,
            'yawn_frames': self.yawn_frames,
            'drowsy_progress': drowsy_progress,
            'distraction_progress': distraction_progress,
            'total_drowsy_events': self.total_drowsy_events,
            'total_distraction_events': self.total_distraction_events,
            'total_yawn_events': self.total_yawn_events,
            'should_record_event': should_record_event,
            'new_event_type': new_event_type,
            'event_phase': event_phase,
            'incident_duration': round(incident_duration, 1),
            'status_label': status_label,
            'drowsy_score': drowsy_score,
            'method': prediction_dict.get('method', 'Baseline')
        }
