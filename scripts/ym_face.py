"""Jejak kedudukan mata (purata dua mata) untuk punch-in yang ikut muka.

python3 ym_face.py <in.mp4> <out.json> <blaze_face.tflite>
Tulis {"n": bil_frame, "pts": [[frame, x_px, y_px], ...]} (setiap 3 frame, piksel @1080x1920).
"""
import sys, json, cv2, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

src, out, model = sys.argv[1:4]
det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(base_options=mpt.BaseOptions(model_asset_path=model)))
cap = cv2.VideoCapture(src)
n, pts = 0, []
while True:
    ok, f = cap.read()
    if not ok:
        break
    if n % 3 == 0:
        h, w = f.shape[:2]
        small = cv2.resize(f, (w // 2, h // 2))
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)))
        if r.detections:
            d = max(r.detections, key=lambda d: d.bounding_box.width)
            kp = d.keypoints   # 0 = mata kanan, 1 = mata kiri (ternormal)
            pts.append([n, (kp[0].x + kp[1].x) / 2 * w, (kp[0].y + kp[1].y) / 2 * h])
    n += 1
json.dump({"n": n, "pts": pts}, open(out, "w"))
print(src, n, len(pts), "median y", sorted(p[2] for p in pts)[len(pts) // 2] if pts else None)
