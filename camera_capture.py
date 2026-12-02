import cv2
import mediapipe as mp
import socketio
import time

# ─── CONFIG ───────────────────────────────────────────────
SERVER_URL   = 'http://localhost:5555'   # ← LOCAL
SEND_FPS     = 30
SMOOTHING    = 0.5

# ─── CONFIG CAMÉRA IVCAM ──────────────────────────────────
# IVCam s'installe comme une caméra virtuelle. Il faut trouver son index.
# Lance le script find_camera_index() en bas de ce fichier si tu ne connais
# pas encore l'index correspondant à IVCam sur ta machine.
IVCAM_INDEX = 1          # ← confirmé : index 1 = IVCam (flux [LIVE] détecté)
USE_DSHOW   = True       # True sur Windows (recommandé avec IVCam), False sur Mac/Linux
                         # Si l'image reste corrompue (bruit/bandes noires), essaie
                         # cv2.CAP_MSMF à la place de cv2.CAP_DSHOW dans open_ivcam()

# ─── SOCKET.IO ────────────────────────────────────────────
sio = socketio.Client(reconnection=True)

@sio.event
def connect():
    print("✅ Connecté au serveur")

@sio.event
def disconnect():
    print("❌ Déconnecté")

# ─── MEDIAPIPE ────────────────────────────────────────────
mp_pose    = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_styles  = mp.solutions.drawing_styles

JOINT_MAP = {
    0:  "nose",
    11: "left_shoulder",
    12: "right_shoulder",
    13: "left_elbow",
    14: "right_elbow",
    15: "left_wrist",
    16: "right_wrist",
    23: "left_hip",
    24: "right_hip",
    25: "left_knee",
    26: "right_knee",
    27: "left_ankle",
    28: "right_ankle",
}

RENAME = {
    "nose":        "head",
    "left_wrist":  "left_hand",
    "right_wrist": "right_hand",
    "left_ankle":  "left_foot",
    "right_ankle": "right_foot",
}

prev_joints = {}

def smooth(name, new_val):
    if name not in prev_joints:
        prev_joints[name] = new_val
        return new_val
    p = prev_joints[name]
    s = {
        "x": p["x"] * SMOOTHING + new_val["x"] * (1 - SMOOTHING),
        "y": p["y"] * SMOOTHING + new_val["y"] * (1 - SMOOTHING),
        "z": p["z"] * SMOOTHING + new_val["z"] * (1 - SMOOTHING),
    }
    prev_joints[name] = s
    return s

def normalize_landmarks(landmarks):
    lm = landmarks.landmark

    l_hip = lm[23]
    r_hip = lm[24]
    l_sho = lm[11]
    r_sho = lm[12]

    cx = (l_hip.x + r_hip.x) / 2
    cy = (l_hip.y + r_hip.y) / 2

    shoulder_y  = (l_sho.y + r_sho.y) / 2
    body_height = abs(cy - shoulder_y)
    scale       = 1.0 / (body_height + 1e-6)

    joints = {}
    for idx, name in JOINT_MAP.items():
        pt = lm[idx]
        raw = {
            "x": -(pt.x - cx) * scale,
            "y": -(pt.y - cy) * scale,
            "z":  pt.z * scale * 0.5,
        }
        final_name        = RENAME.get(name, name)
        joints[final_name] = smooth(final_name, raw)

    return joints

def open_ivcam():
    """
    Ouvre la caméra IVCam à partir de l'index configuré.
    Essaie d'abord l'index configuré, puis parcourt les index 0-4
    en secours si celui-ci ne fonctionne pas.
    """
    backend = cv2.CAP_DSHOW if USE_DSHOW else cv2.CAP_ANY

    cap = cv2.VideoCapture(IVCAM_INDEX, backend)
    if cap.isOpened():
        ret, _ = cap.read()
        if ret:
            print(f"📷 Caméra IVCam ouverte sur l'index {IVCAM_INDEX}")
            return cap
        cap.release()

    print(f"⚠️ Index {IVCAM_INDEX} indisponible, recherche automatique...")
    for i in range(5):
        cap = cv2.VideoCapture(i, backend)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                print(f"📷 Caméra trouvée automatiquement à l'index {i} (vérifie que c'est bien IVCam)")
                return cap
            cap.release()

    return None

def main():
    try:
        sio.connect(SERVER_URL)
    except Exception as e:
        print(f"❌ Erreur connexion : {e}")
        print("👉 Vérifie que server.py tourne sur le port 5555")
        return

    cap = open_ivcam()
    if cap is None:
        print("❌ Impossible d'ouvrir la caméra IVCam")
        print("👉 Vérifie que l'app iVCam est lancée et connectée (téléphone + PC sur le même réseau ou via USB)")
        return

    # NOTE: forcer une résolution ici peut casser la négociation de format
    # avec IVCam et produire une image corrompue (bruit + bandes noires).
    # On force plutôt le codec MJPG, généralement bien supporté par IVCam.
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    # Si l'image reste corrompue, commente la ligne ci-dessus et laisse
    # la caméra dans sa résolution/format natif sans rien forcer.

    frame_interval = 1.0 / SEND_FPS
    last_send      = 0

    with mp_pose.Pose(
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
        model_complexity=1,
        smooth_landmarks=True,
    ) as pose:

        print("📷 Caméra active — appuie sur Q pour quitter")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("⚠️ Frame non reçue — vérifie la connexion IVCam")
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_rgb.flags.writeable = False
            results = pose.process(frame_rgb)
            frame_rgb.flags.writeable = True

            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_styles.get_default_pose_landmarks_style()
                )

                now = time.time()
                if now - last_send >= frame_interval:
                    joints = normalize_landmarks(results.pose_landmarks)
                    if sio.connected:
                        sio.emit('update_joints', joints)
                        last_send = now

            cv2.putText(frame,
                f"[{'LIVE' if sio.connected else 'OFFLINE'}]",
                (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1.0, (0,255,0) if sio.connected else (0,0,255), 2)

            cv2.imshow("PoseTrainer Camera (IVCam)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    if sio.connected:
        sio.disconnect()
    print("👋 Terminé")

if __name__ == "__main__":
    main()