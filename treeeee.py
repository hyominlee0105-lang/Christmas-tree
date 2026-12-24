import math
import random
import tkinter as tk

# --- 고해상도 + 작은 폰트로 정교함 확보 ---
WIDTH = 184
HEIGHT = 76
BG_COLOR = "#040d14"
FONT_SIZE = 6
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@"

# 빛 방향 (정면 약간 위·오른쪽에서 비춤)
LIGHT_DIR = (0.45, 0.72, 0.52)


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


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def scale_vec(v, s):
    return (v[0] * s, v[1] * s, v[2] * s)


# 3D 삼각형 메시 요소:
# (v0, v1, v2, base_rgb, kind, build_height)
triangles = []


def add_tri(v0, v1, v2, rgb, kind, build_h=None):
    if build_h is None:
        build_h = (v0[1] + v1[1] + v2[1]) / 3.0
    triangles.append((v0, v1, v2, rgb, kind, build_h))


# 1. 눈 쌓인 언덕 (3D 격자 메시)
hill_res = 28
hill_radius = 5.4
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
            y = -0.35 + 0.36 * math.exp(-(r * r) / 13.0) + 0.03 * math.sin(x * 2.3) * math.cos(z * 2.3)
            pts.append((x, y, z))

        r_mid = math.sqrt(pts[0][0] ** 2 + pts[0][2] ** 2)
        if r_mid <= hill_radius * 1.05:
            is_snow = (i + j) % 3 != 0
            col = (218, 238, 248) if is_snow else (86, 128, 148)
            add_tri(pts[0], pts[1], pts[2], col, "hill", -1.0)
            add_tri(pts[0], pts[2], pts[3], col, "hill", -1.0)

# 2. 입체 3D 전나무(여러 단의 원뿔 + 가지 끝 쌓인 눈)
tiers = 8
tree_height = 8.6
radial_segs = 36

for tier in range(tiers):
    frac = tier / tiers
    y_base = frac * tree_height * 0.85
    y_tip = min(tree_height, y_base + 2.25)
    r_base = 3.65 * (1.0 - frac * 0.82)
    r_tip = 0.08

    for s in range(radial_segs):
        a0 = (s / radial_segs) * 2.0 * math.pi
        a1 = ((s + 1) / radial_segs) * 2.0 * math.pi

        # 가지 울퉁불퉁함 + 아래 처짐
        w0 = 1.0 + 0.14 * math.sin(a0 * 6 + tier * 1.1)
        w1 = 1.0 + 0.14 * math.sin(a1 * 6 + tier * 1.1)
        droop = 0.14 * (1.0 - frac * 0.4)

        p_bot0 = (r_base * w0 * math.cos(a0), y_base - droop, r_base * w0 * math.sin(a0))
        p_bot1 = (r_base * w1 * math.cos(a1), y_base - droop, r_base * w1 * math.sin(a1))
        p_top0 = (r_tip * math.cos(a0), y_tip, r_tip * math.sin(a0))
        p_top1 = (r_tip * math.cos(a1), y_tip, r_tip * math.sin(a1))

        # 단 아래쪽은 어두운 그림자, 위쪽은 밝은 잎
        col_dark = (22, 68, 50)
        col_mid = (42, 118, 86)
        col_bright = (74, 165, 122)

        add_tri(p_bot0, p_bot1, p_top1, col_mid, "tree")
        add_tri(p_bot0, p_top1, p_top0, col_bright, "tree")

        # 가지 윗면/바깥쪽 눈 쌓인 얇은 층
        if tier < tiers - 1 and s % 2 == 0:
            sn_bot0 = (p_bot0[0] * 0.96, p_bot0[1] + 0.07, p_bot0[2] * 0.96)
            sn_bot1 = (p_bot1[0] * 0.96, p_bot1[1] + 0.07, p_bot1[2] * 0.96)
            sn_mid0 = (p_bot0[0] * 0.55, (p_bot0[1] + p_top0[1]) * 0.5 + 0.08, p_bot0[2] * 0.55)
            sn_mid1 = (p_bot1[0] * 0.55, (p_bot1[1] + p_top1[1]) * 0.5 + 0.08, p_bot1[2] * 0.55)
            add_tri(sn_bot0, sn_bot1, sn_mid1, (240, 250, 255), "snow_cap")
            add_tri(sn_bot0, sn_mid1, sn_mid0, (240, 250, 255), "snow_cap")

        # 단 밑면 그림자 캡
        center_bot = (0.0, y_base - droop - 0.05, 0.0)
        add_tri(p_bot1, p_bot0, center_bot, col_dark, "shadow")

