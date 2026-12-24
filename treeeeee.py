import math
import random
import tkinter as tk

# --- 고밀도 아스키 캔버스 설정 ---
WIDTH = 192
HEIGHT = 80
BG_COLOR = "#030b12"
FONT_SIZE = 6
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@"

LIGHT_DIR = (0.42, 0.76, 0.49)


def normalize(v):
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if length == 0:
        return (0.0, 0.0, 1.0)
    return (v[0] / length, v[1] / length, v[2] / length)


LIGHT_DIR = normalize(LIGHT_DIR)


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


triangles = []


def add_tri(v0, v1, v2, rgb, kind, build_h=None):
    if build_h is None:
        build_h = (v0[1] + v1[1] + v2[1]) / 3.0
    triangles.append((v0, v1, v2, rgb, kind, build_h))


# 1. 눈 쌓인 언덕 (조밀한 3D 메시)
hill_res = 34
hill_radius = 5.6
for i in range(hill_res):
    for j in range(hill_res):
        u0 = (i / hill_res) * 2.0 - 1.0
        u1 = ((i + 1) / hill_res) * 2.0 - 1.0
        v0 = (j / hill_res) * 2.0 - 1.0
        v1 = ((j + 1) / hill_res) * 2.0 - 1.0

        pts = []
        for uu, vv in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            x = uu * hill_radius
            z = vv * hill_radius
            r = math.sqrt(x * x + z * z)
            y = -0.35 + 0.38 * math.exp(-(r * r) / 13.5) + 0.025 * math.sin(x * 2.5) * math.cos(z * 2.5)
            pts.append((x, y, z))

        r_mid = math.sqrt(pts[0][0] ** 2 + pts[0][2] ** 2)
        if r_mid <= hill_radius * 1.05:
            is_snow = (i + j) % 4 != 0
            col = (224, 242, 252) if is_snow else (78, 122, 145)
            add_tri(pts[0], pts[1], pts[2], col, "hill", -1.0)
            add_tri(pts[0], pts[2], pts[3], col, "hill", -1.0)

# 2. 풍성하고 빈틈없는 3D 전나무 (11단 + 겹겹이 쌓인 가지 + 눈 덮인 윗면 + 깊은 그림자)
tiers = 11
tree_height = 8.8
radial_segs = 48

for tier in range(tiers):
    frac = tier / tiers
    y_base = frac * tree_height * 0.87
    y_tip = min(tree_height, y_base + 1.95)
    r_base = 3.85 * (1.0 - frac * 0.84)
    r_tip = 0.06

    # 각 단마다 2겹의 가지 층을 줘서 빈틈 없이 풍성하게 구성
    for sub_layer in range(2):
        l_y_base = y_base + sub_layer * 0.24
        l_y_tip = min(tree_height + 0.1, y_tip + sub_layer * 0.18)
        l_r_base = r_base * (1.0 - sub_layer * 0.14)

        for s in range(radial_segs):
            a0 = (s / radial_segs) * 2.0 * math.pi + sub_layer * 0.06
            a1 = ((s + 1) / radial_segs) * 2.0 * math.pi + sub_layer * 0.06

            w0 = 1.0 + 0.16 * math.sin(a0 * 7 + tier * 1.2 + sub_layer)
            w1 = 1.0 + 0.16 * math.sin(a1 * 7 + tier * 1.2 + sub_layer)
            droop = 0.16 * (1.0 - frac * 0.45)

            p_bot0 = (l_r_base * w0 * math.cos(a0), l_y_base - droop, l_r_base * w0 * math.sin(a0))
            p_bot1 = (l_r_base * w1 * math.cos(a1), l_y_base - droop, l_r_base * w1 * math.sin(a1))
            p_top0 = (r_tip * math.cos(a0), l_y_tip, r_tip * math.sin(a0))
            p_top1 = (r_tip * math.cos(a1), l_y_tip, r_tip * math.sin(a1))

            # 바깥 잎과 안쪽 그림자 잎 색상 구분
            if sub_layer == 0:
                col_front = (46, 132, 92)
                col_side = (25, 82, 58)
            else:
                col_front = (76, 172, 124)
                col_side = (34, 102, 72)

            add_tri(p_bot0, p_bot1, p_top1, col_side, "tree")
            add_tri(p_bot0, p_top1, p_top0, col_front, "tree")

            # 가지 윗면/끝자락에 소복이 쌓인 눈
            if sub_layer == 1 and tier < tiers - 1:
                sn_bot0 = (p_bot0[0] * 0.97, p_bot0[1] + 0.075, p_bot0[2] * 0.97)
                sn_bot1 = (p_bot1[0] * 0.97, p_bot1[1] + 0.075, p_bot1[2] * 0.97)
                sn_mid0 = (p_bot0[0] * 0.62, (p_bot0[1] + p_top0[1]) * 0.5 + 0.085, p_bot0[2] * 0.62)
                sn_mid1 = (p_bot1[0] * 0.62, (p_bot1[1] + p_top1[1]) * 0.5 + 0.085, p_bot1[2] * 0.62)
                add_tri(sn_bot0, sn_bot1, sn_mid1, (244, 252, 255), "snow_cap")
                add_tri(sn_bot0, sn_mid1, sn_mid0, (244, 252, 255), "snow_cap")

            # 단 아래쪽 그림자 캡
            center_bot = (0.0, l_y_base - droop - 0.06, 0.0)
            add_tri(p_bot1, p_bot0, center_bot, (14, 42, 31), "shadow")

