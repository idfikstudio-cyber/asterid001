"""Klip B-roll rakaman skrin Yuran.my: potong, blur data pelanggan, zoom callout, papar sebagai kad di atas
(supaya caption di bawah tidak menutup isi skrin).
python3 ym_brclip.py <src> <out> <start> <dur> <boxes 'x0,y0,x1,y1;...' (koordinat 1080x1920)> <cx> <cy> <z1> [z0]"""
import sys, subprocess, numpy as np, cv2
src, out, s, d, boxes, cx, cy, z1 = sys.argv[1:9]
s, d, cx, cy, z1 = float(s), float(d), float(cx), float(cy), float(z1)
z0 = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0
B = [tuple(map(int, b.split(","))) for b in boxes.split(";") if b]
W, H, N = 1080, 1920, int(round(d * 30))
CW, CH, TOP, R = 640, 1138, 190, 36
cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, s * 1000)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                        "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
mask = np.zeros((CH, CW), np.float32); cv2.rectangle(mask, (R, 0), (CW - R, CH), 1, -1); cv2.rectangle(mask, (0, R), (CW, CH - R), 1, -1)
for x, y in [(R, R), (CW - R, R), (R, CH - R), (CW - R, CH - R)]: cv2.circle(mask, (x, y), R, 1, -1, cv2.LINE_AA)
mask = mask[..., None]
fr = None
for k in range(N):
    want = s + k / 30
    while fr is None or cap.get(cv2.CAP_PROP_POS_MSEC) / 1000 <= want:
        ok, f = cap.read()
        if not ok: break
        fr = cv2.resize(f, (W, H))
    f = fr.copy()
    for x0, y0, x1, y1 in B:   # blur kuat (pixelate + gaussian), tidak boleh dibaca
        r = f[y0:y1, x0:x1]; sm = cv2.resize(r, (max(1, (x1 - x0) // 14), max(1, (y1 - y0) // 14)))
        f[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(sm, (x1 - x0, y1 - y0)), (0, 0), 6)
    e = k / max(1, N - 1); e = e * e * (3 - 2 * e); z = z0 + (z1 - z0) * e
    w, h = W / z, H / z; x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    crop = cv2.resize(f[int(y0):int(y0 + h), int(x0):int(x0 + w)], (CW, CH), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8)), (0, 0), 6); bg = (cv2.resize(bg, (W, H)) * 0.55).astype(np.uint8)
    o = bg.astype(np.float32); X = (W - CW) // 2
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (X, TOP + 16), (X + CW, TOP + CH + 16), 0.5, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 20)[..., None]; o *= (1 - sh)
    reg = o[TOP:TOP + CH, X:X + CW]; o[TOP:TOP + CH, X:X + CW] = reg * (1 - mask) + crop * mask
    enc.stdin.write(o.astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok", out, N)
