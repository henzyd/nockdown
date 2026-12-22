#!/usr/bin/env python3
"""Aim calibration and solving for the reference-game research sessions.

Pure Python (no numpy/PIL); decodes images with ffmpeg/ffprobe.
All coordinates are FULL-RES screen pixels (2400x1080), even if a downscaled
image is passed in.

The in-match aim preview is a row of pure-green (0,255,0) dots spaced evenly
in time, so one held-aim screenshot gives the shot in "dot steps":
    x(i) = x0 + vx*i,   y(i) = y0 + vy*i + 0.5*g*i^2      (y grows downward)

Model fitted from calibration:  v = -k * drag   (pull back to shoot forward)
                                launch point = player base + (ox, oy)

Commands
  dots IMG            list green dot centroids
  arc IMG             fit one arc -> x0 y0 vx vy g
  figures IMG         list pure-black blobs (stick figures with platforms):
                      bbox, head (top of blob), base (bottom-centre of blob)
  fit CSV             fit model from calibration rows, writes aim_model.json
  solve --origin X Y --target X Y      MOVE point for a launch point/target
  auto IMG [--target X Y]              find player base + enemy head in a
                      full-res match screenshot and print the MOVE point

CSV columns (header required): image,down_x,down_y,move_x,move_y
  image = FULL-RES screenshot taken while holding the touch at (move_x, move_y)
"""
import argparse, csv, json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL = os.path.join(HERE, "aim_model.json")
DOWN = (800.0, 700.0)


# ---------- image helpers ----------

def load_rgb(path):
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    w, h = (int(v) for v in probe.split(",")[:2])
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    return w, h, raw


def blobs(w, h, mask):
    seen = bytearray(w * h)
    for start in range(w * h):
        if not mask[start] or seen[start]:
            continue
        stack = [start]; seen[start] = 1; pts = []
        while stack:
            p = stack.pop(); x = p % w; pts.append(p)
            for q in (p - 1, p + 1, p - w, p + w):
                if 0 <= q < w * h and mask[q] and not seen[q] and abs((q % w) - x) <= 1:
                    seen[q] = 1; stack.append(q)
        yield pts