# 3. 화려하고 고운 3D 오너먼트 구 (60개)
ornament_colors = [
    (255, 64, 105),   # 선명한 루비 레드
    (255, 200, 38),   # 따뜻한 골드
    (66, 205, 245),   # 크리스탈 스카이
    (255, 130, 175),  # 로즈 핑크
    (195, 115, 255),  # 바이올렛 라벤더
    (95, 245, 210),   # 에메랄드 민트
]

for idx in range(60):
    t = 0.08 + (idx / 60.0) * 0.80
    oy = t * tree_height * 0.87 + 0.22
    orad = 3.72 * (1.0 - t * 0.84) * 0.94
    oa = idx * 2.39996
    cx, cz = orad * math.cos(oa), orad * math.sin(oa)
    radius_ball = 0.21
    ocol = ornament_colors[idx % len(ornament_colors)]

    lats, lons = 5, 6
    for i in range(lats):
        lat0 = -math.pi / 2 + (i / lats) * math.pi
        lat1 = -math.pi / 2 + ((i + 1) / lats) * math.pi
        for j in range(lons):
            lon0 = (j / lons) * 2 * math.pi
            lon1 = ((j + 1) / lons) * 2 * math.pi

            def sp(la, lo):
                return (
                    cx + radius_ball * math.cos(la) * math.cos(lo),
                    oy + radius_ball * math.sin(la),
                    cz + radius_ball * math.cos(la) * math.sin(lo),
                )

            q0, q1, q2, q3 = sp(lat0, lon0), sp(lat0, lon1), sp(lat1, lon1), sp(lat1, lon0)
            add_tri(q0, q1, q2, ocol, "ornament", oy)
            add_tri(q0, q2, q3, ocol, "ornament", oy)

# 4. 3D 꼭대기 별
star_center_y = tree_height + 0.55
star_pts_outer = []
star_pts_inner = []
for k in range(5):
    ang_o = math.pi / 2 + k * 2 * math.pi / 5
    ang_i = ang_o + math.pi / 5
    star_pts_outer.append((0.72 * math.cos(ang_o), star_center_y + 0.72 * math.sin(ang_o)))
    star_pts_inner.append((0.30 * math.cos(ang_i), star_center_y + 0.30 * math.sin(ang_i)))

