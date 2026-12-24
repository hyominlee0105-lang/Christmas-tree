import math
import random
import tkinter as tk

# --- 화면 및 스타일 설정 ---
WIDTH = 136
HEIGHT = 58
BG_COLOR = "#040d14"
SHADE_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@"

# --- 1. 눈 쌓인 언덕 ---
hill_points = []
for _ in range(1900):
    r = math.sqrt(random.random()) * 5.7
    a = random.uniform(0, 2 * math.pi)
    x = r * math.cos(a)
    z = r * math.sin(a)
    y = -0.35 + 0.30 * math.exp(-(r ** 2) / 15.0)
    is_snow = random.random() < 0.75
    col = "#e6f4fa" if is_snow else "#4e768a"
    hill_points.append([x, y, z, col, "hill", is_snow])

# --- 2. 입체 전나무 + 잎 위 쌓인 눈 + 깊은 그림자 ---
tree_points = []
top_snow_points = []
layers = 8
tree_h = 8.8

for layer in range(layers):
    y_bot = layer * (tree_h / layers) * 0.84
    y_top = y_bot + 2.4
    r_bot = 3.7 * (1 - layer / (layers + 1.12))
    count = int(840 * (1 - layer / (layers + 2.1)))

    for _ in range(count):
        t = random.random() ** 0.72
        y = y_bot + t * (y_top - y_bot)
        r = r_bot * (1 - t) * random.uniform(0.66, 1.0)
        a = random.uniform(0, 2 * math.pi)

        wave = 1.0 + 0.16 * math.sin(a * 7 + layer * 0.9)
        droop = 0.16 * wave * (1.0 - t)
        x = r * wave * math.cos(a)
        z = r * wave * math.sin(a)
        py = y - droop

        # 가지 위쪽(t가 낮거나 가지 윗면/바깥쪽)에 눈이 쌓인 층
        cap_prob = max(0.0, (0.82 - t) * 0.55) * (0.5 + 0.5 * math.cos(a * 2 + layer))
        if random.random() < cap_prob and r > r_bot * 0.28:
            top_snow_points.append([x, py + 0.06, z, "#f4fbff", "snow_cap", 0.95])
        else:
            inner_ratio = r / max(0.15, r_bot * (1 - t))
            if inner_ratio < 0.52:
                col = "#0e2b20"
                bias = -0.42
            elif inner_ratio < 0.80:
                col = "#194a37"
                bias = -0.16
            else:
                col = "#2f855f"
                bias = 0.12
            tree_points.append([x, py, z, col, "tree", bias])

# --- 3. 금색 나선 가랜드 ---
garland_points = []
for i in range(440):
    t = i / 440
    y = t * tree_h * 0.92 + 0.25
    r = 3.58 * (1 - t * 0.92) + 0.09
    a = t * 12 * math.pi
    x = r * math.cos(a)
    z = r * math.sin(a)
    garland_points.append([x, y, z, "#ffd166", "garland", 0.25])

# --- 4. 예쁜 색감의 오너먼트 ---
ornament_palette = [
    "#ff4d6d",  # 루비 로즈
    "#ffb703",  # 샴페인 골드
    "#4cc9f0",  # 아이시 스카이
    "#ff8fa3",  # 코랄 핑크
    "#c77dff",  # 소프트 라벤더
    "#72efdd",  # 민트 글로우
]
ornament_points = []
for _ in range(78):
    t = random.uniform(0.07, 0.89)
    y = t * tree_h * 0.92
    r = 3.48 * (1 - t * 0.9)
    a = random.uniform(0, 2 * math.pi)
    cx, cy, cz = r * math.cos(a), y, r * math.sin(a)
    col = random.choice(ornament_palette)
    for _ in range(11):
        ornament_points.append([
            cx + random.uniform(-0.18, 0.18),
            cy + random.uniform(-0.18, 0.18),
            cz + random.uniform(-0.18, 0.18),
            col,
            "ornament",
            0.35,
        ])

# --- 5. 꼭대기 별 ---
star_points = []
star_y = tree_h + 0.45
for i in range(5):
    ang = math.pi / 2 + i * 2 * math.pi / 5
    for step in range(13):
        dist = step * 0.075
        star_points.append([
            dist * math.cos(ang),
            star_y + dist * math.sin(ang),
            random.uniform(-0.08, 0.08),
            "#ffe66d",
            "star",
            0.5,
        ])

