import math
import random
import tkinter as tk

# --- 설정 ---
WIDTH = 96       # 가로 문자 수
HEIGHT = 48      # 세로 문자 수
BG_COLOR = "#07141e"
CHARS = " .:-=+*#%@"

# 3D 포인트 저장: (x, y, z, color, kind)
points = []

# 1. 눈 쌓인 언덕 (hill)
for _ in range(900):
    r = math.sqrt(random.random()) * 5.3
    a = random.uniform(0, 2 * math.pi)
    x = r * math.cos(a)
    z = r * math.sin(a)
    y = -0.25 + 0.35 * math.exp(-(r ** 2) / 14.0)
    points.append((x, y, z, "#9ec5d6", "hill"))

# 2. 입체 전나무 (fir_tree) - 여러 층의 원뿔
layers = 7
tree_h = 8.4
for layer in range(layers):
    y_bot = layer * (tree_h / layers) * 0.85
    y_top = y_bot + 2.4
    r_bot = 3.4 * (1 - layer / (layers + 1.2))
    count = int(420 * (1 - layer / (layers + 2.5)))
    for _ in range(count):
        t = random.random() ** 0.75
        y = y_bot + t * (y_top - y_bot)
        r = r_bot * (1 - t) * random.uniform(0.72, 1.0)
        a = random.uniform(0, 2 * math.pi)
        # 가지가 아래로 처지고 울퉁불퉁하게 표현
        wave = 1 + 0.14 * math.sin(a * 6 + layer)
        x = r * wave * math.cos(a)
        z = r * wave * math.sin(a)
        points.append((x, y - 0.1 * wave * (1 - t), z, "#2d8a6e", "tree"))

# 3. 금색 나선 가랜드 (gold_garland)
for i in range(280):
    t = i / 280
    y = t * tree_h * 0.92 + 0.3
    r = (3.35 * (1 - t * 0.92)) + 0.08
    a = t * 11 * math.pi
    x = r * math.cos(a)
    z = r * math.sin(a)
    points.append((x, y, z, "#ffd166", "garland"))

# 4. 오너먼트 & 전구 (ornaments & tree_lights)
ornament_colors = ["#ff595e", "#ffca3a", "#56cfe1", "#ff924c", "#c77dff"]
for _ in range(55):
    t = random.uniform(0.08, 0.88)
    y = t * tree_h * 0.92
    r = 3.25 * (1 - t * 0.9)
    a = random.uniform(0, 2 * math.pi)
    cx, cy, cz = r * math.cos(a), y, r * math.sin(a)
    col = random.choice(ornament_colors)
    # 작은 구 형태로 점 몇 개 뭉치기
    for _ in range(8):
        points.append((
            cx + random.uniform(-0.18, 0.18),
            cy + random.uniform(-0.18, 0.18),
            cz + random.uniform(-0.18, 0.18),
            col,
            "ornament"
        ))

# 5. 꼭대기 별 (tree_star)
star_y = tree_h + 0.45
for i in range(5):
    ang = math.pi / 2 + i * 2 * math.pi / 5
    for step in range(10):
        dist = step * 0.09
        points.append((
            dist * math.cos(ang),
            star_y + dist * math.sin(ang),
            random.uniform(-0.08, 0.08),
            "#ffe066",
            "star"
        ))

# 6. 배경에 떨어지는 눈 (snowfall)
snowflakes = [
    [random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1), random.choice([".", "*", "·"])]
    for _ in range(90)
]

# --- GUI 창 생성 ---
root = tk.Tk()
root.title("3D ASCII Christmas Tree")
root.configure(bg=BG_COLOR)

text_widget = tk.Text(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG_COLOR,
    fg="#d8f3dc",
    font=("Consolas", 10, "bold"),
    bd=0,
    highlightthickness=0,
    padx=12,
    pady=12,
)
text_widget.pack()

# 색상 태그 미리 등록
for c in ["#9ec5d6", "#2d8a6e", "#52b788", "#1b4332", "#ffd166", "#ffe066", "#f8f9fa"] + ornament_colors:
    text_widget.tag_configure(c, foreground=c)

angle = 0.0

def render():
    global angle
    # 화면 버퍼와 깊이 버퍼(z-buffer)
    screen = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]
    colors = [[None for _ in range(WIDTH)] for _ in range(HEIGHT)]
    zbuf = [[-999.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # 배경 눈 먼저 찍기
    for sx, sy, ch in snowflakes:
        screen[sy][sx] = ch
        colors[sy][sx] = "#f8f9fa"

    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    tilt = 0.22  # 살짝 위에서 내려다보는 각도
    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)

    for px, py, pz, base_col, kind in points:
        # Y축 회전
        rx = px * cos_a - pz * sin_a
        rz = px * sin_a + pz * cos_a
        ry = py - 3.6  # 중심 높이 맞추기

        # X축 살짝 기울이기
        y_rot = ry * cos_t - rz * sin_t
        z_rot = ry * sin_t + rz * cos_t

        depth = z_rot + 14.0
        if depth <= 0.1:
            continue

        scale = 52.0 / depth
        sx = int(WIDTH / 2 + rx * scale * 1.9)
        sy = int(HEIGHT / 2 - y_rot * scale * 0.95)

        if 0 <= sx < WIDTH and 0 <= sy < HEIGHT and z_rot > zbuf[sy][sx]:
            zbuf[sy][sx] = z_rot
            # 앞쪽일수록 더 밝고 진한 아스키 문자 사용
            shade = max(0.0, min(1.0, (z_rot + 5.0) / 9.5))
            if kind == "star":
                ch = random.choice(["*", "@", "#"])
                col = "#ffe066"
            elif kind == "ornament":
                ch = "@" if shade > 0.5 else "o"
                col = base_col
            elif kind == "garland":
                ch = "*" if shade > 0.4 else "+"
                col = "#ffd166"
            elif kind == "hill":
                ch = CHARS[min(len(CHARS) - 1, int(shade * 5) + 1)]
                col = "#9ec5d6"
            else:
                ch = CHARS[min(len(CHARS) - 1, int(shade * (len(CHARS) - 2)) + 1)]
                col = "#52b788" if shade > 0.6 else ("#2d8a6e" if shade > 0.3 else "#1b4332")

            screen[sy][sx] = ch
            colors[sy][sx] = col

    # Text 위젯 갱신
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

    angle += 0.08
    root.after(70, render)

render()
root.mainloop()