star_ring = []
for k in range(5):
    star_ring.append(star_pts_outer[k])
    star_ring.append(star_pts_inner[k])

front_apex = (0.0, star_center_y, 0.18)
back_apex = (0.0, star_center_y, -0.18)
star_col = (255, 232, 110)
for k in range(len(star_ring)):
    p_a = star_ring[k]
    p_b = star_ring[(k + 1) % len(star_ring)]
    va = (p_a[0], p_a[1], 0.0)
    vb = (p_b[0], p_b[1], 0.0)
    add_tri(va, vb, front_apex, star_col, "star", tree_height + 0.3)
    add_tri(vb, va, back_apex, star_col, "star", tree_height + 0.3)

triangles.sort(key=lambda item: item[5])
max_build_h = max(item[5] for item in triangles)
min_build_h = min(item[5] for item in triangles)

# 배경 눈송이
snowflakes = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "·", "*"])]
    for _ in range(170)
]

# 요정 마법 글리터 파티클: [x, y, vx, vy, life, color]
magic_glitter = []

# 밤하늘을 가로지르는 깔끔한 달빛 실루엣 (산타 썰매 + 앞선 루돌프)
SLEIGH_SILHOUETTE = [
    "                              _.-''''-._       ",
    "                             /  _    _  \\      ",
    "              .--.          |  (o)  (o)  |     ",
    "             / o  \\         |    __     |     ",
    "            |  __  |========|   \\__/    |     ",
    "            |_|  |_|        '.         .'      ",
    "         .---'----'---.       '-.....-'        ",
    "        /   MERRY XMAS  \\       /     \\        ",
    "       /_________________\\     /_______\\       ",
    "         \\_____________/      /  \\   /  \\      ",
    "           ~~~~~~~~~~~~       ~~~~   ~~~~      ",
]

root = tk.Tk()
root.title("3D Mesh ASCII Christmas Tree")
root.configure(bg=BG_COLOR)

text_widget = tk.Text(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG_COLOR,
    fg="#e0fbfc",
    font=("Consolas", FONT_SIZE, "bold"),
    bd=0,
    highlightthickness=0,
    padx=8,
    pady=8,
)
text_widget.pack()

tag_cache = set()


def get_tag(r, g, b):
    r = max(0, min(255, int(r)))
    g = max(0, min(255, int(g)))
    b = max(0, min(255, int(b)))
    hex_col = f"#{r:02x}{g:02x}{b:02x}"
    if hex_col not in tag_cache:
        text_widget.tag_configure(hex_col, foreground=hex_col)
        tag_cache.add(hex_col)
    return hex_col


def rot_y(v, ca, sa):
    return (v[0] * ca - v[2] * sa, v[1], v[0] * sa + v[2] * ca)


def tilt_x(v, ct, st):
    return (v[0], v[1] * ct - v[2] * st, v[1] * st + v[2] * ct)


def project_pt(v, ca, sa, ct, st):
    ry = rot_y(v, ca, sa)
    shifted = (ry[0], ry[1] - 3.65, ry[2])
    tx = tilt_x(shifted, ct, st)
    depth = tx[2] + 14.5
    if depth <= 0.15:
        return None
    scale = 78.0 / depth
    sx = WIDTH * 0.5 + tx[0] * scale * 1.96
    sy = HEIGHT * 0.53 - tx[1] * scale * 0.96
    return sx, sy, tx[2]


