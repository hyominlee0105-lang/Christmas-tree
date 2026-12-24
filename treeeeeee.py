import math
import random
import tkinter as tk

WIDTH = 164
HEIGHT = 74
BG_COLOR = "#07090d"
FONT_SIZE = 7
RAMP = " .:-=+*#%@"
LIGHT_DIR = (0.4, 0.78, 0.48)


def norm(v):
    d = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (0.0, 0.0, 1.0) if d == 0 else (v[0] / d, v[1] / d, v[2] / d)


LIGHT_DIR = norm(LIGHT_DIR)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


# (v0, v1, v2, rgb, kind, build_y, is_snow_tip)
tris = []


def push_tri(v0, v1, v2, rgb, kind, build_y=None, snow_tip=False):
    if build_y is None:
        build_y = (v0[1] + v1[1] + v2[1]) / 3.0
    tris.append((v0, v1, v2, rgb, kind, build_y, snow_tip))


# 1. 눈 쌓인 바닥 언덕 (풍성한 아스키 밀도)
ground_res = 32
ground_r = 5.4
for i in range(ground_res):
    for j in range(ground_res):
        x0 = ((i / ground_res) * 2.0 - 1.0) * ground_r
        x1 = (((i + 1) / ground_res) * 2.0 - 1.0) * ground_r
        z0 = ((j / ground_res) * 2.0 - 1.0) * ground_r
        z1 = (((j + 1) / ground_res) * 2.0 - 1.0) * ground_r

        def gy(x, z):
            r = math.hypot(x, z)
            return -0.35 + 0.34 * math.exp(-(r * r) / 14.0)

        p0 = (x0, gy(x0, z0), z0)
        p1 = (x1, gy(x1, z0), z0)
        p2 = (x1, gy(x1, z1), z1)
        p3 = (x0, gy(x0, z1), z1)
        if math.hypot((x0 + x1) * 0.5, (z0 + z1) * 0.5) <= ground_r * 1.02:
            c_g = (175, 200, 215) if (i + j) % 2 == 0 else (115, 145, 165)
            push_tri(p0, p1, p2, c_g, "ground", -2.0)
            push_tri(p0, p2, p3, c_g, "ground", -2.0)

# 2. 빽빽하고 풍성한 초록 트리 (12단 + 3겹 가지 + 부분 눈 묻은 잎)
tiers = 12
tree_h = 8.8
segs = 52
rng = random.Random(1224)

for t_idx in range(tiers):
    u = t_idx / tiers
    y_bot = u * tree_h * 0.88
    y_top = min(tree_h, y_bot + 1.85)
    r_bot = 3.9 * (1.0 - u * 0.85)
    r_tip = 0.05

    for layer in range(3):
        yb = y_bot + layer * 0.16
        yt = min(tree_h + 0.08, y_top + layer * 0.12)
        rb = r_bot * (1.0 - layer * 0.13)
        droop = 0.15 * (1.0 - u * 0.4)

        for s in range(segs):
            a0 = (s / segs) * 2.0 * math.pi + layer * 0.05
            a1 = ((s + 1) / segs) * 2.0 * math.pi + layer * 0.05
            w0 = 1.0 + 0.14 * math.sin(a0 * 7 + t_idx + layer)
            w1 = 1.0 + 0.14 * math.sin(a1 * 7 + t_idx + layer)

            b0 = (rb * w0 * math.cos(a0), yb - droop, rb * w0 * math.sin(a0))
            b1 = (rb * w1 * math.cos(a1), yb - droop, rb * w1 * math.sin(a1))
            t0 = (r_tip * math.cos(a0), yt, r_tip * math.sin(a0))
            t1 = (r_tip * math.cos(a1), yt, r_tip * math.sin(a1))

            # 가지 끝이나 윗부분 일부만 살짝 눈이 쌓인 느낌(초록잎이 주인공!)
            has_snow = (layer == 2) and (t_idx < tiers - 1) and (rng.random() < 0.24)
            if has_snow:
                leaf_rgb = (225, 244, 255)
            elif layer == 0:
                leaf_rgb = (36, 128, 82)
            elif layer == 1:
                leaf_rgb = (56, 162, 108)
            else:
                leaf_rgb = (84, 192, 132)

            push_tri(b0, b1, t1, leaf_rgb, "tree", snow_tip=has_snow)
            push_tri(b0, t1, t0, leaf_rgb, "tree", snow_tip=has_snow)

            # 가지 아래쪽 그림자 면
            c_bot = (0.0, yb - droop - 0.05, 0.0)
            push_tri(b1, b0, c_bot, (16, 56, 38), "shadow")

# 3. 오너먼트 구 (루비, 골드, 스카이, 핑크, 라벤더, 민트)
orn_palette = [
    (255, 72, 112),
    (255, 204, 48),
    (72, 210, 255),
    (255, 138, 182),
    (204, 124, 255),
    (102, 245, 210),
]

