# B-roll resit: tekan download (1.0 s) + PDF resit sebenar dengan blur data peribadi & zoom perlahan (2.0 s)
import subprocess, numpy as np, cv2, sys
S, OUT = sys.argv[1], sys.argv[2]; Wd, Hd = 592, 1280
def rd(ss, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", S, "-frames:v", str(n), "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return [np.frombuffer(p[i*Wd*Hd*3:(i+1)*Wd*Hd*3], np.uint8).reshape(Hd, Wd, 3).copy() for i in range(len(p)//(Wd*Hd*3))]
A = rd(44.1, 30); B = rd(46.6, 60)
BOX = [(8, 296, 200, 370), (198, 316, 332, 370), (36, 380, 452, 426)]   # nama/emel/tel pembayar, emel/tel, nama & IC pelajar
out = []
for f in A: out.append(f)
for i, f in enumerate(B):
    for x0, y0, x1, y1 in BOX:
        f[y0:y1, x0:x1] = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 7)
    p = min(i / 42, 1); p = p * p * (3 - 2 * p); z = 1.0
    cy = 640 * (1 - p) + 430 * p
    w, h = Wd / z, Hd / z; x0 = min(max(296 * (1 - p) + 322 * p - w / 2, 0), Wd - w); y0 = min(max(cy - h / 2, 0), Hd - h)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    out.append(cv2.warpAffine(f, M, (Wd, Hd), flags=cv2.INTER_CUBIC))
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{Wd}x{Hd}", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for f in out: pr.stdin.write(f.tobytes())
pr.stdin.close(); pr.wait(); print(len(out))