def rasterize_tri(screen, zbuf, p0, p1, p2, col_rgb, shade_factor):
    min_x = max(0, int(min(p0[0], p1[0], p2[0])))
    max_x = min(WIDTH - 1, int(max(p0[0], p1[0], p2[0])))
    min_y = max(0, int(min(p0[1], p1[1], p2[1])))
    max_y = min(HEIGHT - 1, int(max(p0[1], p1[1], p2[1])))
    if min_x > max_x or min_y > max_y:
        return

    denom = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
    if abs(denom) < 1e-6:
        return

    r_c = col_rgb[0] * shade_factor
    g_c = col_rgb[1] * shade_factor
    b_c = col_rgb[2] * shade_factor
    tag = get_tag(r_c, g_c, b_c)

    lum = max(0.0, min(1.0, shade_factor))
    ch_idx = min(len(RAMP) - 1, max(1, int(lum * (len(RAMP) - 1))))
    ch = RAMP[ch_idx]

    for y in range(min_y, max_y + 1):
        py = y + 0.5
        for x in range(min_x, max_x + 1):
            px = x + 0.5
            w0 = ((p1[1] - p2[1]) * (px - p2[0]) + (p2[0] - p1[0]) * (py - p2[1])) / denom
            w1 = ((p2[1] - p0[1]) * (px - p2[0]) + (p0[0] - p2[0]) * (py - p2[1])) / denom
            w2 = 1.0 - w0 - w1
            if w0 >= -0.02 and w1 >= -0.02 and w2 >= -0.02:
                z = w0 * p0[2] + w1 * p1[2] + w2 * p2[2]
                if z > zbuf[y][x]:
                    zbuf[y][x] = z
                    screen[y][x] = (ch, tag)


angle = 0.0
tick = 0
build_progress = 0.0
BUILD_SPEED = 0.020
santa_phase = 0