for k in range(64):
    frac = 0.08 + (k / 64.0) * 0.80
    oy = frac * tree_h * 0.88 + 0.2
    orad = 3.78 * (1.0 - frac * 0.85) * 0.95
    ang = k * 2.39996
    cx, cz = orad * math.cos(ang), orad * math.sin(ang)
    rad = 0.21
    ocol = orn_palette[k % len(orn_palette)]

    for i in range(4):
        la0 = -math.pi * 0.5 + (i / 4) * math.pi
        la1 = -math.pi * 0.5 + ((i + 1) / 4) * math.pi
        for j in range(5):
            lo0 = (j / 5) * 2 * math.pi
            lo1 = ((j + 1) / 5) * 2 * math.pi

            def sp(la, lo):
                return (
                    cx + rad * math.cos(la) * math.cos(lo),
                    oy + rad * math.sin(la),
                    cz + rad * math.cos(la) * math.sin(lo),
                )

            p0, p1, p2, p3 = sp(la0, lo0), sp(la0, lo1), sp(la1, lo1), sp(la1, lo0)
            push_tri(p0, p1, p2, ocol, "orn", oy)
            push_tri(p0, p2, p3, ocol, "orn", oy)

# 4. 꼭대기 별
star_y = tree_h + 0.52
outer = []
inner = []
for i in range(5):
    ao = math.pi * 0.5 + i * 2 * math.pi / 5
    ai = ao + math.pi / 5
    outer.append((0.72 * math.cos(ao), star_y + 0.72 * math.sin(ao)))
    inner.append((0.29 * math.cos(ai), star_y + 0.29 * math.sin(ai)))
ring = [pt for pair in zip(outer, inner) for pt in pair]
f_tip = (0.0, star_y, 0.16)
b_tip = (0.0, star_y, -0.16)
for i in range(len(ring)):
    a = ring[i]
    b = ring[(i + 1) % len(ring)]
    push_tri((a[0], a[1], 0.0), (b[0], b[1], 0.0), f_tip, (255, 224, 92), "star", tree_h + 0.3)
    push_tri((b[0], b[1], 0.0), (a[0], a[1], 0.0), b_tip, (255, 224, 92), "star", tree_h + 0.3)

tris.sort(key=lambda item: item[5])
min_y_b = min(t[5] for t in tris)
max_y_b = max(t[5] for t in tris)

# 눈송이 & 글리터
snow = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "·", "+"])]
    for _ in range(140)
]
glitter = []  # [x, y, vx, vy, life, rgb]

root = tk.Tk()
root.title("3D ASCII Christmas Tree")
root.configure(bg=BG_COLOR)

txt = tk.Text(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG_COLOR,
    fg="#e2f1f8",
    font=("Consolas", FONT_SIZE, "bold"),
    bd=0,
    highlightthickness=0,
    padx=8,
    pady=8,
)
txt.pack()

tags = set()


def tag_for(r, g, b):
    hx = f"#{max(0, min(255, int(r))):02x}{max(0, min(255, int(g))):02x}{max(0, min(255, int(b))):02x}"
    if hx not in tags:
        txt.tag_configure(hx, foreground=hx)
        tags.add(hx)
    return hx


def proj(v, ca, sa, ct, st):
    x1 = v[0] * ca - v[2] * sa
    z1 = v[0] * sa + v[2] * ca
    y1 = v[1] - 3.65
    y2 = y1 * ct - z1 * st
    z2 = y1 * st + z1 * ct
    depth = z2 + 14.5
    if depth <= 0.15:
        return None
    sc = 74.0 / depth
    return WIDTH * 0.5 + x1 * sc * 1.92, HEIGHT * 0.54 - y2 * sc * 0.96, z2


def draw_tri(scr, zb, p0, p1, p2, rgb, shade, kind, snow_tip):
    x_min = max(0, int(min(p0[0], p1[0], p2[0])))
    x_max = min(WIDTH - 1, int(max(p0[0], p1[0], p2[0])))
    y_min = max(0, int(min(p0[1], p1[1], p2[1])))
    y_max = min(HEIGHT - 1, int(max(p0[1], p1[1], p2[1])))
    if x_min > x_max or y_min > y_max:
        return

    den = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
    if abs(den) < 1e-6:
        return

    t_use = tag_for(rgb[0] * shade, rgb[1] * shade, rgb[2] * shade)
    idx = min(len(RAMP) - 1, max(1, int(max(0.0, min(1.0, shade)) * (len(RAMP) - 1))))
    ch = RAMP[idx]
    if kind == "orn" and shade > 0.55:
        ch = "@"
    elif kind == "star":
        ch = "*"

    for y in range(y_min, y_max + 1):
        py = y + 0.5
        for x in range(x_min, x_max + 1):
            px = x + 0.5
            w0 = ((p1[1] - p2[1]) * (px - p2[0]) + (p2[0] - p1[0]) * (py - p2[1])) / den
            w1 = ((p2[1] - p0[1]) * (px - p2[0]) + (p0[0] - p2[0]) * (py - p2[1])) / den
            w2 = 1.0 - w0 - w1
            if w0 >= -0.02 and w1 >= -0.02 and w2 >= -0.02:
                z = w0 * p0[2] + w1 * p1[2] + w2 * p2[2]
                if z > zb[y][x]:
                    zb[y][x] = z
                    scr[y][x] = (ch, t_use)