# 위쪽(별/상단)부터 아래쪽으로 쏟아져 쌓이도록 정렬 (y가 큰 값 -> 작은 값 순)
all_tree_parts = star_points + top_snow_points + tree_points + garland_points + ornament_points
all_tree_parts.sort(key=lambda p: (-p[1], random.random()))
ordered_tree_points = all_tree_parts

# --- 6. 배경 눈송이 ---
snowflakes = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "*", "·"])]
    for _ in range(135)
]

# --- 7. 고밀도 크리스마스 요정 스프라이트 ---
FAIRY_RIGHT_WAND = [
    "    /\\    ",
    "   /  \\   ",
    "  /____\\  ",
    "  ( ^ ^ ) ",
    "~< /||\\ >~---*",
    "  /  /\\  \\",
    " *  /  \\  ",
]

FAIRY_LEFT_WAND = [
    "    /\\    ",
    "   /  \\   ",
    "  /____\\  ",
    " ( ^ ^ )  ",
    "*---~< /||\\ >~",
    "  /  /\\  \\",
    "    /  \\  *",
]

# --- 8. 산타 + 썰매 + 루돌프 스프라이트 ---
SANTA_SLEIGH = [
    "        .--.          _.._      .-\"\"-.   ",
    "       /  o \\        /    \\    /  . . \\  ",
    "      |  __  |======|  ()  |==|  (o)   | ",
    "      |_|  |_|      |______|   \\  --- /  ",
    "   .---'----'---.   /      \\    '-..-'   ",
    "  /  HO HO HO!  \\ /   ()   \\    /  \\    ",
    " |  MERRY XMAS!  |==========|  /    \\   ",
    "  \\_____________/_\\________/_/__/  \\__\\  ",
    "    ~~~~~~~~~~~~~  ~~~~~~~~~~  ~~~~  ~~~ ",
]

# 쏟아지는 글리터 입자: [x, y, vy, vx, target_x, target_y, color, landed]
falling_glitter = []

root = tk.Tk()
root.title("Magic 3D ASCII Christmas Tree & Santa")
root.configure(bg=BG_COLOR)

text_widget = tk.Text(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG_COLOR,
    fg="#e0fbfc",
    font=("Consolas", 8, "bold"),
    bd=0,
    highlightthickness=0,
    padx=10,
    pady=10,
)
text_widget.pack()

all_colors = [
    "#e6f4fa", "#4e768a", "#f4fbff", "#0e2b20", "#194a37", "#2f855f",
    "#ffd166", "#ffe66d", "#f8f9fa", "#ff9ebb", "#90e0ef", "#fff3b0",
    "#ff595e", "#ffca3a", "#ffffff", "#d62828", "#8d5b4c",
] + ornament_palette

for c in all_colors:
    text_widget.tag_configure(c, foreground=c)

angle = 0.0
tick = 0
revealed_count = 0
BUILD_FRAMES = 105
santa_tick = 0


def project_3d(px, py, pz, cos_a, sin_a, cos_t, sin_t):
    rx = px * cos_a - pz * sin_a
    rz = px * sin_a + pz * cos_a
    ry = py - 3.6
    y_rot = ry * cos_t - rz * sin_t
    z_rot = ry * sin_t + rz * cos_t
    depth = z_rot + 14.5
    if depth <= 0.1:
        return None
    scale = 54.0 / depth
    sx = WIDTH / 2 + rx * scale * 1.92
    sy = HEIGHT / 2 - y_rot * scale * 0.96
    return sx, sy, z_rot


def spawn_downward_glitter(target_p, fairy_x, fairy_y, wand_offset_x, cos_a, sin_a, cos_t, sin_t):
    proj = project_3d(target_p[0], target_p[1], target_p[2], cos_a, sin_a, cos_t, sin_t)
    if not proj:
        return
    tx, ty, _ = proj
    start_x = fairy_x + wand_offset_x + random.uniform(-1.5, 1.5)
    start_y = fairy_y + 4.0  # 지팡이 끝에서 아래쪽으로 시작
    col = random.choice(["#fff3b0", "#ffe66d", "#ff9ebb", "#90e0ef", target_p[3]])
    falling_glitter.append([
        start_x,
        start_y,
        random.uniform(0.9, 1.6),   # 아래(+y)로 쏟아지는 속도
        random.uniform(-0.25, 0.25),
        tx,
        ty,
        col,
    ])


