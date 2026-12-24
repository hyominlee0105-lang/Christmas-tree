import math
import random
import tkinter as tk

# --- 화면 및 스타일 설정 ---
WIDTH = 128
HEIGHT = 54
BG_COLOR = "#051018"
SHADE_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@"

# --- 1. 눈 쌓인 언덕 (쌓인 눈 + 그림자 포함) ---
hill_points = []
for _ in range(1800):
    r = math.sqrt(random.random()) * 5.6
    a = random.uniform(0, 2 * math.pi)
    x = r * math.cos(a)
    z = r * math.sin(a)
    y = -0.35 + 0.32 * math.exp(-(r ** 2) / 15.0)
    is_snow = random.random() < 0.72
    col = "#e8f4f8" if is_snow else "#5c8599"
    hill_points.append([x, y, z, col, "hill", is_snow])

# --- 2. 입체 전나무 + 가지 위 쌓인 눈 + 안쪽 그림자 ---
tree_points = []
layers = 8
tree_h = 8.8
for layer in range(layers):
    y_bot = layer * (tree_h / layers) * 0.84
    y_top = y_bot + 2.35
    r_bot = 3.65 * (1 - layer / (layers + 1.15))
    count = int(780 * (1 - layer / (layers + 2.2)))

    for _ in range(count):
        t = random.random() ** 0.72
        y = y_bot + t * (y_top - y_bot)
        r = r_bot * (1 - t) * random.uniform(0.68, 1.0)
        a = random.uniform(0, 2 * math.pi)

        wave = 1.0 + 0.15 * math.sin(a * 7 + layer * 0.9)
        droop = 0.14 * wave * (1.0 - t)
        x = r * wave * math.cos(a)
        z = r * wave * math.sin(a)
        py = y - droop

        # 가지 위쪽 면에 눈이 쌓인 표현
        snow_chance = max(0.0, (0.78 - t) * 0.42) * (0.55 + 0.45 * math.cos(a * 3 + layer))
        if random.random() < snow_chance and r > r_bot * 0.25:
            tree_points.append([x, py + 0.04, z, "#f1faee", "snow_cap", 0.9])
        else:
            # 안쪽일수록(r이 작을수록) 어두운 그림자 잎
            inner_ratio = r / max(0.15, r_bot * (1 - t))
            if inner_ratio < 0.55:
                col = "#123528"
                shadow_bias = -0.35
            elif inner_ratio < 0.82:
                col = "#1f5c43"
                shadow_bias = -0.12
            else:
                col = "#36946b"
                shadow_bias = 0.12
            tree_points.append([x, py, z, col, "tree", shadow_bias])

# --- 3. 금색 나선 가랜드 ---
garland_points = []
for i in range(420):
    t = i / 420
    y = t * tree_h * 0.92 + 0.25
    r = 3.55 * (1 - t * 0.92) + 0.09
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
for _ in range(72):
    t = random.uniform(0.07, 0.89)
    y = t * tree_h * 0.92
    r = 3.45 * (1 - t * 0.9)
    a = random.uniform(0, 2 * math.pi)
    cx, cy, cz = r * math.cos(a), y, r * math.sin(a)
    col = random.choice(ornament_palette)
    for _ in range(11):
        ornament_points.append([
            cx + random.uniform(-0.19, 0.19),
            cy + random.uniform(-0.19, 0.19),
            cz + random.uniform(-0.19, 0.19),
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

# 트리 본체 전체를 마법 글리터가 날아와 쌓이는 순서대로 정렬
magic_targets = []
for p in tree_points + garland_points + ornament_points + star_points:
    # 아래쪽부터 점차 위로 쌓이면서 약간씩 섞이도록 정렬 키 생성
    build_order = p[1] + random.uniform(-0.65, 0.65)
    magic_targets.append((build_order, p))
magic_targets.sort(key=lambda item: item[0])
ordered_tree_points = [item[1] for item in magic_targets]

# --- 6. 배경 눈송이 ---
snowflakes = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "*", "·"])]
    for _ in range(130)
]

# --- 7. 아스키 크리스마스 요정 2명 (좌측/우측 쌍) ---
FAIRY_SPRITE = [
    "  . *.  ",
    "  (o o) ",
    "~< /|\\ >~",
    "   / \\  ",
]

glitter_sparks = []  # 날아가는 마법 글리터: [x, y, tx, ty, progress, color]

# --- GUI 설정 ---
root = tk.Tk()
root.title("Magic 3D ASCII Christmas Tree")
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
    "#e8f4f8", "#5c8599", "#f1faee", "#123528", "#1f5c43", "#36946b",
    "#ffd166", "#ffe66d", "#f8f9fa", "#ff9ebb", "#90e0ef", "#fff3b0",
] + ornament_palette

for c in all_colors:
    text_widget.tag_configure(c, foreground=c)

angle = 0.0
tick = 0
revealed_count = 0
BUILD_FRAMES = 95


def spawn_glitter_to_target(target_p, side, cos_a, sin_a, cos_t, sin_t):
    px, py, pz, col, _, _ = target_p
    rx = px * cos_a - pz * sin_a
    rz = px * sin_a + pz * cos_a
    ry = py - 3.6
    y_rot = ry * cos_t - rz * sin_t
    z_rot = ry * sin_t + rz * cos_t
    depth = z_rot + 14.5
    if depth <= 0.1:
        return
    scale = 54.0 / depth
    tx = WIDTH / 2 + rx * scale * 1.92
    ty = HEIGHT / 2 - y_rot * scale * 0.96

    if side == "left":
        sx = 14 + math.sin(tick * 0.35) * 2
        sy = HEIGHT * 0.42 + math.cos(tick * 0.28) * 3
    else:
        sx = WIDTH - 15 + math.cos(tick * 0.35) * 2
        sy = HEIGHT * 0.42 + math.sin(tick * 0.28) * 3

    spark_col = random.choice(["#fff3b0", "#ff9ebb", "#90e0ef", col])
    glitter_sparks.append([sx, sy, tx, ty, 0.0, spark_col])