angle = 0.0
tick = 0
prog = 0.0
SPEED = 0.022


def render():
    global angle, tick, prog

    scr = [[(" ", None) for _ in range(WIDTH)] for _ in range(HEIGHT)]
    zb = [[-9999.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    s_tag = tag_for(210, 225, 238)
    for sx, sy, ch in snow:
        scr[sy][sx] = (ch, s_tag)

    ca, sa = math.cos(angle), math.sin(angle)
    ct, st = math.cos(0.24), math.sin(0.24)

    if prog < 1.0:
        prog = min(1.0, prog + SPEED)
    cur_h = min_y_b + (max_y_b - min_y_b) * prog

    for v0, v1, v2, rgb, kind, by, s_tip in tris:
        if kind != "ground" and by > cur_h:
            continue
        n = norm(cross(sub(v1, v0), sub(v2, v0)))
        diff = max(0.0, dot(n, LIGHT_DIR))
        if kind == "shadow":
            sh = 0.24
        elif kind == "star":
            sh = 0.9 + 0.1 * math.sin(tick * 0.4)
        else:
            sh = 0.34 + 0.66 * diff

        p0, p1, p2 = proj(v0, ca, sa, ct, st), proj(v1, ca, sa, ct, st), proj(v2, ca, sa, ct, st)
        if p0 and p1 and p2:
            draw_tri(scr, zb, p0, p1, p2, rgb, sh, kind, s_tip)

    # 요정: 밑면 -> 꼭대기 별까지 나선형으로 돌며 글리터 뿌리기
    ft = prog if prog < 1.0 else (0.5 + 0.5 * math.sin(tick * 0.035))
    fy_3d = max(0.2, ft * (tree_h + 0.5))
    fr = max(0.95, 4.0 * (1.0 - min(0.85, fy_3d / (tree_h + 1.0))) + 0.7)
    fang = tick * 0.35 + ft * 16.0
    fp = proj((fr * math.cos(fang), fy_3d, fr * math.sin(fang)), ca, sa, ct, st)

    if fp:
        fx, fy = int(fp[0]), int(fp[1])
        f_tag = tag_for(255, 165, 208)
        w_tag = tag_for(255, 236, 135)
        fairy_art = [
            "  .^.  ",
            "~(o.o)~",
            " /| |\\*",
            "  / \\  ",
        ]
        for r_i, line in enumerate(fairy_art):
            for c_i, ch in enumerate(line):
                px, py = fx - 3 + c_i, fy - 2 + r_i
                if ch != " " and 0 <= px < WIDTH and 0 <= py < HEIGHT:
                    scr[py][px] = (ch, w_tag if ch in ("*", "^") else f_tag)

        if prog < 1.0:
            for _ in range(10):
                glitter.append([
                    fx + random.uniform(-2.0, 2.0),
                    fy + random.uniform(-1.0, 2.0),
                    random.uniform(-0.8, 0.8),
                    random.uniform(-0.3, 0.7),
                    1.0,
                    random.choice([(255, 235, 130), (255, 150, 200), (140, 225, 255), (120, 240, 175)]),
                ])

    next_g = []
    for g in glitter:
        g[0] += g[2]
        g[1] += g[3]
        g[4] -= 0.08
        gx, gy = int(g[0]), int(g[1])
        if g[4] > 0 and 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
            scr[gy][gx] = ("*" if g[4] > 0.5 else "+", tag_for(*g[5]))
            next_g.append(g)
    glitter[:] = next_g

    txt.delete("1.0", tk.END)
    for y in range(HEIGHT):
        txt.insert(tk.END, "".join(c for c, _ in scr[y]) + ("\n" if y < HEIGHT - 1 else ""))
        for x in range(WIDTH):
            tg = scr[y][x][1]
            if tg:
                txt.tag_add(tg, f"{y + 1}.{x}", f"{y + 1}.{x + 1}")

    for fl in snow:
        fl[1] += 1
        fl[0] = (fl[0] + random.choice([-1, 0, 0, 1])) % WIDTH
        if fl[1] >= HEIGHT:
            fl[1] = 0
            fl[0] = random.randint(0, WIDTH - 1)

    angle += 0.05
    tick += 1
    root.after(45, render)


render()
root.mainloop()