# 3. 3D 오너먼트 구 (다각면 구 메시)
ornament_colors = [
    (255, 77, 109),   # 루비 레드
    (255, 195, 35),   # 샴페인 골드
    (76, 201, 240),   # 아이시 블루
    (255, 143, 163),  # 코랄 핑크
    (199, 125, 255),  # 소프트 라벤더
    (114, 239, 221),  # 에메랄드 민트
]

rng_orn = random.Random(2026)
for idx in range(44):
    t = 0.10 + (idx / 44.0) * 0.78
    oy = t * tree_height * 0.85 + 0.25
    orad = 3.55 * (1.0 - t * 0.82) * 0.92
    oa = idx * 2.39996  # 황금각 분포
    cx, cz = orad * math.cos(oa), orad * math.sin(oa)
    radius_ball = 0.20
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

# 4. 3D 꼭대기 별 (입체 5각 별)
star_center_y = tree_height + 0.55
star_pts_outer = []
star_pts_inner = []
for k in range(5):
    ang_o = math.pi / 2 + k * 2 * math.pi / 5
    ang_i = ang_o + math.pi / 5
    star_pts_outer.append((0.68 * math.cos(ang_o), star_center_y + 0.68 * math.sin(ang_o)))
    star_pts_inner.append((0.28 * math.cos(ang_i), star_center_y + 0.28 * math.sin(ang_i)))

star_ring = []
for k in range(5):
    star_ring.append(star_pts_outer[k])
    star_ring.append(star_pts_inner[k])

front_apex = (0.0, star_center_y, 0.16)
back_apex = (0.0, star_center_y, -0.16)
star_col = (255, 232, 115)
for k in range(len(star_ring)):
    p_a = star_ring[k]
    p_b = star_ring[(k + 1) % len(star_ring)]
    va = (p_a[0], p_a[1], 0.0)
    vb = (p_b[0], p_b[1], 0.0)
    add_tri(va, vb, front_apex, star_col, "star", tree_height + 0.3)
    add_tri(vb, va, back_apex, star_col, "star", tree_height + 0.3)

# 높이순 정렬 (밑면 -> 꼭대기 별 순으로 요정이 나선형으로 올라가며 완성)
triangles.sort(key=lambda item: item[5])
max_build_h = max(item[5] for item in triangles)
min_build_h = min(item[5] for item in triangles)

# 배경 눈송이
snowflakes = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "·", "*"])]
    for _ in range(160)
]

# 글리터 입자: [x, y, vx, vy, life, color]
glitter_trail = []