def draw_fairy(screen, colors, fx, fy, wand_dir, body_col, wing_col):
    # 요정 본체
    for r_i, line in enumerate(FAIRY_SPRITE):
        sy = int(fy) + r_i
        for c_i, ch in enumerate(line):
            sx = int(fx) + c_i
            if ch != " " and 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                screen[sy][sx] = ch
                colors[sy][sx] = wing_col if ch in ("~", "<", ">", ".") else body_col

    # 마법 지팡이 끝
    wx = int(fx) + (8 * wand_dir)
    wy = int(fy) + 1
    if 0 <= wx < WIDTH and 0 <= wy < HEIGHT:
        screen[wy][wx] = "/" if wand_dir > 0 else "\\"
        colors[wy][wx] = "#ffe66d"
    tip_x = wx + wand_dir
    tip_y = wy - 1
    if 0 <= tip_x < WIDTH and 0 <= tip_y < HEIGHT:
        screen[tip_y][tip_x] = random.choice(["*", "+", "✦"]) if "✦" in SHADE_CHARS else "*"
        colors[tip_y][tip_x] = "#fff3b0"


def render():
    global angle, tick, revealed_count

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

    # 마법이 진행되는 동안 트리가 점차 쌓임
    if revealed_count < len(ordered_tree_points):
        step_add = max(1, len(ordered_tree_points) // BUILD_FRAMES)
        next_count = min(len(ordered_tree_points), revealed_count + step_add)
        for idx in range(revealed_count, next_count):
            side = "left" if idx % 2 == 0 else "right"
            spawn_glitter_to_target(ordered_tree_points[idx], side, cos_a, sin_a, cos_t, sin_t)
        revealed_count = next_count

    active_points = hill_points + ordered_tree_points[:revealed_count]

    # 3D 투영 + 그림자 + 아스키 음영 렌더링
    for px, py, pz, base_col, kind, bias in active_points:
        rx = px * cos_a - pz * sin_a
        rz = px * sin_a + pz * cos_a
        ry = py - 3.6

        y_rot = ry * cos_t - rz * sin_t
        z_rot = ry * sin_t + rz * cos_t

        depth = z_rot + 14.5
        if depth <= 0.1:
            continue

        scale = 54.0 / depth
        sx = int(WIDTH / 2 + rx * scale * 1.92)
        sy = int(HEIGHT / 2 - y_rot * scale * 0.96)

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
                ch = "#" if shade > 0.65 else ("*" if shade > 0.35 else ".")
                col = "#f1faee"
            elif kind == "hill":
                idx_c = min(len(SHADE_CHARS) - 1, max(1, int(shade * 26)))
                ch = SHADE_CHARS[idx_c]
                col = "#e8f4f8" if base_col == "#e8f4f8" else "#5c8599"
            else:
                idx_c = min(len(SHADE_CHARS) - 1, max(1, int(shade * (len(SHADE_CHARS) - 1))))
                ch = SHADE_CHARS[idx_c]
                if shade > 0.62:
                    col = "#36946b"
                elif shade > 0.34:
                    col = "#1f5c43"
                else:
                    col = "#123528"

            screen[sy][sx] = ch
            colors[sy][sx] = col

    # 날아가는 글리터 업데이트 및 그리기
    next_sparks = []
    for sp in glitter_sparks:
        sp[4] += 0.14
        t_prog = min(1.0, sp[4])
        # 부드러운 포물선 곡선
        cur_x = int(sp[0] + (sp[2] - sp[0]) * t_prog)
        cur_y = int(sp[1] + (sp[3] - sp[1]) * t_prog - math.sin(t_prog * math.pi) * 5.0)
        if 0 <= cur_x < WIDTH and 0 <= cur_y < HEIGHT:
            screen[cur_y][cur_x] = random.choice(["*", "+", ".", "o"])
            colors[cur_y][cur_x] = sp[5]
        if t_prog < 1.0:
            next_sparks.append(sp)
    glitter_sparks[:] = next_sparks

    # 요정 2명 표시 (마법이 끝난 뒤에도 살짝 떠다니며 반짝임)
    bob = math.sin(tick * 0.22) * 2.2
    draw_fairy(screen, colors, 7, HEIGHT * 0.42 + bob, 1, "#ff9ebb", "#fff3b0")
    draw_fairy(screen, colors, WIDTH - 15, HEIGHT * 0.42 - bob, -1, "#90e0ef", "#fff3b0")

    # 화면 출력 갱신
    text_widget.delete("1.0", tk.END)
    for y in range(HEIGHT):
        row_str = "".join(screen[y])
        text_widget.insert(tk.END, row_str + ("\n" if y < HEIGHT - 1 else ""))
        for x in range(WIDTH):
            c = colors[y][x]
            if c:
                text_widget.tag_add(c, f"{y + 1}.{x}", f"{y + 1}.{x + 1}")

    # 눈 내리기
    for flake in snowflakes:
        flake[1] += 1
        flake[0] = (flake[0] + random.choice([-1, 0, 0, 1])) % WIDTH
        if flake[1] >= HEIGHT:
            flake[1] = 0
            flake[0] = random.randint(0, WIDTH - 1)

    angle += 0.065
    tick += 1
    root.after(65, render)


render()
root.mainloop()