import cv2

"""
Script de diagnostic : affiche l'aperçu de chaque caméra détectée
pour identifier visuellement laquelle correspond à IVCam.

Utilisation :
1. Lance ce script.
2. Une fenêtre s'ouvre pour chaque caméra trouvée.
3. Regarde laquelle affiche l'image de ton téléphone (IVCam).
4. Note son index (affiché dans le titre de la fenêtre).
5. Appuie sur une touche pour passer à la caméra suivante.
"""

MAX_INDEX_TO_TEST = 6
BACKEND = cv2.CAP_DSHOW  # Windows. Mets cv2.CAP_AVFOUNDATION sur Mac, cv2.CAP_V4L2 sur Linux.

def main():
    found = []

    for i in range(MAX_INDEX_TO_TEST):
        print(f"\n🔍 Test de l'index {i}...")
        cap = cv2.VideoCapture(i, BACKEND)

        if not cap.isOpened():
            print(f"   ❌ Index {i} : impossible à ouvrir")
            cap.release()
            continue

        ret, frame = cap.read()
        if not ret or frame is None:
            print(f"   ⚠️ Index {i} : ouvert mais aucune image reçue")
            cap.release()
            continue

        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"   ✅ Index {i} : image reçue ({w}x{h}) — affichage pendant 3 secondes")
        found.append(i)

        cv2.putText(frame, f"INDEX {i} - Appuie sur une touche", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
        cv2.imshow(f"Camera index {i}", frame)
        cv2.waitKey(3000)
        cv2.destroyWindow(f"Camera index {i}")
        cap.release()

    print("\n─────────────────────────────")
    if found:
        print(f"Indices fonctionnels trouvés : {found}")
        print("👉 Reprends l'index qui affichait l'image de ton téléphone")
        print("   et mets-le dans IVCAM_INDEX de ton script principal.")
    else:
        print("❌ Aucune caméra détectée du tout.")
        print("👉 Vérifie que le client IVCam PC est ouvert et affiche bien l'image.")

if __name__ == "__main__":
    main()