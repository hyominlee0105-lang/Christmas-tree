import math, time, tkinter as tk
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageFilter, ImageChops

COLS, ROWS, CW, CH = 150, 104, 5, 8
W, H = COLS * CW, ROWS * CH
BG = (6, 20, 28)
CHARS = " .,:;-=+*ox#%&@$♥"
ID = {c: i for i, c in enumerate(CHARS)}
RAMP = np.array([ID[c] for c in ".:;-=+*x#%&@"])
rng = np.random.default_rng(25)
TAU = math.tau


def font(size):
    for n in ("consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def make_atlas():
    out = []
    f = font(9)
    for c in CHARS:
        im = Image.new("L", (CW, CH))
        ImageDraw.Draw(im).text((CW / 2, CH / 2), c, font=f, fill=255, anchor="mm")
        out.append(np.asarray(im, np.float32) / 255)
    return np.stack(out)


# ───────── 장면 만들기 ─────────
parts = []   # (좌표, 색, 글자)   글자 -1 = 밝기에 따라 자동


def add(x, y, z, color, char=-1):
    x, y, z = np.broadcast_arrays(x, y, z)
    n = x.size
    parts.append((np.stack([x.ravel(), y.ravel(), z.ravel()], 1),
                  np.broadcast_to(color, (n, 3)).astype(np.float32),
                  np.full(n, ID[char] if char != -1 else -1)))


def radius(y):                     # 트리 윤곽 (층이 지는 모양)
    u = np.clip((y - 0.7) / 8.3, 0, 1)
    tier = 1 - (u * 9) % 1
    return 3.7 * (1 - u) * (0.8 + 0.28 * tier) + 0.06


def build():
    # 잎
    n = 17000
    y = 0.7 + 8.3 * (1 - np.sqrt(rng.random(n)))
    a = rng.random(n) * TAU
    depth = rng.random(n) ** 0.25
    r = radius(y) * depth
    shade = (0.35 + 0.8 * depth ** 4 * rng.uniform(0.6, 1.1, n))[:, None]
    add(r * np.cos(a), y, r * np.sin(a), np.array((55, 150, 125)) * shade)
    # 금색 띠 장식
    s = np.linspace(0, 1, 1500)
    y = 1.1 + 7.2 * s - 0.18 * np.abs(np.sin(s * 70))
    a = s * TAU * 4.5
    r = radius(1.1 + 7.2 * s) * 1.04 + 0.04
    add(r * np.cos(a), y, r * np.sin(a), (235, 195, 85), "&")
    # 구슬
    colors = [(230, 70, 85), (240, 190, 70), (70, 190, 200), (225, 110, 160), (215, 225, 235)]
    for k in range(52):
        y0 = 1.0 + 7.0 * (k / 52) ** 1.15
        a0 = k * 2.39996
        r0 = float(radius(y0)) + 0.05
        p = rng.normal(0, 1, (60, 3))
        p /= np.linalg.norm(p, axis=1)[:, None]
        lit = np.clip(0.75 + 0.5 * (p[:, 1] - p[:, 0]) / 1.4, 0.35, 1.25)[:, None]
        add(r0 * math.cos(a0) + 0.19 * p[:, 0], y0 + 0.19 * p[:, 1],
            r0 * math.sin(a0) + 0.19 * p[:, 2], np.clip(np.array(colors[k % 5]) * lit, 0, 255), "@")
    # 서리 내린 언덕
    n = 14000
    r = 5.4 * np.sqrt(rng.random(n))
    a = rng.random(n) * TAU
    y = 0.55 * np.cos(r / 5.4 * math.pi / 2) - 0.35 + rng.random(n) * 0.12
    fade = (1.05 - 0.6 * (r / 5.4) ** 2) * rng.uniform(0.55, 1.15, n)
    add(r * np.cos(a), y, r * np.sin(a), np.array((125, 165, 180)) * fade[:, None])
    # 선물 상자
    for a0, d, sz, col, rib in [(0.2, 2.9, .85, (215, 60, 75), (245, 210, 100)),
                                (1.4, 3.3, .65, (65, 140, 215), (235, 240, 250)),
                                (2.6, 2.8, .75, (170, 90, 190), (245, 160, 200)),
                                (3.8, 3.2, .9, (225, 165, 50), (215, 60, 75)),
                                (5.2, 2.9, .65, (55, 170, 135), (245, 225, 140))]:
        p = rng.uniform(-.5, .5, (650, 3))
        ax = rng.integers(0, 3, 650)
        p[np.arange(650), ax] = rng.choice([-.5, .5], 650)
        isrib = (np.abs(p[:, 0]) < .1) | (np.abs(p[:, 2]) < .1)
        light = np.choose(ax, [.8, 1.15, .6])[:, None]
        p *= sz
        add(p[:, 0] + d * math.cos(a0), p[:, 1] + sz / 2 + 0.05, p[:, 2] + d * math.sin(a0),
            np.clip(np.where(isrib[:, None], rib, col) * light, 0, 255), "#")
    # 기찻길
    a = np.linspace(0, TAU, 700)
    for rr in (4.15, 4.55):
        add(rr * np.cos(a), 0.02, rr * np.sin(a), (110, 100, 95), "=")
    return [np.concatenate([p[i] for p in parts]) for i in range(3)]


def train(t):
    """트리를 도는 꼬마 기차"""
    xyz, col, ch = [], [], []
    for i, c in enumerate([(225, 65, 60), (240, 185, 60), (70, 160, 220), (80, 185, 110), (190, 100, 200)]):
        a = -t * 0.55 + i * 0.2
        g = np.random.default_rng(i)
        p = g.uniform(-.5, .5, (260, 3))
        p[:, 0] *= 0.62
        p[:, 1] *= 0.42
        p[:, 2] *= 0.4
        if i == 0:   # 기관차 굴뚝
            p[:50] = p[:50] * (0.25, 1, 0.4) + (0.15, 0.35, 0)
        tx, tz = math.sin(a), -math.cos(a)       # 진행 방향
        x = 4.35 * math.cos(a) + p[:, 0] * tx + p[:, 2] * math.cos(a)
        z = 4.35 * math.sin(a) + p[:, 0] * tz + p[:, 2] * math.sin(a)
        light = np.where(p[:, 1] > 0.12, 1.15, 0.8)[:, None]
        xyz.append(np.stack([x, p[:, 1] + 0.33, z], 1))
        col.append(np.clip(np.array(c) * light, 0, 255))
        ch.append(np.full(260, ID["$"]))
    return np.concatenate(xyz), np.concatenate(col), np.concatenate(ch)


CODE = ["tree = fir_tree(height=9)", "gold_garland(on=tree)", "ornaments(on=tree)",
        "tree_lights(on=tree)", "tree_star(on=tree)", "gifts(on=tree)",
        "toy_train(around=tree)", "snowfall(amount=350)", "print('Merry Christmas ♥')"]


class Scene:
    def __init__(self):
        self.atlas = make_atlas()
        self.xyz, self.col, self.ch = build()
        k = np.arange(170)
        y = 0.9 + 7.6 * k / 170
        a = k * 2.39996
        r = radius(y) + 0.08
        self.lights = np.stack([r * np.cos(a), y, r * np.sin(a)], 1)
        self.snow = rng.random((350, 3))
        self.fire = []          # 폭죽
        self.next_fire = 1.0
        self.font = font(11)

    def project(self, p, ang):
        ca, sa = math.cos(ang), math.sin(ang)
        x = p[:, 0] * ca - p[:, 2] * sa
        z = p[:, 0] * sa + p[:, 2] * ca
        y = p[:, 1] - 4.4
        y2 = y * 0.965 + z * 0.262
        depth = 18 + z * 0.965 - y * 0.262
        f = 860 / depth
        return W / 2 + x * f, H * 0.41 - y2 * f, depth

    def frame(self, t, dt):
        ang = t * 0.25
        col = np.zeros((ROWS, COLS, 3), np.float32)
        ch = np.zeros((ROWS, COLS), int)
        glow = np.zeros((ROWS, COLS, 3), np.float32)

        def plot(x, y, color, glyph):
            cx, cy = (np.asarray(x) // CW).astype(int), (np.asarray(y) // CH).astype(int)
            ok = (cx >= 0) & (cx < COLS) & (cy >= 0) & (cy < ROWS)
            col[cy[ok], cx[ok]] = np.broadcast_to(color, (len(cx), 3))[ok]
            ch[cy[ok], cx[ok]] = np.broadcast_to(glyph, cx.shape)[ok]
            return cx[ok], cy[ok]

        # 눈
        s = self.snow
        s[:, 1] = (s[:, 1] + dt * (0.02 + 0.05 * s[:, 2])) % 1
        plot((s[:, 0] * W + 9 * np.sin(t + s[:, 2] * 30)) % W, s[:, 1] * H,
             (60 + 170 * s[:, 2])[:, None] * np.ones(3), np.where(s[:, 2] > .85, ID["*"], ID["."]))

        # 폭죽
        if t > self.next_fire:
            self.next_fire = t + rng.uniform(0.7, 1.6)
            c = [(255, 110, 120), (255, 215, 100), (110, 190, 255), (210, 130, 255)][rng.integers(4)]
            a = rng.random(90) * TAU
            v = 75 * np.sqrt(rng.random(90))
            left = rng.random() < 0.5
            self.fire.append((t, rng.uniform(60, 200) if left else rng.uniform(550, 690),
                              rng.uniform(70, 250), v * np.cos(a), v * np.sin(a), np.array(c)))
        self.fire = [f for f in self.fire if t - f[0] < 1.8]
        for born, fx, fy, vx, vy, c in self.fire:
            age = t - born
            e = 1 - math.exp(-2.5 * age)
            fade = max(0, 1 - age / 1.8)
            cx, cy = plot(fx + vx * e, fy + vy * e + 18 * age * age, c * fade,
                          ID["@"] if age < .35 else ID["*"] if age < 1 else ID["."])
            glow[cy, cx] += c * fade * 0.25

        # 트리, 언덕, 기차
        tx, tc, tg = train(t)
        # 기차는 화면 회전을 따라가지 않게 반대로 돌려 둠
        ca, sa = math.cos(ang), math.sin(ang)
        tx = np.stack([tx[:, 0] * ca + tx[:, 2] * sa, tx[:, 1], -tx[:, 0] * sa + tx[:, 2] * ca], 1)
        xyz = np.concatenate([self.xyz, tx])
        color = np.concatenate([self.col, tc])
        glyph = np.concatenate([self.ch, tg])
        x, y, d = self.project(xyz, ang)
        order = np.argsort(-d)
        x, y, d, color, glyph = x[order], y[order], d[order], color[order], glyph[order]
        light = np.clip(1.3 - (d - 14) / 9, 0.45, 1.25)
        light *= 1.08 - 0.3 * np.clip((x - W / 2) / 220, -1, 1)
        color = np.clip(color * light[:, None], 0, 255)
        lum = color @ np.array((0.3, 0.59, 0.11))
        auto = RAMP[np.clip((lum / 17).astype(int), 0, len(RAMP) - 1)]
        plot(x, y, color, np.where(glyph < 0, auto, glyph))

        # 꼬마전구
        lx, ly, ld = self.project(self.lights, ang)
        front = ld < 18.6
        bulbs = np.array([(255, 225, 130), (255, 110, 130), (130, 220, 255), (170, 255, 170)])
        blink = (0.6 + 0.4 * np.sin(t * 3.5 + np.arange(170) * 2.1))[:, None]
        lc = (bulbs[np.arange(170) % 4] * blink)[front]
        cx, cy = plot(lx[front], ly[front], lc, ID["o"])
        if len(cx) == len(lc):
            np.add.at(glow, (cy, cx), lc * 0.55)

        # 꼭대기 별
        _, sy, _ = self.project(np.array([(0, 9.35, 0)]), ang)
        yy, xx = np.mgrid[0:ROWS, 0:COLS]
        dx, dy = xx * CW + CW / 2 - W / 2, yy * CH + CH / 2 - sy[0]
        k = np.abs((np.arctan2(dx, -dy) / (TAU / 5)) % 1 - 0.5) * 2
        star = np.hypot(dx, dy) <= 25 * (0.42 + 0.58 * k ** 1.5)
        col[star] = (255, 218, 105)
        ch[star] = ID["@"]
        glow[star] += np.array((95, 72, 22)) * (1 + 0.25 * math.sin(t * 3))

        # 떠오르는 하트
        i = np.arange(12)
        rise = (t * 0.07 + i * 0.381) % 1
        side = np.where(i % 2, 1, -1)
        plot(W / 2 + side * (140 + (i * 47) % 190) + 10 * np.sin(t * 2 + i),
             H * (0.8 - 0.62 * rise), (255, 110, 150), ID["♥"])

        # 글자 합성 + 빛 번짐
        a = self.atlas[ch].transpose(0, 2, 1, 3).reshape(H, W, 1)
        big = col.astype(np.float32).repeat(CH, 0).repeat(CW, 1)
        bg = np.array(BG, np.float32)
        img = Image.fromarray((bg * (1 - a) + big * a).astype(np.uint8))
        halo = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8))
        img = ImageChops.add(img, halo.filter(ImageFilter.GaussianBlur(1.7)).resize((W, H), Image.BILINEAR))

        # 아래쪽에 타이핑되는 코드
        d = ImageDraw.Draw(img)
        d.rectangle((250, H - 124, 500, H - 2), fill=(8, 26, 36))
        typed = int(t * 22)
        for n, line in enumerate(CODE):
            if typed <= 0:
                break
            d.text((260, H - 120 + n * 13), line[:typed], font=self.font,
                   fill=(255, 190, 110) if n == len(CODE) - 1 else (170, 215, 225))
            typed -= len(line)
        return img


def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    root.title("tree.py")
    scene = Scene()
    scale = min(1.6, root.winfo_screenheight() * 0.88 / H)   # 화면 크기에 맞춤
    size = (int(W * scale), int(H * scale))
    label = tk.Label(root, bd=0, bg="#06141c")
    label.pack()
    root.update_idletasks()
    win_w = max(root.winfo_reqwidth(), size[0])
    win_h = max(root.winfo_reqheight(), size[1])
    cx = (root.winfo_screenwidth() - win_w) // 2
    cy = (root.winfo_screenheight() - win_h) // 2
    root.geometry(f"+{cx}+{cy}")

    root.bind("<Escape>", lambda e: root.destroy())
    start = last = time.perf_counter()
    root.bind("<Escape>", lambda e: root.destroy())
    start = last = time.perf_counter()

    def loop():
        nonlocal last
        now = time.perf_counter()
        img = scene.frame(now - start, min(0.1, now - last))
        photo = ImageTk.PhotoImage(img.resize(size, Image.BICUBIC))
        label.configure(image=photo)
        label.image = photo
        last = now
        root.after(max(1, int(33 - (time.perf_counter() - now) * 1000)), loop)

    loop()
    root.mainloop()


if __name__ == "__main__":
    main()