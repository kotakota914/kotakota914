"""GitHub の「草」(活動を表すマス目)風に、文字を描いた SVG 画像を作るスクリプト。

使い方:
    python3 tools/make_name_grass.py "KOTARO NAGAI" assets/name-grass.svg

しくみ:
    1. 文字を 横5 × 縦7 のドット絵(下の FONT)に直す
    2. ドットの位置に、色の濃さをランダムに変えた四角を並べる
    3. 左から右へ、青(AI)から緑(人間力)に色を変える
    4. 塗ったマスは、ゆっくり明るさが変わる(動かない環境でも、そのまま見える)
"""
import random
import sys

# 1文字 = 横5マス × 縦7マス。"1" が色を塗るマス
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "N": ["10001", "11001", "10101", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
}

CELL = 14      # マスの一辺(px)
GAP = 4        # マスとマスのすき間(px)
PITCH = CELL + GAP
PAD_COLS = 2   # 文字の左右に空けるマスの数
MARGIN = 26    # 画像のふちの余白(px)

BLUE = (47, 107, 255)    # AI の路線の色
GREEN = (31, 157, 107)   # 人間力の路線の色
WHITE = (255, 255, 255)
EMPTY = "#e9edf3"        # 何もないマスの色


def mix(a, b, t):
    """色 a と色 b を t (0〜1) の割合で混ぜる"""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def to_hex(c):
    return "#%02x%02x%02x" % c


def text_to_columns(text):
    """文字列を、列ごとの「塗る行の一覧」に直す"""
    columns = [[] for _ in range(PAD_COLS)]
    for ch in text.upper():
        if ch == " ":
            columns += [[], [], []]          # 単語の間は3マス空ける
            continue
        glyph = FONT[ch]
        for x in range(5):
            columns.append([y for y in range(7) if glyph[y][x] == "1"])
        columns.append([])                    # 文字の間は1マス空ける
    columns += [[] for _ in range(PAD_COLS - 1)]
    return columns


def build_svg(text):
    random.seed(914)  # 乱数の種を固定して、毎回同じ絵になるようにする
    columns = text_to_columns(text)
    n = len(columns)
    width = MARGIN * 2 + n * PITCH - GAP
    grid_h = 7 * PITCH - GAP
    height = MARGIN * 2 + grid_h + 34

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{text}">',
        "<style>",
        "  .on { animation: twinkle 3.6s ease-in-out infinite; }",
        "  @keyframes twinkle { 0%, 100% { opacity: 1; } 50% { opacity: 0.55; } }",
        "  @media (prefers-reduced-motion: reduce) { .on { animation: none; } }",
        "</style>",
        f'<rect width="{width}" height="{height}" rx="22" fill="#fbfcfd"/>',
    ]
    for x, rows in enumerate(columns):
        base = mix(BLUE, GREEN, x / (n - 1))          # 左は青、右は緑
        px = MARGIN + x * PITCH
        for y in range(7):
            py = MARGIN + y * PITCH
            if y in rows:
                level = random.choice([0.45, 0.65, 0.85, 1.0])   # 濃さを4段階でばらつかせる
                color = to_hex(mix(WHITE, base, level))
                delay = round(random.uniform(0, 3.6), 2)          # マスごとにずらして、ゆっくり明滅させる
                out.append(f'<rect class="on" style="animation-delay:{delay}s" x="{px}" y="{py}" width="{CELL}" height="{CELL}" rx="3" fill="{color}"/>')
            else:
                out.append(f'<rect x="{px}" y="{py}" width="{CELL}" height="{CELL}" rx="3" fill="{EMPTY}"/>')

    # 右下の凡例(草の「Less … More」と同じ並び)
    ly = MARGIN + grid_h + 16
    lx = width - MARGIN - 5 * PITCH + GAP
    out.append(f'<text x="{lx - 10}" y="{ly + 11}" font-size="12" text-anchor="end" fill="#6b7280" font-family="-apple-system,\'Segoe UI\',Helvetica,Arial,sans-serif">AI</text>')
    for i, t in enumerate([None, 0.0, 0.33, 0.66, 1.0]):
        color = EMPTY if t is None else to_hex(mix(BLUE, GREEN, t))
        out.append(f'<rect x="{lx + i * PITCH}" y="{ly}" width="{CELL}" height="{CELL}" rx="3" fill="{color}"/>')
    out.append(f'<text x="{MARGIN}" y="{ly + 11}" font-size="12" fill="#6b7280" font-family="-apple-system,\'Segoe UI\',Helvetica,Arial,sans-serif">AI × 人間力</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "KOTARO NAGAI"
    dest = sys.argv[2] if len(sys.argv) > 2 else "assets/name-grass.svg"
    with open(dest, "w", encoding="utf-8") as f:
        f.write(build_svg(text))
    print(f"書き出しました: {dest}")