def render():
    global angle, tick, build_progress, santa_phase

    screen = [[(" ", None) for _ in range(WIDTH)] for _ in range(HEIGHT)]
    zbuf = [[-9999.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # 배경 눈
    snow_tag = get_tag(235, 245, 252)
    for sx, sy, ch in snowflakes:
        screen[sy][sx] = (ch, snow_tag)

    ca = math.cos(angle)
    sa = math.sin(angle)
    tilt = 0.24
    ct = math.cos(tilt)
    st = math.sin(tilt)

    # 밑면(0.0) -> 꼭대기 별(1.0)까지 마법이 올라가며 트리 완성
    if build_progress < 1.0:
        build_progress = min(1.0, build_progress + BUILD_SPEED)

    active_h = min_build_h + (max_build_h - min_build_h) * build_progress

    # 3D 메시 렌더링
    for v0, v1, v2, base_rgb, kind, b_h in triangles:
        if kind != "hill" and b_h > active_h:
            continue

        e1 = sub(v1, v0)
        e2 = sub(v2, v0)
        n = normalize(cross(e1, e2))
        diff = max(0.0, dot(n, LIGHT_DIR))

        if kind == "shadow":
            shade = 0.20
        elif kind == "snow_cap":
            shade = 0.68 + 0.32 * diff
        elif kind == "star":
            shade = 0.92 + 0.08 * math.sin(tick * 0.45)
        else:
            shade = 0.28 + 0.72 * diff

        p0 = project_pt(v0, ca, sa, ct, st)
        p1 = project_pt(v1, ca, sa, ct, st)
        p2 = project_pt(v2, ca, sa, ct, st)
        if p0 and p1 and p2:
            rasterize_tri(screen, zbuf, p0, p1, p2, base_rgb, shade)

    # 요정: 나무 주변을 빙그르르 돌며 밑면 -> 꼭대기 별까지 나선형 상승
    fairy_t = build_progress if build_progress < 1.0 else (0.5 + 0.5 * math.sin(tick * 0.035))
    fairy_y = max(0.15, fairy_t * (tree_height + 0.55))
    cone_r = max(0.9, 3.95 * (1.0 - min(0.85, fairy_y / (tree_height + 1.0))) + 0.72)
    spiral_ang = tick * 0.34 + fairy_t * 16.0

    fx_3d = cone_r * math.cos(spiral_ang)
    fz_3d = cone_r * math.sin(spiral_ang)
    f_proj = project_pt((fx_3d, fairy_y, fz_3d), ca, sa, ct, st)

    if f_proj:
        fx = int(f_proj[0])
        fy = int(f_proj[1])
        wing_tag = get_tag(255, 195, 225)
        body_tag = get_tag(255, 120, 175)
        wand_tag = get_tag(255, 238, 130)

        # 날개·모자·지팡이가 있는 요정 스프라이트
        fairy_sprite = [
            "   .^.   ",
            "~~<(o.o)>~~",
            "  /| |\\--*",
            "   / \\   ",
        ]
        for r_i, line in enumerate(fairy_sprite):
            for c_i, ch in enumerate(line):
                px = fx - 4 + c_i
                py = fy - 2 + r_i
                if ch != " " and 0 <= px < WIDTH and 0 <= py < HEIGHT:
                    if ch in ("~", "<", ">"):
                        t_use = wing_tag
                    elif ch in ("*", "^", "-"):
                        t_use = wand_tag
                    else:
                        t_use = body_tag
                    screen[py][px] = (ch, t_use)

        # 트리가 만들어지는 동안 요정 지팡이 주변에서 마법 글리터 분출
        if build_progress < 1.0:
            for _ in range(12):
                magic_glitter.append([
                    fx + random.uniform(-2.5, 2.5),
                    fy + random.uniform(-1.5, 2.0),
                    random.uniform(-0.85, 0.85),
                    random.uniform(-0.45, 0.75),
                    1.0,
                    get_tag(
                        random.choice([255, 255, 130, 255]),
                        random.choice([230, 140, 235, 195]),
                        random.choice([120, 190, 255, 130]),
                    ),
                ])

    # 글리터 파티클 업데이트
    next_glitter = []
    for g in magic_glitter:
        g[0] += g[2]
        g[1] += g[3]
        g[4] -= 0.075
        gx, gy = int(g[0]), int(g[1])
        if g[4] > 0 and 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
            ch_g = "*" if g[4] > 0.55 else ("+" if g[4] > 0.25 else ".")
            screen[gy][gx] = (ch_g, g[5])
            next_glitter.append(g)
    magic_glitter[:] = next_glitter

    # 트리가 완성된 뒤: 산타 + 썰매 + 루돌프 달빛 실루엣이 하늘을 지나며 인사 후 퇴장
    if build_progress >= 1.0:
        santa_phase += 1
        span = WIDTH + 60
        if santa_phase <= 155:
            p = santa_phase / 155.0
            sx_s = -52 + p * span
            sy_s = 6 + int(math.sin(santa_phase * 0.13) * 2)
            sil_tag = get_tag(210, 232, 245)
            nose_tag = get_tag(255, 75, 95)
            msg_tag = get_tag(255, 224, 130)
            for r_i, line in enumerate(SLEIGH_SILHOUETTE):
                for c_i, ch in enumerate(line):
                    px = int(sx_s) + c_i
                    py = sy_s + r_i
                    if ch != " " and 0 <= px < WIDTH and 0 <= py < HEIGHT:
                        if ch == "o":
                            use_t = nose_tag
                        elif ch in "MERRY XMAS":
                            use_t = msg_tag
                        else:
                            use_t = sil_tag
                        screen[py][px] = (ch, use_t)

    # 화면 갱신
    text_widget.delete("1.0", tk.END)
    for y in range(HEIGHT):
        chars_row = [cell[0] for cell in screen[y]]
        text_widget.insert(tk.END, "".join(chars_row) + ("\n" if y < HEIGHT - 1 else ""))
        for x in range(WIDTH):
            tag = screen[y][x][1]
            if tag:
                text_widget.tag_add(tag, f"{y + 1}.{x}", f"{y + 1}.{x + 1}")

    # 배경 눈 내리기
    for flake in snowflakes:
        flake[1] += 1
        flake[0] = (flake[0] + random.choice([-1, 0, 0, 1])) % WIDTH
        if flake[1] >= HEIGHT:
            flake[1] = 0
            flake[0] = random.randint(0, WIDTH - 1)

    angle += 0.055
    tick += 1
    root.after(45, render)


render()
root.mainloop()