def draw_sprite(screen, colors, sprite, x_pos, y_pos, primary_col, accent_col="#ffe66d"):
    for r_i, line in enumerate(sprite):
        sy = int(y_pos) + r_i
        for c_i, ch in enumerate(line):
            sx = int(x_pos) + c_i
            if ch != " " and 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                if ch in ("*", "o", "^", "/", "\\", "=", "-", "~"):
                    col = accent_col if ch in ("*", "o", "^") else primary_col
                else:
                    col = primary_col
                screen[sy][sx] = ch
                colors[sy][sx] = col


def render():
    global angle, tick, revealed_count, santa_tick

    screen = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]
    colors = [[None for _ in range(WIDTH)] for _ in range(HEIGHT)]
    zbuf = [[-999.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # 배경 눈
    for sx, sy, ch in snowflakes:
        screen[sy][sx] = ch
        colors[sy][sx] = "#f8f9fa"

    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    tilt = 0.23
    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)

    # 요정 2명: 서로 반대 방향으로 나무 주변 궤도를 공전
    orbit_rx = 4.55
    orbit_rz = 1.65
    theta1 = tick * 0.055              # 시계 방향
    theta2 = -tick * 0.055 + math.pi   # 반시계 방향

    f1_3d = project_3d(orbit_rx * math.cos(theta1), 4.2 + math.sin(tick * 0.18) * 0.35, orbit_rz * math.sin(theta1), cos_a, sin_a, cos_t, sin_t)
    f2_3d = project_3d(orbit_rx * math.cos(theta2), 4.2 + math.cos(tick * 0.18) * 0.35, orbit_rz * math.sin(theta2), cos_a, sin_a, cos_t, sin_t)

    f1_x = max(2, min(WIDTH - 16, int(f1_3d[0]) - 5)) if f1_3d else 12
    f1_y = max(4, min(HEIGHT - 12, int(f1_3d[1]) - 3)) if f1_3d else 18
    f2_x = max(2, min(WIDTH - 16, int(f2_3d[0]) - 5)) if f2_3d else WIDTH - 20
    f2_y = max(4, min(HEIGHT - 12, int(f2_3d[1]) - 3)) if f2_3d else 18

    # 위에서 아래로 쏟아지는 글리터 생성 (트리가 완성될 때까지)
    if revealed_count < len(ordered_tree_points):
        step_add = max(1, len(ordered_tree_points) // BUILD_FRAMES)
        next_count = min(len(ordered_tree_points), revealed_count + step_add)
        for idx in range(revealed_count, next_count):
            if idx % 2 == 0:
                spawn_downward_glitter(ordered_tree_points[idx], f1_x, f1_y, 12, cos_a, sin_a, cos_t, sin_t)
            else:
                spawn_downward_glitter(ordered_tree_points[idx], f2_x, f2_y, 0, cos_a, sin_a, cos_t, sin_t)
        revealed_count = next_count

    active_points = hill_points + ordered_tree_points[:revealed_count]

    # 3D 투영 + 그림자 + 눈 쌓인 잎 렌더링
    for px, py, pz, base_col, kind, bias in active_points:
        proj = project_3d(px, py, pz, cos_a, sin_a, cos_t, sin_t)
        if not proj:
            continue
        sx_f, sy_f, z_rot = proj
        sx = int(sx_f)
        sy = int(sy_f)

        if 0 <= sx < WIDTH and 0 <= sy < HEIGHT and z_rot > zbuf[sy][sx]:
            zbuf[sy][sx] = z_rot
            shade = max(0.0, min(1.0, (z_rot + 5.2) / 9.8 + bias))

            if kind == "star":
                ch = random.choice(["@", "#", "*", "%"])
                col = "#ffe66d"
            elif kind == "ornament":
                ch = "@" if shade > 0.55 else ("o" if shade > 0.25 else "+")
                col = base_col
            elif kind == "garland":
                ch = "*" if shade > 0.45 else "+"
                col = "#ffd166"
            elif kind == "snow_cap":
                ch = "#" if shade > 0.65 else ("*" if shade > 0.35 else "+")
                col = "#f4fbff"
            elif kind == "hill":
                idx_c = min(len(SHADE_CHARS) - 1, max(1, int(shade * 26)))
                ch = SHADE_CHARS[idx_c]
                col = "#e6f4fa" if base_col == "#e6f4fa" else "#4e768a"
            else:
                idx_c = min(len(SHADE_CHARS) - 1, max(1, int(shade * (len(SHADE_CHARS) - 1))))
                ch = SHADE_CHARS[idx_c]
                if shade > 0.60:
                    col = "#2f855f"
                elif shade > 0.32:
                    col = "#194a37"
                else:
                    col = "#0e2b20"

            screen[sy][sx] = ch
            colors[sy][sx] = col

    # 위에서 아래로 쏟아지는 글리터 업데이트
    next_glitter = []
    for g in falling_glitter:
        g[1] += g[2]  # 아래로 쏟아짐
        g[0] += g[3] + (g[4] - g[0]) * 0.04  # 목표 열 쪽으로 살짝 유도
        gx, gy = int(g[0]), int(g[1])
        if 0 <= gx < WIDTH and 0 <= gy < HEIGHT:
            screen[gy][gx] = random.choice(["|", ":", ".", "*"])
            colors[gy][gx] = g[6]
        if gy < min(HEIGHT - 2, int(g[5]) + 2):
            next_glitter.append(g)
    falling_glitter[:] = next_glitter

    # 요정 2명 그리기 (깊이 순으로 앞뒤 정리)
    f1_depth = f1_3d[2] if f1_3d else 0.0
    f2_depth = f2_3d[2] if f2_3d else 0.0
    fairies = [
        (f1_depth, f1_x, f1_y, FAIRY_RIGHT_WAND, "#ff9ebb", "#ffe66d"),
        (f2_depth, f2_x, f2_y, FAIRY_LEFT_WAND, "#90e0ef", "#fff3b0"),
    ]
    fairies.sort(key=lambda item: item[0])
    for _, fx, fy, spr, p_col, a_col in fairies:
        draw_sprite(screen, colors, spr, fx, fy, p_col, a_col)

    # 트리가 완성된 뒤 산타 + 썰매 + 루돌프 등장 -> 인사 -> 퇴장
    if revealed_count >= len(ordered_tree_points):
        santa_tick += 1
        # 0~55: 왼쪽에서 등장, 55~115: 중앙 상단에서 인사, 115~175: 오른쪽으로 떠나기
        if santa_tick <= 55:
            prog = santa_tick / 55.0
            sx_pos = -42 + (WIDTH // 2 - 20 + 42) * prog
        elif santa_tick <= 115:
            sx_pos = WIDTH // 2 - 20 + math.sin(santa_tick * 0.25) * 1.5
        elif santa_tick <= 175:
            prog = (santa_tick - 115) / 60.0
            sx_pos = (WIDTH // 2 - 20) + (WIDTH + 10 - (WIDTH // 2 - 20)) * prog
        else:
            sx_pos = None

        if sx_pos is not None:
            sy_pos = 4 + math.sin(santa_tick * 0.2) * 1.2
            draw_sprite(screen, colors, SANTA_SLEIGH, sx_pos, sy_pos, "#ff595e", "#ffe66d")

    # 화면 갱신
    text_widget.delete("1.0", tk.END)
    for y in range(HEIGHT):
        row_str = "".join(screen[y])
        text_widget.insert(tk.END, row_str + ("\n" if y < HEIGHT - 1 else ""))
        for x in range(WIDTH):
            c = colors[y][x]
            if c:
                text_widget.tag_add(c, f"{y + 1}.{x}", f"{y + 1}.{x + 1}")

    # 배경 눈 내리기
    for flake in snowflakes:
        flake[1] += 1
        flake[0] = (flake[0] + random.choice([-1, 0, 0, 1])) % WIDTH
        if flake[1] >= HEIGHT:
            flake[1] = 0
            flake[0] = random.randint(0, WIDTH - 1)

    angle += 0.06
    tick += 1
    root.after(65, render)


render()
root.mainloop()