def find_dots(path):
    w, h, d = load_rgb(path)
    s = 2400.0 / w
    mask = bytearray(w * h)
    for i in range(w * h):
        if (d[3 * i + 1] >= 235 and d[3 * i] <= 40 and d[3 * i + 2] <= 40) or (d[3 * i] >= 245 and d[3 * i + 1] >= 245 and d[3 * i + 2] >= 245):
            mask[i] = 1
    out = []
    for pts in blobs(w, h, mask):
        n = len(pts) * s * s
        xs = [p % w for p in pts]; ys = [p // w for p in pts]
        bw = max(xs) - min(xs) + 1; bh = max(ys) - min(ys) + 1
        if 20 <= n <= 2500 and 0.5 <= bw / bh <= 2.0:  # small round dots only
            out.append((sum(xs) / len(xs) * s, sum(ys) / len(ys) * s))
    return chain(sorted(p for p in out if p[1] > 150 and p[0] < 2200))


def chain(pts):
    # keep the longest run of evenly spaced dots (rejects stray white/green blobs)
    best = []
    for i in range(len(pts)):
        run = [pts[i]]
        for q in pts[i + 1:]:
            d = ((q[0] - run[-1][0]) ** 2 + (q[1] - run[-1][1]) ** 2) ** 0.5
            if 40 <= d <= 130:
                run.append(q)
        if len(run) > len(best):
            best = run
    if len(best) >= 5:
        gaps = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(best, best[1:])]
        med = sorted(gaps)[len(gaps) // 2]
        while len(gaps) > 3 and abs(gaps[0] - med) > 0.2 * med:
            best.pop(0); gaps.pop(0)
    return best if len(best) >= 4 else pts


def find_figures(path, min_px=1500):
    w, h, d = load_rgb(path)
    s = 2400.0 / w
    mask = bytearray(w * h)
    for y in range(int(120 / s), h):  # skip HUD strip
        b = y * w
        for x in range(w):
            i = 3 * (b + x)
            if d[i] <= 30 and d[i + 1] <= 30 and d[i + 2] <= 30:
                mask[b + x] = 1
    big, small = [], []
    for pts in blobs(w, h, mask):
        n = len(pts) * s * s
        if n >= min_px:
            big.append(pts)
        elif n >= 150:
            small.append(pts)
    # a head can split off at a thin neck: merge small blobs sitting just above a figure
    for pts in big:
        xs = [p % w for p in pts]; top = min(p // w for p in pts)
        x0, x1 = min(xs) - 30 / s, max(xs) + 30 / s
        for sp in small:
            sx = [p % w for p in sp]; sy = [p // w for p in sp]
            if x0 <= sum(sx) / len(sx) <= x1 and 0 <= top - max(sy) <= 40 / s:
                pts.extend(sp)
    figs = []
    for pts in big:
        xs = [p % w for p in pts]; ys = [p // w for p in pts]
        top, bot = min(ys), max(ys); band = 45 / s
        head = [(x, y) for x, y in zip(xs, ys) if y <= top + band]
        base = [x for x, y in zip(xs, ys) if y >= bot - 20 / s]
        figs.append({
            "bbox": [min(xs) * s, top * s, max(xs) * s, bot * s],
            "head": [sum(x for x, _ in head) / len(head) * s, sum(y for _, y in head) / len(head) * s],
            "base": [sum(base) / len(base) * s, bot * s],
            "px": int(len(pts) * s * s)})
    return sorted(figs, key=lambda f: f["bbox"][0])


def player_and_enemies(figs):
    # player: leftmost figure in the left 40% that sits below the HUD;
    # enemies: figures in the right 55% of the screen
    left = [f for f in figs if f["bbox"][2] < 960 and f["bbox"][3] - f["bbox"][1] > 60]
    right = [f for f in figs if f["bbox"][0] > 1080 and f["bbox"][3] - f["bbox"][1] > 60]
    player = max(left, key=lambda f: f["px"]) if left else None
    return player, right


# ---------- fitting ----------

def lin(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return slope, my - slope * mx


def solve_lin(A, b):
    n = len(b); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]; M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit_arc(dots):
    if len(dots) < 4:
        raise ValueError(f"need >=4 dots, got {len(dots)}")
    xs = [p[0] for p in dots]; ys = [p[1] for p in dots]
    gaps = sorted(b - a for a, b in zip(xs, xs[1:]) if b - a > 3)
    step = gaps[len(gaps) // 4] if gaps else 1.0
    idx = [round((x - xs[0]) / step) for x in xs]
    vx, x0 = lin(idx, xs)
    A = [[sum(i ** (a + b) for i in idx) for b in range(3)] for a in range(3)]
    c0, c1, c2 = solve_lin(A, [sum((i ** a) * y for i, y in zip(idx, ys)) for a in range(3)])
    resid = max(abs(c0 + c1 * i + c2 * i * i - y) for i, y in zip(idx, ys))
    return {"x0": x0, "y0": c0, "vx": vx, "vy": c1, "g": 2 * c2,
            "n": len(dots), "max_resid_px": resid}


def cmd_fit(csv_path, out):
    rows = []
    for r in csv.DictReader(open(csv_path)):
        try:
            arc = fit_arc(find_dots(r["image"]))
            player, _ = player_and_enemies(find_figures(r["image"]))
            if not player:  # aiming turns the platform orange: fall back to the fixed tutorial base
                player = {"base": [366.0, 908.0]}
        except Exception as e:
            print(f"skip {r['image']}: {e}"); continue
        dx = float(r["move_x"]) - float(r["down_x"]); dy = float(r["move_y"]) - float(r["down_y"])
        rows.append((dx, dy, arc, player["base"]))
        print(f"{os.path.basename(r['image'])}: drag=({dx:.0f},{dy:.0f}) v=({arc['vx']:.1f},{arc['vy']:.1f}) "
              f"g={arc['g']:.3f} dots={arc['n']} resid={arc['max_resid_px']:.1f}px base={player['base'][0]:.0f},{player['base'][1]:.0f}")
    if len(rows) < 4:
        sys.exit("need at least 4 usable rows")
    k = -sum(dx * a["vx"] + dy * a["vy"] for dx, dy, a, _ in rows) / sum(dx * dx + dy * dy for dx, dy, _, _ in rows)
    g = sum(a["g"] for _, _, a, _ in rows) / len(rows)
    # first visible dot = launch + c*v + 0.5*g*c^2 (c = unknown step offset)
    c, lx_rel = lin([a["vx"] for _, _, a, _ in rows], [a["x0"] - b[0] for _, _, a, b in rows])
    ly_rel = sum(a["y0"] - b[1] - c * a["vy"] - 0.5 * g * c * c for _, _, a, b in rows) / len(rows)
    errs = []
    for dx, dy, a, _ in rows:
        errs.append(math.hypot(a["vx"] + k * dx, a["vy"] + k * dy) / max(1e-6, math.hypot(a["vx"], a["vy"])))
    drags = [math.hypot(dx, dy) for dx, dy, _, _ in rows]
    model = {"k": k, "g": g, "launch_offset_from_player_base": [lx_rel, ly_rel], "dot_step_offset": c,
             "max_drag_calibrated": max(drags), "worst_rel_velocity_error": max(errs), "rows": len(rows)}
    json.dump(model, open(out, "w"), indent=2)
    print(json.dumps(model, indent=2))
    if max(errs) > 0.10:
        print("WARNING: v = -k*drag fits poorly (>10%). Likely a power cap: look at the rows above, "
              "find the drag length where speed stops growing, and keep shots below it.")


# ---------- solving ----------

def solve(origin, target, model, start=DOWN, max_drag=None, prefer="flat"):
    k, g = model["k"], model["g"]
    max_drag = max_drag or model.get("max_drag_calibrated", 600)
    X = target[0] - origin[0]; Y = target[1] - origin[1]
    sols = []
    for t10 in range(-300, 850, 2):
        th = math.radians(t10 / 10.0); c = math.cos(th)
        denom = Y + X * math.tan(th)
        if X <= 0 or denom <= 0:
            continue
        v = math.sqrt(g * X * X / (2 * c * c * denom)); drag = v / k
        if drag <= max_drag:
            sols.append((t10 / 10.0, drag))
    if not sols:
        return None
    ang, drag = min(sols) if prefer == "flat" else max(sols)
    th = math.radians(ang)
    return {"angle": ang, "drag": drag,
            "move": [start[0] - drag * math.cos(th), start[1] + drag * math.sin(th)]}


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("dots", "arc", "figures"):
        sp.add_parser(name).add_argument("img")
    p = sp.add_parser("fit"); p.add_argument("csv"); p.add_argument("--out", default=DEFAULT_MODEL)
    p = sp.add_parser("solve")
    p.add_argument("--origin", nargs=2, type=float, required=True)
    p.add_argument("--target", nargs=2, type=float, required=True)
    p = sp.add_parser("auto"); p.add_argument("img")
    p.add_argument("--target", nargs=2, type=float, help="override enemy head (full-res)")
    p.add_argument("--aim-dy", type=float, default=0, help="shift target down (+) / up (-)")
    for p in sp.choices.values():
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--max-drag", type=float, default=None)
        p.add_argument("--lob", action="store_true", help="prefer the high arc")
    a = ap.parse_args()

    if a.cmd == "dots":
        for x, y in find_dots(a.img): print(f"{x:.0f} {y:.0f}")
    elif a.cmd == "arc":
        print(json.dumps(fit_arc(find_dots(a.img)), indent=2))
    elif a.cmd == "figures":
        for f in find_figures(a.img):
            b = f["bbox"]
            print(f"bbox=({b[0]:.0f},{b[1]:.0f})-({b[2]:.0f},{b[3]:.0f}) head=({f['head'][0]:.0f},{f['head'][1]:.0f}) "
                  f"base=({f['base'][0]:.0f},{f['base'][1]:.0f}) px={f['px']}")
    elif a.cmd == "fit":
        cmd_fit(a.csv, a.out)
    else:
        model = json.load(open(a.model))
        if a.cmd == "solve":
            origin, target = a.origin, a.target
        else:
            player, enemies = player_and_enemies(find_figures(a.img))
            if not player:
                player = {"base": [360.0, 908.0]}  # fallback: player stands on a fixed platform
            off = model["launch_offset_from_player_base"]
            origin = [player["base"][0] + off[0], player["base"][1] + off[1]]
            if a.target:
                target = a.target
            elif enemies:
                e = min(enemies, key=lambda f: f["bbox"][0])  # nearest enemy
                target = list(e["head"])
                print(f"enemy bbox={[round(v) for v in e['bbox']]} head={[round(v) for v in target]}")
            else:
                sys.exit("no enemy found; pass --target X Y")
            target[1] += a.aim_dy
            print(f"player base={[round(v) for v in player['base']]} launch={[round(v) for v in origin]}")
        r = solve(origin, target, model, max_drag=a.max_drag, prefer="lob" if a.lob else "flat")
        if not r:
            print("no solution within max drag (out of range?)")
        else:
            print(f"angle={r['angle']:.1f}deg drag={r['drag']:.0f}px  "
                  f"DOWN {DOWN[0]:.0f} {DOWN[1]:.0f} -> MOVE {r['move'][0]:.0f} {r['move'][1]:.0f}")


if __name__ == "__main__":
    main()