# 깔끔한 실루엣 산타 + 썰매 + 루돌프 (2D 투영 좌표용)
SANTA_SILHOUETTE = [
    "                     .--.          .-\"-.     ",
    "                    / o  \\        / . . \\    ",
    "                   |  __  |======| (o)   |   ",
    "                   |_|  |_|       \\ --- /    ",
    "                .---'----'---.     '-..-'    ",
    "               /  MERRY XMAS! \\    /  \\      ",
    "              /________________\\  /    \\     ",
    "                \\______________/ /______\\    ",
    "                  ~~~~~~~~~~~~  ~~    ~~     ",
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

# 미리 사용할 색상 태그 캐시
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
    shifted = (ry[0], ry[1] - 3.6, ry[2])
    tx = tilt_x(shifted, ct, st)
    depth = tx[2] + 14.5
    if depth <= 0.15:
        return None
    scale = 76.0 / depth
    sx = WIDTH * 0.5 + tx[0] * scale * 1.95
    sy = HEIGHT * 0.52 - tx[1] * scale * 0.96
    return sx, sy, tx[2]


def rasterize_tri(screen, zbuf, p0, p1, p2, col_rgb, shade_factor):
    # 화면 영역 클리핑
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
build_progress = 0.0  # 0.0 -> 1.0 (밑면에서 꼭대기 별까지 올라가는 진행도)
BUILD_SPEED = 0.022   # 빠르고 부드럽게 밑면부터 별까지 완성
santa_phase = 0


def render():
    global angle, tick, build_progress, santa_phase

    screen = [[(" ", None) for _ in range(WIDTH)] for _ in range(HEIGHT)]
    zbuf = [[-9999.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # 배경 눈
    snow_tag = get_tag(235, 244, 250)
    for sx, sy, ch in snowflakes:
        screen[sy][sx] = (ch, snow_tag)

    ca = math.cos(angle)
    sa = math.sin(angle)
    tilt = 0.24
    ct = math.cos(tilt)
    st = math.sin(tilt)

    # 밑면 -> 꼭대기 별까지 마법이 올라가는 현재 높이 기준
    if build_progress < 1.0:
        build_progress = min(1.0, build_progress + BUILD_SPEED)

    active_h = min_build_h + (max_build_h - min_build_h) * build_progress

    # 3D 메시 렌더링
    for v0, v1, v2, base_rgb, kind, b_h in triangles:
        if kind != "hill" and b_h > active_h:
            continue

        # 법선 벡터 계산 및 조명 셰이딩
        e1 = sub(v1, v0)
        e2 = sub(v2, v0)
        n = normalize(cross(e1, e2))
        diff = max(0.0, dot(n, LIGHT_DIR))
        # 뒤집힌 면은 은은한 주변광 + 그림자 처리
        if kind == "shadow":
            shade = 0.22
        elif kind == "snow_cap":
            shade = 0.65 + 0.35 * diff
        elif kind == "star":
            shade = 0.92 + 0.08 * math.sin(tick * 0.4)
        else:
            shade = 0.26 + 0.74 * diff

        p0 = project_pt(v0, ca, sa, ct, st)
        p1 = project_pt(v1, ca, sa, ct, st)
        p2 = project_pt(v2, ca, sa, ct, st)
        if p0 and p1 and p2:
            rasterize_tri(screen, zbuf, p0, p1, p2, base_rgb, shade)

    # 요정 1명: 트리를 돌면서 밑면 -> 꼭대기 별까지 나선형으로 올라가며 마법 부림
    spiral_t = build_progress if build_progress < 1.0 else (0.5 + 0.5 * math.sin(tick * 0.04))
    fairy_y = max(0.2, spiral_t * (tree_height + 0.6))
    # 현재 높이에 맞는 트리 반경 바깥쪽을 나선으로 공전
    cone_r = max(0.95, 3.85 * (1.0 - min(0.85, fairy_y / (tree_height + 1.0))) + 0.75)
    spiral_angle = tick * 0.28 + spiral_t * 14.0

    fx_3d = cone_r * math.cos(spiral_angle)
    fz_3d = cone_r * math.sin(spiral_angle)
    f_proj = project_pt((fx_3d, fairy_y, fz_3d), ca, sa, ct, st)

    if f_proj:
        fx = int(f_proj[0])
        fy = int(f_proj[1])
        fairy_col = get_tag(255, 165, 205)
        wand_col = get_tag(255, 235, 130)

        # 정교한 미니 요정 스프라이트
        fairy_art = [
            "  .^.  ",
            "~(o.o)~",
            " /| |\\*",
            "  / \\  ",
        ]
        for r_i, line in enumerate(fairy_art):
            for c_i, ch in enumerate(line):
                px = fx - 3 + c_i
                py = fy - 2 + r_i
                if ch != " " and 0 <= px < WIDTH and 0 <= py < HEIGHT:
                    t_use = wand_col if ch in ("*", "^") else fairy_col
                    screen[py][px] = (ch, t_use)

        # 트리가 만들어지는 동안 요정 주변에 글리터 생성
        if build_progress < 1.0:
            for _ in range(8):
                glitter_trail.append([
                    fx + random.uniform(-2.0, 2.0),
                    fy + random.uniform(-1.0, 2.0),
                    random.uniform(-0.7, 0.7),
                    random.uniform(-0.3, 0.8),
                    1.0,
                    get_tag(
                        random.choice([255, 255, 140, 255]),
                        random.choice([230, 150, 235, 200]),
                        random.choice([120, 190, 255, 130]),
                    ),
                ])

    # 글리터 잔상 업데이트
    next_glitter = []
    for g in glitter_trail:
        g[0] += g[2]
        g[1] += g[3]
        g[4] -= 0.08
        gx, gy = int(g[0]), int(g[1])
        if g[4] > 0 and 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
            ch_g = "*" if g[4] > 0.5 else ("+" if g[4] > 0.25 else ".")
            screen[gy][gx] = (ch_g, g[5])
            next_glitter.append(g)
    glitter_trail[:] = next_glitter

    # 트리가 완성된 뒤: 산타 + 썰매 + 루돌프 실루엣/그림자가 하늘을 가로지르며 인사 후 퇴장
    if build_progress >= 1.0:
        santa_phase += 1
        total_span = WIDTH + 54
        if santa_phase <= 150:
            p = santa_phase / 150.0
            sx_s = -46 + p * total_span
            sy_s = 7 + int(math.sin(santa_phase * 0.14) * 2)
            # 달빛 실루엣 & 은은한 그림자 색상
            sil_tag = get_tag(220, 238, 248)
            accent_tag = get_tag(255, 110, 125)
            for r_i, line in enumerate(SANTA_SILHOUETTE):
                for c_i, ch in enumerate(line):
                    px = int(sx_s) + c_i
                    py = sy_s + r_i
                    if ch != " " and 0 <= px < WIDTH and 0 <= py < HEIGHT:
                        use_t = accent_tag if ch in ("M", "E", "R", "Y", "X", "A", "S", "!", "o") else sil_tag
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