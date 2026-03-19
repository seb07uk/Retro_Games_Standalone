"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     RACE PACK  —  Plugin v3.0                              ║
║             5 gier wyścigowych dla Retro Games Pack                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  v3.0: Grafika kinematograficzna — pseudo-3D, PBR shading, wet road,       ║
║        volumetryczny dym, chmury, iskry z fizyką, F1 HUD                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
PLUGIN_META = {
    "id":           "race_pack",
    "name":         "Race Pack",
    "version":      "3.0.0",
    "author":       "polsoft.ITS™",
    "description":  "5 gier wyścigowych — grafika kinematograficzna v3",
    "icon":         "🏎️",
    "color":        "#f97316",
    "hs_namespace": "race",
}

import math, random
from PyQt6.QtWidgets import QWidget, QSizePolicy
from PyQt6.QtCore    import Qt, QTimer, QRect, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui     import (
    QPainter, QColor, QFont, QPen, QBrush,
    QLinearGradient, QRadialGradient, QPainterPath, QPolygonF,
)

# ══════════════════════════════════════════════════════════════════════════════
#  GRAFIKA — BIBLIOTEKA WSPÓLNA
# ══════════════════════════════════════════════════════════════════════════════

def _clamp(v, lo, hi): return max(lo, min(hi, v))
def _lerp(a, b, t):    return a + (b - a) * t

def _col(hex_str, alpha=255):
    c = QColor(hex_str); c.setAlpha(alpha); return c

def _lerp_col(a: QColor, b: QColor, t: float) -> QColor:
    return QColor(int(_lerp(a.red(),b.red(),t)), int(_lerp(a.green(),b.green(),t)),
                  int(_lerp(a.blue(),b.blue(),t)), int(_lerp(a.alpha(),b.alpha(),t)))

# ─── Bloom glow ───────────────────────────────────────────────────────────────
def _bloom(p, cx, cy, r, col: QColor, layers=4, spread=1.7):
    for i in range(layers, 0, -1):
        t = i / layers
        gc = QColor(col); gc.setAlphaF(0.18 * t * t)
        ri = r * (1 + (layers - i + 1) * spread * 0.3)
        rg = QRadialGradient(cx, cy, ri)
        rg.setColorAt(0, gc); rg.setColorAt(1, QColor(0,0,0,0))
        p.setBrush(QBrush(rg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(cx-ri, cy-ri, ri*2, ri*2))

# ─── Neonowa linia z poświatą ─────────────────────────────────────────────────
def _neon_line(p, x1, y1, x2, y2, col, w=2, gw=10):
    gc = QColor(col); gc.setAlpha(35)
    p.setPen(QPen(gc, gw, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(int(x1),int(y1),int(x2),int(y2))
    p.setPen(QPen(QColor(col), w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(int(x1),int(y1),int(x2),int(y2))

# ─── Niebo dynamiczne ─────────────────────────────────────────────────────────
def _draw_sky(p, W, hy, phase=0.0):
    """
    Cykl dzień/zmrok/noc/świt sterowany przez phase 0..1.
    phase=0=świt, 0.25=dzień, 0.5=zmierzch, 0.75=noc
    """
    t = phase % 1.0
    # kolory zenitu i horyzontu dla 4 faz, interpolowane
    phases = [
        (QColor("#2a1a4a"), QColor("#ff8c42")),   # świt
        (QColor("#1060c8"), QColor("#60c0ff")),   # dzień
        (QColor("#0a0520"), QColor("#d05010")),   # zmierzch
        (QColor("#010108"), QColor("#04041a")),   # noc
    ]
    seg = int(t * 4) % 4; nxt = (seg + 1) % 4; frac = (t * 4) % 1.0
    top = _lerp_col(phases[seg][0], phases[nxt][0], frac)
    bot = _lerp_col(phases[seg][1], phases[nxt][1], frac)

    sg = QLinearGradient(0, 0, 0, hy)
    sg.setColorAt(0, top); sg.setColorAt(1, bot)
    p.fillRect(0, 0, W, int(hy), QBrush(sg))

    # Gwiazdy (noc/świt)
    night = math.sin(t * math.pi * 2 - math.pi/2) * 0.5 + 0.5  # 0=noc 1=dzień
    if night < 0.6:
        star_a = int(220 * (1 - night / 0.6))
        rng = random.Random(17)
        for _ in range(70):
            sx = rng.randint(0, W); sy = rng.randint(0, int(hy * 0.85))
            sz = rng.choice([1, 1, 1, 2])
            sc = QColor(220, 220, 240, star_a)
            p.fillRect(sx, sy, sz, sz, sc)

    # Księżyc
    if night < 0.4:
        ma = int(200 * (0.4 - night) / 0.4)
        mx, my = W * 0.78, hy * 0.22; mr = max(14, W//28)
        mg = QRadialGradient(mx, my, mr)
        mg.setColorAt(0,   QColor(245, 245, 210, ma))
        mg.setColorAt(0.6, QColor(220, 220, 180, ma))
        mg.setColorAt(1,   QColor(0,0,0,0))
        p.setBrush(QBrush(mg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(mx-mr, my-mr, mr*2, mr*2))

    # Słońce / blask horyzontu
    day_a = int(200 * max(0, min(1, (night - 0.3) / 0.4)))
    if day_a > 0:
        hg = QLinearGradient(0, hy*0.55, 0, hy)
        hg.setColorAt(0, QColor(255,200,80, 0))
        hg.setColorAt(1, QColor(255,160,40, day_a))
        p.fillRect(0, int(hy*0.55), W, int(hy*0.45), QBrush(hg))

    # Chmury (pasma)
    cloud_a = int(50 * max(0, night - 0.15))
    if cloud_a > 0:
        rng2 = random.Random(33)
        for _ in range(6):
            cx = rng2.randint(0, W); cy = rng2.randint(int(hy*0.1), int(hy*0.6))
            cw = rng2.randint(W//6, W//3); ch = rng2.randint(12, 30)
            cg = QRadialGradient(cx, cy, cw//2)
            cg.setColorAt(0,   QColor(230, 230, 250, cloud_a))
            cg.setColorAt(0.6, QColor(200, 205, 230, cloud_a//2))
            cg.setColorAt(1,   QColor(0,0,0,0))
            p.setBrush(QBrush(cg)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(cx-cw//2, cy-ch//2, cw, ch))

# ─── Sylwetki gór ─────────────────────────────────────────────────────────────
def _draw_mountains(p, W, hy, scroll=0.0):
    for layer in range(3):
        darkness = 0x08 + layer * 0x0a
        col = QColor(darkness, darkness, darkness + 0x18)
        col.setAlpha(180 + layer * 25)
        peak_scale = 1.0 - layer * 0.3
        scroll_frac = scroll * (0.02 + layer * 0.03)
        path = QPainterPath(); path.moveTo(0, hy)
        rng = random.Random(100 + layer * 13)
        x = -60.0 + (scroll_frac % 200)
        while x < W + 60:
            h = rng.randint(int(35*peak_scale), int(110*peak_scale))
            path.lineTo(x, hy - h)
            x += rng.randint(30, 90)
        path.lineTo(W + 60, hy); path.lineTo(0, hy); path.closeSubpath()
        p.fillPath(path, col)

# ─── Główny model samochodu ───────────────────────────────────────────────────
def _draw_car(p, cx, cy, w, h, body_col, angle_deg=0.0,
              is_player=False, speed_ratio=0.0, invincible_flash=False):
    """
    Fotorealistyczny (2D top-down) model samochodu:
    - PBR-style body gradient z metalicznym połyskiem
    - Szyby z odbiciem nieba
    - 4 opony z tarczami hamulcowymi
    - Reflektory z wiązką światła
    - Tylne światła (czerwone, intensywność = prędkość)
    - Animowany zderzak / splitter
    - Karoseria zależna od koloru gracza / przeciwnika
    """
    if invincible_flash: return   # miga podczas nietykalności

    p.save()
    p.translate(cx, cy)
    p.rotate(angle_deg)
    bw, bh = int(w), int(h)

    # ── Cień podkadłubowy ─────────────────────────────────────────
    sg = QRadialGradient(bw*0.05, bh*0.08, max(bw,bh)*0.75)
    sg.setColorAt(0, QColor(0,0,0,90)); sg.setColorAt(1, QColor(0,0,0,0))
    p.setBrush(QBrush(sg)); p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QRectF(-bw*0.65+3, -bh*0.38+5, bw*1.3, bh*0.76))

    # ── Opony (4 szt.) ────────────────────────────────────────────
    tw = max(5, bw//4); th = max(8, bh//4)
    tyre_offs = [(-bw//2 - tw + 3, -bh//3),
                 ( bw//2 - 3,       -bh//3),
                 (-bw//2 - tw + 3,   bh//3 - th),
                 ( bw//2 - 3,        bh//3 - th)]
    for tx, ty in tyre_offs:
        # guma
        p.setBrush(QBrush(QColor("#0e0e14"))); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(int(tx), int(ty), tw, th, 3, 3)
        # tarcza hamulcowa
        disc_g = QLinearGradient(tx, ty, tx+tw, ty+th)
        disc_g.setColorAt(0, QColor("#b8bfd0"))
        disc_g.setColorAt(0.45, QColor("#707890"))
        disc_g.setColorAt(1, QColor("#404460"))
        p.setBrush(QBrush(disc_g))
        p.drawRoundedRect(int(tx+1), int(ty+1), tw-2, th-2, 2, 2)
        # śrubki felgi
        p.setBrush(QBrush(QColor("#dde0f0"))); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(int(tx+tw//2-1), int(ty+th//2-1), 3, 3)
        # brzeg opony
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(0,0,0,100), 1))
        p.drawRoundedRect(int(tx), int(ty), tw, th, 3, 3)

    # ── Karoseria ─────────────────────────────────────────────────
    bc = QColor(body_col)
    # Główny gradient: światło z lewego-górnego rogu
    bg = QLinearGradient(-bw//2, -bh//2, bw*0.4, bh*0.4)
    bg.setColorAt(0.00, bc.lighter(200))
    bg.setColorAt(0.20, bc.lighter(140))
    bg.setColorAt(0.55, bc)
    bg.setColorAt(1.00, bc.darker(160))
    p.setBrush(QBrush(bg)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(-bw//2, -bh//2, bw, bh, 7, 7)

    # Metaliczny połysk (highlight lewy bok)
    sh_path = QPainterPath()
    sh_path.addRoundedRect(QRectF(-bw//2+3, -bh//2+3, bw//3, bh-6), 4, 4)
    sh_col = QColor(255, 255, 255, 55)
    p.fillPath(sh_path, sh_col)

    # Obwód karoserii
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(bc.darker(180), 1.5))
    p.drawRoundedRect(-bw//2, -bh//2, bw, bh, 7, 7)

    # ── Szyba przednia ─────────────────────────────────────────────
    ww = int(bw * 0.62); wh = int(bh * 0.22)
    ws_g = QLinearGradient(-ww//2, -bh//2+3, ww//2, -bh//2+3+wh)
    ws_g.setColorAt(0, QColor(160, 210, 255, 210))
    ws_g.setColorAt(0.5, QColor(120, 180, 240, 160))
    ws_g.setColorAt(1, QColor(80, 140, 200, 130))
    p.setBrush(QBrush(ws_g)); p.setPen(QPen(QColor(60,110,170,160), 1))
    p.drawRoundedRect(-ww//2, -bh//2+3, ww, wh, 4, 4)
    # Odbicie na szybie (biały pasek)
    p.setBrush(QBrush(QColor(255,255,255,65))); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(-ww//2+2, -bh//2+4, ww//3, wh-4, 2, 2)

    # ── Szyba tylna ─────────────────────────────────────────────────
    rwh = int(bh * 0.14)
    rw_g = QLinearGradient(0, bh//2-rwh-3, 0, bh//2-3)
    rw_g.setColorAt(0, QColor(50, 90, 150, 170))
    rw_g.setColorAt(1, QColor(90, 150, 220, 110))
    p.setBrush(QBrush(rw_g)); p.setPen(QPen(QColor(40,80,140,120), 1))
    p.drawRoundedRect(-ww//2, bh//2-rwh-3, ww, rwh, 3, 3)

    # ── Dach (ciemniejszy prostokąt pośrodku) ─────────────────────
    roof_w = int(bw * 0.55); roof_h = int(bh * 0.38)
    roof_g = QLinearGradient(-roof_w//2, -roof_h//2, roof_w//2, roof_h//2)
    roof_g.setColorAt(0, bc.darker(120))
    roof_g.setColorAt(1, bc.darker(200))
    p.setBrush(QBrush(roof_g)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(-roof_w//2, -roof_h//2, roof_w, roof_h, 4, 4)

    # ── Reflektory przednie ────────────────────────────────────────
    hl_w = max(6, bw//4); hl_h = max(3, bh//14)
    hl_y = -bh//2 + 2
    for hx in [-bw//2+2, bw//2-hl_w-2]:
        hg2 = QLinearGradient(hx, hl_y, hx+hl_w, hl_y+hl_h)
        hg2.setColorAt(0, QColor(255,255,220,255))
        hg2.setColorAt(0.5, QColor(255,245,160,230))
        hg2.setColorAt(1, QColor(200,180,80,180))
        p.setBrush(QBrush(hg2)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(int(hx), int(hl_y), hl_w, hl_h, 1, 1)
        # Wiązka światła reflektora
        beam_col = QColor(255,255,200,18)
        p.setBrush(QBrush(beam_col))
        p.drawRoundedRect(int(hx-1), int(hl_y-1), hl_w+2, hl_h+2, 2, 2)

    # ── Tylne światła ──────────────────────────────────────────────
    tl_y = bh//2 - hl_h - 2
    brake_r = int(100 + 140 * min(1.0, speed_ratio))
    for tx2 in [-bw//2+2, bw//2-hl_w-2]:
        tl_g = QLinearGradient(tx2, tl_y, tx2+hl_w, tl_y+hl_h)
        tl_g.setColorAt(0, QColor(brake_r, 0, 0, 240))
        tl_g.setColorAt(1, QColor(min(255,brake_r+40), 0, 0, 200))
        p.setBrush(QBrush(tl_g)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(int(tx2), int(tl_y), hl_w, hl_h, 1, 1)
        if speed_ratio > 0.3:
            p.fillRect(int(tx2-1), int(tl_y-1), hl_w+2, hl_h+2, QColor(brake_r,0,0,40))

    # ── Splitter / zderzak przedni ─────────────────────────────────
    sp_h = max(2, bh//20)
    sp_col = bc.darker(220)
    p.setBrush(QBrush(sp_col)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(-bw//2+2, -bh//2-sp_h+1, bw-4, sp_h, 2, 2)

    # ── Spoiler tylny (tylko gracz) ────────────────────────────────
    if is_player:
        sp2_w = int(bw * 0.85); sp2_h = max(2, bh//18)
        p.setBrush(QBrush(bc.darker(200)))
        p.drawRoundedRect(-sp2_w//2, bh//2-1, sp2_w, sp2_h, 1, 1)
        # Pasek akcentujący gracza
        acc = QColor(255, 255, 255, 80)
        p.setBrush(QBrush(acc))
        p.drawRoundedRect(-bw//2+4, -bh//2+wh+6, 3, bh-wh-rwh-14, 1, 1)

    p.restore()

# ─── Droga (top-down) ─────────────────────────────────────────────────────────
def _draw_road_td(p, W, H, rx, rw, scroll, lanes):
    """Top-down droga: asfalt + mokre odbicie + krawężniki + pasy."""
    rx2 = rx + rw
    cw  = max(9, rw // 16)

    # Asfalt — gradient boczny (jaśniejszy środek)
    ag = QLinearGradient(rx, 0, rx2, 0)
    ag.setColorAt(0.00, QColor("#181826"))
    ag.setColorAt(0.08, QColor("#20202e"))
    ag.setColorAt(0.50, QColor("#2a2a3e"))
    ag.setColorAt(0.92, QColor("#20202e"))
    ag.setColorAt(1.00, QColor("#181826"))
    p.fillRect(rx, 0, rw, H, QBrush(ag))

    # Mokry refleks (pionowy pasek w środku)
    mid = rx + rw // 2; ref_w = rw // 5
    rg = QLinearGradient(mid - ref_w, 0, mid + ref_w, 0)
    rg.setColorAt(0.0, QColor(0,0,0,0))
    rg.setColorAt(0.5, QColor(120, 140, 200, 30))
    rg.setColorAt(1.0, QColor(0,0,0,0))
    p.fillRect(mid - ref_w, 0, ref_w*2, H, QBrush(rg))

    # Krawężniki (animowane)
    sh = 34
    for ky in range(-sh*2, H + sh*2, sh*2):
        yo = int((ky + scroll * 1.2) % (sh*4)) - sh*2
        for sx, sw in [(rx, cw), (rx2-cw, cw)]:
            p.fillRect(sx, yo,    sw, sh, QColor("#c01818"))
            p.fillRect(sx, yo+sh, sw, sh, QColor("#eeeeee"))

    # Pasy (przerywane żółte)
    lw = rw // lanes
    dash_h, gap = 48, 38; total = dash_h + gap
    for li in range(1, lanes):
        lx = rx + li * lw
        for dy in range(-total, H + total, total):
            yo2 = int((dy - scroll) % total)
            dc = QColor("#d8ba30"); dc.setAlpha(190)
            p.fillRect(lx-2, dy+yo2, 4, dash_h, dc)
            gc2 = QColor("#ffdd50"); gc2.setAlpha(32)
            p.fillRect(lx-6, dy+yo2, 12, dash_h, gc2)

# ─── Pseudo-3D droga (perspective) ───────────────────────────────────────────
def _draw_road_3d(p, W, H, horizon_y, scroll, segments, seg_h, lanes=2, curvature=0.0):
    """
    Segment-based pseudo-3D road à la Out Run:
    - Każdy segment ma własne cx i szerokość (zwężenie ku horyzontowi)
    - Krawężniki zmieniające kolor co segment
    - Cienie drzew na poboczu
    """
    def road_at(y):
        total = scroll + y; idx = int(total / seg_h)
        t2 = (total % seg_h) / seg_h
        if not segments: return W/2, W*0.48
        s0 = segments[idx % len(segments)]
        s1 = segments[(idx+1) % len(segments)]
        cx2 = s0["cx"] + (s1["cx"] - s0["cx"]) * t2
        rw2 = s0["w"]  + (s1["w"]  - s0["w"])  * t2
        return cx2, rw2

    step = 3
    for sy in range(0, H, step):
        cx3, rw3 = road_at(sy)
        perspective = sy / max(1, H)   # 0 = horyzont, 1 = przód
        lx = int(cx3 - rw3/2); rx3 = int(cx3 + rw3/2)
        road_w = max(2, rx3 - lx)

        # Asfalt — ciemnieje przy horyzoncie (depth fog)
        base = int(20 + perspective * 22)
        shade = int(8 + perspective * 10)
        road_col = QColor(base, base, base + shade)
        p.fillRect(lx, sy, road_w, step+1, road_col)

        # Krawężniki
        seg_idx = int((scroll + sy) // 28) % 2
        kc = QColor("#b81818") if seg_idx==0 else QColor("#e8e8e8")
        kw = max(4, int(road_w * 0.055))
        p.fillRect(lx, sy, kw, step+1, kc)
        p.fillRect(rx3-kw, sy, kw, step+1, kc)

        # Linia środkowa
        if int((scroll+sy)//24) % 2 == 0:
            lc2 = QColor("#c8a020"); lc2.setAlpha(160 + int(perspective*60))
            p.fillRect(int(cx3)-2, sy, 4, step, lc2)

        # Drzewa na poboczu (pixel art, skalowane perspektywicznie)
        if road_w > 10 and perspective > 0.08:
            tree_seed = int((scroll+sy)//70)
            rng_t = random.Random(tree_seed * 37 + int(sy//70))
            ts = max(3, int(perspective * 20))  # rozmiar drzewa
            for side_x in [lx - ts - 6, rx3 + 6]:
                if rng_t.random() < 0.28:
                    tx3 = side_x + rng_t.randint(-8, 8)
                    # Pień
                    p.fillRect(tx3 + ts//3, sy - ts//2, max(2,ts//3), ts//2,
                                QColor(80, 50, 25))
                    # Korona
                    tc_col = QColor(rng_t.randint(15,50), rng_t.randint(80,150), rng_t.randint(15,50))
                    p.fillRect(tx3, sy - ts, ts, ts, tc_col)

        # Odbicie drogi (mokra nawierzchnia — jaśniejszy pasek przez środek)
        if perspective > 0.4:
            rw_ref = max(3, int(road_w * 0.1))
            rc = QColor(130, 150, 210, int(perspective * 18))
            p.fillRect(int(cx3)-rw_ref, sy, rw_ref*2, step, rc)

# ─── Cząsteczki dymu / iskier ─────────────────────────────────────────────────
def _tick_particles(particles, gravity=0.0, drag=0.92, fade=8):
    for pt in particles:
        pt["x"] += pt["vx"]; pt["y"] += pt["vy"]
        pt["vx"] *= drag;    pt["vy"] = pt["vy"] * drag + gravity
        pt["a"]  -= fade;    pt["r"]  = max(0.5, pt["r"] * 0.97)
    return [pt for pt in particles if pt["a"] > 0]

def _draw_particles(p, particles, max_a=255):
    p.setPen(Qt.PenStyle.NoPen)
    for pt in particles:
        c = QColor(pt["col"]); c.setAlpha(int(min(max_a, pt["a"])))
        p.setBrush(QBrush(c))
        r = pt["r"]
        p.drawEllipse(QRectF(pt["x"]-r, pt["y"]-r, r*2, r*2))

def _new_spark(x, y, cols=None, count=1):
    if cols is None: cols = ["#f97316","#fde047","#ffffff","#ef4444"]
    pts = []
    for _ in range(count):
        ang = random.uniform(0, math.pi*2); spd = random.uniform(2,8)
        pts.append({
            "x":x,"y":y,
            "vx":math.cos(ang)*spd,"vy":math.sin(ang)*spd,
            "a":random.randint(180,255),"r":random.uniform(2,6),
            "col":random.choice(cols),
        })
    return pts

def _new_smoke(x, y, col="#808090", count=1):
    pts = []
    for _ in range(count):
        pts.append({
            "x":x+random.uniform(-3,3),"y":y,
            "vx":random.uniform(-0.4,0.4),"vy":random.uniform(-0.2,1.2),
            "a":random.randint(80,130),"r":random.uniform(4,9),"col":col,
        })
    return pts

# ─── F1-style HUD bar ─────────────────────────────────────────────────────────
def _draw_hud(p, W, H, score, level, acc_col="#f97316",
              speed=0.0, max_spd=14.0,
              left_info="", right_info="", lap_info=""):

    BAR_H = 42

    # Gradient tło HUD
    hg = QLinearGradient(0, 0, 0, BAR_H)
    hg.setColorAt(0, QColor(0,0,0,220)); hg.setColorAt(1, QColor(0,0,0,140))
    p.fillRect(0, 0, W, BAR_H, QBrush(hg))

    # Kolorowy pasek na górze HUD
    _neon_line(p, 0, BAR_H-1, W, BAR_H-1, acc_col, w=2, gw=6)

    # Score (lewo)
    p.setFont(QFont("Courier New", 12, QFont.Weight.Bold))
    p.setPen(QColor(acc_col))
    p.drawText(12, 27, f"◈ {score:>8}")

    # Level badge (środek)
    lvc = QColor(acc_col); lvc.setAlpha(210)
    p.fillRect(W//2 - 30, 7, 60, 28, lvc)
    p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
    p.setPen(QColor("#000"))
    p.drawText(QRect(W//2-30, 7, 60, 28), Qt.AlignmentFlag.AlignCenter, f"LVL {level}")

    # Speed gauge (prawo)
    gx, gy, gw2, gh = W-145, 9, 90, 9
    p.fillRect(gx, gy, gw2, gh, QColor(20,20,40,200))
    ratio = min(1.0, speed / max(1, max_spd))
    gc3 = QColor(
        int(_lerp(0x22,0xff,ratio)),
        int(_lerp(0xd3,0x20,ratio)),
        int(_lerp(0xee,0x20,ratio)),
    )
    p.fillRect(gx, gy, int(gw2*ratio), gh, gc3)
    p.setPen(QPen(QColor(80,80,120,150),1)); p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRect(gx, gy, gw2, gh)
    p.setFont(QFont("Courier New", 7)); p.setPen(QColor("#707098"))
    p.drawText(gx, gy+gh+10, f"SPD {int(speed*10):>3} km/h")

    # Dodatkowe info
    if left_info:
        p.setFont(QFont("Courier New", 8)); p.setPen(QColor("#c0c0e0"))
        p.drawText(QRect(W//2+40, 4, 120, 34),
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, left_info)
    if right_info:
        p.setFont(QFont("Courier New", 7)); p.setPen(QColor("#585878"))
        p.drawText(QRect(W-150, 30, 140, 12), Qt.AlignmentFlag.AlignRight, right_info)
    if lap_info:
        p.setFont(QFont("Courier New", 8, QFont.Weight.Bold)); p.setPen(QColor(acc_col))
        p.drawText(QRect(0, 30, W//3, 12), Qt.AlignmentFlag.AlignLeft, f"  {lap_info}")

# ─── Overlay ekranu ───────────────────────────────────────────────────────────
def _draw_overlay(p, W, H, title, sub="", acc="#f97316"):
    # Radialny vignette
    vg = QRadialGradient(W/2, H/2, max(W,H)*0.68)
    vg.setColorAt(0,   QColor(0,0,0,150))
    vg.setColorAt(0.5, QColor(0,0,0,175))
    vg.setColorAt(1,   QColor(0,0,0,235))
    p.fillRect(0, 0, W, H, QBrush(vg))

    # Karta
    cw2 = min(600, W-40); ch2 = 144
    cx2 = (W-cw2)//2;     cy2 = (H-ch2)//2
    cg = QLinearGradient(cx2, cy2, cx2, cy2+ch2)
    cg.setColorAt(0, QColor(6,6,22,235)); cg.setColorAt(1, QColor(3,3,14,250))
    p.fillRect(cx2, cy2, cw2, ch2, QBrush(cg))

    # Ramka neonowa
    bc2 = QColor(acc); bc2.setAlpha(200)
    p.setPen(QPen(bc2, 2)); p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRoundedRect(cx2, cy2, cw2, ch2, 14, 14)

    # Narożniki L-kształtne
    cs = 18; p.setPen(QPen(QColor(acc), 3))
    for (ox, oy, dx, dy) in [(cx2,cy2,1,1),(cx2+cw2,cy2,-1,1),(cx2,cy2+ch2,1,-1),(cx2+cw2,cy2+ch2,-1,-1)]:
        p.drawLine(ox, oy+dy*cs, ox, oy); p.drawLine(ox, oy, ox+dx*cs, oy)

    # Tytuł z poświatą
    for ox2, oy2 in [(-1,0),(1,0),(0,-1),(0,1)]:
        gc2 = QColor(acc); gc2.setAlpha(70)
        p.setPen(gc2); p.setFont(QFont("Courier New", 26, QFont.Weight.Bold))
        p.drawText(QRect(cx2+ox2, cy2+oy2+14, cw2, 56), Qt.AlignmentFlag.AlignCenter, title)
    p.setPen(QColor(acc))
    p.drawText(QRect(cx2, cy2+14, cw2, 56), Qt.AlignmentFlag.AlignCenter, title)

    # Podtytuł
    if sub:
        p.setFont(QFont("Courier New", 9)); p.setPen(QColor("#8888aa"))
        p.drawText(QRect(cx2, cy2+76, cw2, 52), Qt.AlignmentFlag.AlignCenter, sub)

# ══════════════════════════════════════════════════════════════════════════════
#  BASE RACE GAME
# ══════════════════════════════════════════════════════════════════════════════
class BaseRaceGame(QWidget):
    score_changed = pyqtSignal(int)
    game_over_sig = pyqtSignal(int)
    GAME_ID   = "base_race"
    GAME_NAME = "Race"
    ACC_COL   = "#f97316"

    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self.theme = theme; self._score = 0
        self._running = False; self._game_over = False; self._tick_n = 0
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def start_game(self):
        self._score=0; self._game_over=False; self._running=True; self._tick_n=0
        self._init_game(); self._timer.start(self._tick_ms()); self.setFocus(); self.update()

    def pause_resume(self):
        if not self._game_over:
            self._running = not self._running
            if self._running: self._timer.start(self._tick_ms()); self.setFocus()
            else: self._timer.stop()
        self.update()

    def stop_game(self): self._timer.stop(); self._running=False
    def _set_score(self, s): self._score=s; self.score_changed.emit(s)
    def _end_game(self):
        self._running=False; self._game_over=True
        self._timer.stop(); self.game_over_sig.emit(self._score); self.update()

    def _tick_ms(self): return 16
    def _init_game(self): pass
    def _tick(self):      self._tick_n += 1

    def keyPressEvent(self, e):
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        else: self._key(e)
        e.accept()
    def _key(self, e): pass


# ══════════════════════════════════════════════════════════════════════════════
#  GRA 1 — TOP-DOWN RACER
#  Tor wyścigowy z trybunami, pseudo-3D krawężniki, dym z opon, efekty kolizji
# ══════════════════════════════════════════════════════════════════════════════
class TopDownRacerWidget(BaseRaceGame):
    GAME_ID    = "topdown_racer"
    GAME_NAME  = "TopDown Racer"
    ACC_COL    = "#f97316"
    ROAD_FRAC  = 0.58
    LANE_COUNT = 3

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent); self._keys: set = set()

    def _tick_ms(self): return 16

    def _init_game(self):
        W, H = self.width(), self.height()
        self._speed=4.0; self._dist=0; self._level=1; self._lives=3; self._inv=0
        self._px=W/2; self._py=H-H//5
        self._cw=max(26,W//20); self._ch=max(40,W//13)
        self._traffic=[]; self._sparks=[]; self._skids=[]; self._smoke=[]
        self._scroll=0.0; self._keys.clear(); self._set_score(0); self._spawn_traffic(6)

    def _road_bounds(self):
        W=self.width(); rw=int(W*self.ROAD_FRAC); rx=(W-rw)//2; return rx, rx+rw, rw

    def _lane_cx(self, lane):
        rx,rx2,rw=self._road_bounds(); step=rw//self.LANE_COUNT
        return rx+step*lane+step//2

    def _spawn_traffic(self, n=1):
        colors=["#ef4444","#3b82f6","#eab308","#22c55e","#a855f7",
                "#06b6d4","#ec4899","#f59e0b","#84cc16","#fb923c"]
        for _ in range(n):
            lane=random.randint(0,self.LANE_COUNT-1)
            self._traffic.append({
                "x":float(self._lane_cx(lane)), "y":float(-random.randint(80,500)),
                "spd":random.uniform(self._speed*0.18, self._speed*0.58),
                "col":random.choice(colors), "lane":lane, "smoke":[],
            })

    def _tick(self):
        super()._tick()
        if not self._running: return
        W, H = self.width(), self.height()
        rx, rx2, rw = self._road_bounds(); hw=self._cw//2; mv=6
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys:
            self._px=max(rx+hw, self._px-mv)
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys:
            self._px=min(rx2-hw, self._px+mv)
        self._scroll=(self._scroll+self._speed)%128
        # skidmark
        if self._tick_n%6==0 and (Qt.Key.Key_Left in self._keys or Qt.Key.Key_Right in self._keys):
            self._skids.append({"x":self._px,"y":self._py+self._ch//3,"a":110,"w":self._cw//3})
        for sk in self._skids: sk["a"]-=1.2; sk["y"]+=self._speed*0.28
        self._skids=[s for s in self._skids if s["a"]>0]
        # traffic movement + smoke
        for car in self._traffic:
            car["y"]+=self._speed-car["spd"]
            if self._tick_n%4==0:
                car["smoke"]+=_new_smoke(car["x"], car["y"]+self._ch//2+2, count=1)
            car["smoke"]=_tick_particles(car["smoke"], gravity=-0.05, drag=0.96, fade=7)
        self._traffic=[c for c in self._traffic if c["y"]<H+100]
        while len(self._traffic)<5: self._spawn_traffic()
        # player smoke
        if self._tick_n%5==0:
            self._smoke+=_new_smoke(self._px, self._py+self._ch//2+3, col="#9090b0", count=1)
        self._smoke=_tick_particles(self._smoke, gravity=-0.04, drag=0.95, fade=9)
        # collision
        if self._inv>0: self._inv-=1
        else:
            for car in self._traffic:
                if abs(car["x"]-self._px)<self._cw-3 and abs(car["y"]-self._py)<self._ch-5:
                    self._lives-=1; self._inv=90
                    self._sparks+=_new_spark(self._px,self._py,count=22)
                    if self._lives<=0: self._end_game(); return
                    break
        self._sparks=_tick_particles(self._sparks, gravity=0.25, drag=0.93, fade=6)
        self._dist+=1
        if self._dist%4==0: self._set_score(self._score+1)
        if self._dist%300==0:
            self._level+=1; self._speed=min(14.0,4.0+self._level*0.8)
        self.update()

    def keyPressEvent(self, e):
        self._keys.add(e.key())
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()
    def keyReleaseEvent(self,e): self._keys.discard(e.key()); e.accept()
    def _key(self,e): pass

    def paintEvent(self, ev):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W,H=self.width(),self.height()
        if W==0 or H==0: return
        rx,rx2,rw=self._road_bounds()

        # Trawa — gradient z paskami kosiarka
        gg=QLinearGradient(0,0,0,H)
        gg.setColorAt(0,QColor("#1e4a1e")); gg.setColorAt(0.5,QColor("#163416"))
        gg.setColorAt(1,QColor("#0c1c0c"))
        p.fillRect(0,0,W,H,QBrush(gg))
        strip=64
        for sy in range(0,H,strip*2):
            yo=int((sy-self._scroll*0.35)%(strip*2))
            lc=QColor(35,80,30,60)
            p.fillRect(0,sy+yo,rx,strip,lc); p.fillRect(rx2,sy+yo,W-rx2,strip,lc)

        # Trybuny / publiczność (bok)
        for side_x in [0, rx2]:
            side_w = rx if side_x==0 else W-rx2
            for row in range(4):
                ry=row*H//4
                row_col=QColor(20+row*8,20+row*8,35+row*10)
                p.fillRect(side_x, ry, side_w, H//4, row_col)
            # publiczność — losowe kolorowe prostokąty
            rng2=random.Random(side_x*7+91)
            for dot_y in range(5,H,11):
                offset_y=int((dot_y-self._scroll*0.12)%H)
                x2=side_x+rng2.randint(4,side_w-8) if side_w>12 else side_x+2
                dc=QColor(rng2.randint(80,230),rng2.randint(20,100),rng2.randint(20,100),170)
                p.fillRect(x2, offset_y, rng2.randint(5,10), 8, dc)

        # Droga
        _draw_road_td(p,W,H,rx,rw,self._scroll,self.LANE_COUNT)

        # Skidmarki
        for sk in self._skids:
            sc2=QColor("#0c0c18"); sc2.setAlpha(int(sk["a"]))
            p.fillRect(int(sk["x"]-sk["w"]//2),int(sk["y"]),sk["w"],5,sc2)

        # Dym z aut ruchu
        for car in self._traffic:
            _draw_particles(p, car["smoke"], max_a=110)

        # Dym gracza
        _draw_particles(p, self._smoke, max_a=120)

        # Auta ruchu
        for car in self._traffic:
            _draw_car(p,car["x"],car["y"],self._cw,self._ch,car["col"],
                      speed_ratio=min(1,car["spd"]/10))

        # Iskry
        _draw_particles(p, self._sparks)

        # Gracz
        inv_flash = (self._inv>0 and self._inv%8<4)
        if not inv_flash:
            _bloom(p,self._px,self._py,self._cw*0.85,QColor("#c084fc"),layers=3)
            _draw_car(p,self._px,self._py,self._cw,self._ch,"#c084fc",
                      is_player=True,speed_ratio=self._speed/14.0)

        # HUD
        hearts="❤"*self._lives+"♡"*(3-self._lives)
        _draw_hud(p,W,H,self._score,self._level,acc_col=self.ACC_COL,
                  speed=self._speed,max_spd=14.0,left_info=hearts,
                  right_info="P=pauza R=restart")

        if not self._running and not self._game_over:
            _draw_overlay(p,W,H,"TOP-DOWN RACER","A/D lub ← → = zmień pas  ·  omijaj auta!",self.ACC_COL)
        elif self._game_over:
            _draw_overlay(p,W,H,"ROZBITY!",f"Wynik: {self._score}    LVL: {self._level}    R = restart",self.ACC_COL)
        elif not self._running:
            _draw_overlay(p,W,H,"PAUZA","P = wznów",self.ACC_COL)


# ══════════════════════════════════════════════════════════════════════════════
#  GRA 2 — PIXEL RALLY
#  Segment pseudo-3D, dynamiczne niebo dzień/noc, drzewa, dym
# ══════════════════════════════════════════════════════════════════════════════
class PixelRallyWidget(BaseRaceGame):
    GAME_ID   = "pixel_rally"
    GAME_NAME = "Pixel Rally"
    ACC_COL   = "#22d3ee"

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent); self._keys: set = set()

    def _tick_ms(self): return 20

    def _init_game(self):
        W, H = self.width(), self.height()
        self._scroll=0.0; self._speed=3.5; self._level=1
        self._px=W/2; self._cw=max(22,W//22); self._ch=max(34,W//14)
        self._py=H-self._ch*2; self._lives=3; self._inv=0
        self._sparks=[]; self._smoke=[]; self._sky_phase=0.0
        self._keys.clear()
        seg_n=120; seg_h=36; self._seg_h=seg_h; cx=W/2; rw=W*0.52
        self._segments=[]
        for i in range(seg_n):
            drift=random.uniform(-18,18)*(1+i*0.01)
            cx=_clamp(cx+drift, rw/2+28, W-rw/2-28)
            self._segments.append({"cx":cx,"w":rw*random.uniform(0.86,1.14)})
        self._set_score(0)

    def _road_at_y(self,y):
        total=self._scroll+y; idx=int(total/self._seg_h)
        t=(total%self._seg_h)/self._seg_h
        if not self._segments: return self.width()/2, self.width()*0.5
        s0=self._segments[idx%len(self._segments)]
        s1=self._segments[(idx+1)%len(self._segments)]
        return s0["cx"]+(s1["cx"]-s0["cx"])*t, s0["w"]+(s1["w"]-s0["w"])*t

    def _tick(self):
        super()._tick()
        if not self._running: return
        W, H = self.width(), self.height()
        mx=5
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys: self._px-=mx
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys: self._px+=mx
        self._px=_clamp(self._px,0,W)
        self._scroll+=self._speed; self._sky_phase=(self._sky_phase+0.0004)%1.0
        cx2,rw2=self._road_at_y(self._py)
        if self._inv>0: self._inv-=1
        elif self._px-self._cw/2<cx2-rw2/2 or self._px+self._cw/2>cx2+rw2/2:
            self._lives-=1; self._inv=55
            self._sparks+=_new_spark(self._px,self._py,
                                     cols=["#ef4444","#f97316","#fde047"],count=16)
            if self._lives<=0: self._end_game(); return
        if self._tick_n%4==0:
            self._smoke+=_new_smoke(self._px,self._py+self._ch//2+2,col="#9090b0",count=1)
        self._smoke=_tick_particles(self._smoke,gravity=-0.05,drag=0.96,fade=9)
        self._sparks=_tick_particles(self._sparks,gravity=0.28,drag=0.93,fade=8)
        self._set_score(int(self._scroll//10))
        self._level=1+int(self._scroll//1000)
        self._speed=min(12.0,3.5+self._level*0.55)
        self.update()

    def keyPressEvent(self,e):
        self._keys.add(e.key())
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()
    def keyReleaseEvent(self,e): self._keys.discard(e.key()); e.accept()
    def _key(self,e): pass

    def paintEvent(self, ev):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W,H=self.width(),self.height()
        if W==0 or H==0: return
        hy=H*0.40
        _draw_sky(p,W,hy,phase=self._sky_phase)
        _draw_mountains(p,W,hy,scroll=self._scroll)
        # Trawa pod horyzontem
        fg=QLinearGradient(0,hy,0,H)
        fg.setColorAt(0,QColor("#1a3a14")); fg.setColorAt(1,QColor("#0b1508"))
        p.fillRect(0,int(hy),W,H,QBrush(fg))
        # Trawa po bokach (pokrycie dla drogi)
        _draw_road_3d(p,W,H,hy,self._scroll,self._segments,self._seg_h)
        # Mokry refleks środek drogi
        for sy in range(0,H,4):
            cx3,rw3=self._road_at_y(sy)
            ref_w3=max(3,int(rw3*0.09))
            rc3=QColor(130,150,210,int(14*(sy/H)))
            p.fillRect(int(cx3)-ref_w3,sy,ref_w3*2,4,rc3)
        _draw_particles(p,self._smoke,max_a=120)
        _draw_particles(p,self._sparks)
        inv_flash=(self._inv>0 and self._inv%8<4)
        if not inv_flash:
            _bloom(p,self._px,self._py,self._cw,QColor(self.ACC_COL),layers=3)
            _draw_car(p,self._px,self._py,self._cw,self._ch,"#5bbbd8",
                      is_player=True,speed_ratio=self._speed/12.0)
        hearts="❤"*self._lives+"♡"*(3-self._lives)
        _draw_hud(p,W,H,self._score,self._level,acc_col=self.ACC_COL,
                  speed=self._speed,max_spd=12.0,left_info=hearts)
        if not self._running and not self._game_over:
            _draw_overlay(p,W,H,"PIXEL RALLY","A/D lub ← → = kieruj  ·  nie wypadaj z trasy!",self.ACC_COL)
        elif self._game_over:
            _draw_overlay(p,W,H,"WYPADEK!",f"Dystans: {self._score}    LVL: {self._level}    R = restart",self.ACC_COL)
        elif not self._running:
            _draw_overlay(p,W,H,"PAUZA","P = wznów",self.ACC_COL)


# ══════════════════════════════════════════════════════════════════════════════
#  GRA 3 — NEON DRIFT
#  Heksagonalna arena, volumetryczny trail, bloom orbs, heat-meter
# ══════════════════════════════════════════════════════════════════════════════
class NeonDriftWidget(BaseRaceGame):
    GAME_ID   = "neon_drift"
    GAME_NAME = "Neon Drift"
    ACC_COL   = "#c084fc"

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent); self._keys: set = set()

    def _tick_ms(self): return 16

    def _init_game(self):
        W,H=self.width(),self.height()
        self._px=float(W/2); self._py=float(H/2)
        self._angle=0.0; self._vel=0.0; self._drift=0.0
        self._cw=max(22,W//24); self._ch=max(36,W//14)
        self._trail=[]; self._orbs=[]; self._obstacles=[]; self._sparks=[]
        self._combo=0; self._combo_t=0; self._heat=0.0
        self._keys.clear(); self._spawn_orbs(8); self._spawn_obstacles(4)
        self._set_score(0)

    def _spawn_orbs(self,n):
        W,H=self.width(),self.height()
        colors=["#f97316","#22d3ee","#4ade80","#fde047","#c084fc",
                "#f472b6","#38bdf8","#a3e635","#fb923c","#e879f9"]
        for _ in range(n):
            self._orbs.append({
                "x":random.uniform(55,W-55),"y":random.uniform(65,H-65),
                "r":random.randint(12,20),"col":random.choice(colors),
                "pulse":random.uniform(0,math.pi*2),"val":random.randint(5,30),"spin":0.0,
            })

    def _spawn_obstacles(self,n):
        W,H=self.width(),self.height()
        for _ in range(n):
            self._obstacles.append({
                "x":random.uniform(65,W-65),"y":random.uniform(85,H-85),
                "r":random.randint(15,25),"angle":random.uniform(0,360),
            })

    def _tick(self):
        super()._tick()
        if not self._running: return
        W,H=self.width(),self.height()
        turn=3.6; accel=0.36; fric=0.92; dfric=0.86
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys:
            self._angle-=turn*(1+abs(self._vel)*0.04)
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys:
            self._angle+=turn*(1+abs(self._vel)*0.04)
        if Qt.Key.Key_Up    in self._keys or Qt.Key.Key_W in self._keys:
            self._vel=min(self._vel+accel,9.8)
        if Qt.Key.Key_Down  in self._keys or Qt.Key.Key_S in self._keys:
            self._vel=max(self._vel-accel*1.7,-4.8)
        self._vel*=fric; self._drift*=dfric
        rad=math.radians(self._angle)
        vx=math.sin(rad)*self._vel+self._drift; vy=-math.cos(rad)*self._vel
        self._px=_clamp(self._px+vx,14,W-14); self._py=_clamp(self._py+vy,50,H-14)
        self._heat=_clamp(self._heat+abs(self._drift)*0.09-0.025,0,1)
        # trail
        if abs(self._vel)>1.0:
            self._trail.append({
                "x":self._px,"y":self._py,"life":60,"col":self.ACC_COL,
                "w":max(1,int(4+abs(self._drift)*2)),
            })
        if len(self._trail)>280: self._trail=self._trail[-280:]
        for t in self._trail: t["life"]-=1
        self._trail=[t for t in self._trail if t["life"]>0]
        for orb in self._orbs: orb["pulse"]+=0.065; orb["spin"]=(orb["spin"]+1.8)%360
        # collect orbs
        for orb in self._orbs[:]:
            if math.hypot(self._px-orb["x"],self._py-orb["y"])<orb["r"]+self._cw//2:
                self._combo+=1; self._combo_t=110
                self._set_score(self._score+orb["val"]*max(1,self._combo//2))
                self._sparks+=_new_spark(orb["x"],orb["y"],
                                         cols=[orb["col"],"#ffffff","#fde047"],count=10)
                self._orbs.remove(orb)
                if len(self._orbs)<5: self._spawn_orbs(3)
        if self._combo_t>0: self._combo_t-=1
        else: self._combo=0
        # obstacles
        for obs in self._obstacles:
            obs["angle"]=(obs["angle"]+0.9)%360
            dx=self._px-obs["x"]; dy=self._py-obs["y"]; dist=math.hypot(dx,dy)
            if dist<obs["r"]+self._cw//2 and dist>0:
                nx,ny=dx/dist,dy/dist
                self._drift+=nx*abs(self._vel)*1.5; self._vel*=-0.5; self._combo=0
                self._sparks+=_new_spark(self._px,self._py,
                                         cols=["#f59e0b","#ef4444","#fff"],count=8)
        self._sparks=_tick_particles(self._sparks,gravity=0.15,drag=0.94,fade=7)
        self.update()

    def keyPressEvent(self,e):
        self._keys.add(e.key())
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()
    def keyReleaseEvent(self,e): self._keys.discard(e.key()); e.accept()
    def _key(self,e): pass

    def paintEvent(self, ev):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W,H=self.width(),self.height()
        if W==0 or H==0: return

        # Tło — głęboka czerń
        p.fillRect(0,0,W,H,QColor("#030310"))

        # Heksagonalna siatka z poświatą heat
        hex_s=max(26,W//17)
        heat_col=QColor(int(_lerp(0x0e,0x30,self._heat)),
                        int(_lerp(0x0e,0x08,self._heat)),
                        int(_lerp(0x28,0x08,self._heat)))
        p.setPen(QPen(heat_col,1))
        for gx in range(-hex_s,W+hex_s,hex_s):
            for gy in range(-hex_s,H+hex_s,int(hex_s*0.866)):
                off=(hex_s//2) if ((gy//int(hex_s*0.866))%2) else 0
                hx2=gx+off; path=QPainterPath()
                for i in range(6):
                    ang2=math.radians(60*i-30); r5=hex_s*0.46
                    px4=hx2+r5*math.cos(ang2); py4=gy+r5*math.sin(ang2)
                    if i==0: path.moveTo(px4,py4)
                    else: path.lineTo(px4,py4)
                path.closeSubpath(); p.drawPath(path)

        # Mgławice w tle
        for nb_x,nb_y,nb_r,nb_col in [
            (W*0.18,H*0.28,W*0.28,"#1a0535"),
            (W*0.72,H*0.65,W*0.32,"#061635"),
            (W*0.50,H*0.82,W*0.22,"#2a0e18"),
        ]:
            ng=QRadialGradient(nb_x,nb_y,nb_r)
            ng.setColorAt(0,QColor(nb_col)); ng.setColorAt(1,QColor(0,0,0,0))
            p.setBrush(QBrush(ng)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(nb_x-nb_r,nb_y-nb_r,nb_r*2,nb_r*2))

        # Arena border — animowany dash
        ac=QColor(self.ACC_COL); ac.setAlpha(100)
        dp=QPen(ac,2.5,Qt.PenStyle.DashLine); dp.setDashOffset(self._tick_n*0.55)
        p.setPen(dp); p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(12,48,W-24,H-60,22,22)
        # Drugi, grubszy border
        ac2=QColor(self.ACC_COL); ac2.setAlpha(30)
        p.setPen(QPen(ac2,8)); p.drawRoundedRect(12,48,W-24,H-60,22,22)

        # Trail — linia łączona
        prev=None
        for t in self._trail:
            al=int(200*t["life"]/60); tc=QColor(t["col"]); tc.setAlpha(al)
            if prev is not None:
                p.setPen(QPen(tc,max(1,t["w"]),Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawLine(QPointF(prev["x"],prev["y"]),QPointF(t["x"],t["y"]))
            prev=t

        # Przeszkody — obracające się pierścienie ostrzegawcze
        for obs in self._obstacles:
            ox,oy,r4=obs["x"],obs["y"],obs["r"]
            p.save(); p.translate(ox,oy); p.rotate(obs["angle"])
            # Zewnętrzny pierścień
            warn_a=int(110+90*abs(math.sin(math.radians(self._tick_n*3))))
            rc5=QColor("#f59e0b"); rc5.setAlpha(warn_a)
            p.setPen(QPen(rc5,3,Qt.PenStyle.DashLine)); p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(-r4-5,-r4-5,(r4+5)*2,(r4+5)*2))
            # Rdzeń
            core_g=QRadialGradient(0,0,r4)
            core_g.setColorAt(0,QColor("#2a1a00")); core_g.setColorAt(1,QColor("#111111"))
            p.setBrush(QBrush(core_g)); p.setPen(QPen(QColor("#f59e0b"),2))
            p.drawEllipse(QRectF(-r4,-r4,r4*2,r4*2))
            p.setFont(QFont("Arial",max(9,r4-4))); p.setPen(QColor("#fbbf24"))
            p.drawText(QRectF(-r4,-r4,r4*2,r4*2),Qt.AlignmentFlag.AlignCenter,"⚠")
            p.restore()
            _bloom(p,ox,oy,r4+2,QColor("#f59e0b"),layers=2,spread=1.2)

        # Orby — wielowarstwowe bloom
        for orb in self._orbs:
            pulse=abs(math.sin(orb["pulse"]))*0.38+0.80; r6=orb["r"]*pulse
            oc=QColor(orb["col"])
            _bloom(p,orb["x"],orb["y"],r6*2.2,oc,layers=4,spread=1.6)
            # Obracający się pierścień
            p.save(); p.translate(orb["x"],orb["y"]); p.rotate(orb["spin"])
            rc2=QColor(oc); rc2.setAlpha(170)
            p.setPen(QPen(rc2,1.5,Qt.PenStyle.DashLine)); p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(-r6-4,-r6-4,(r6+4)*2,(r6+4)*2))
            p.restore()
            # Rdzeń radialne gradient
            rg2=QRadialGradient(orb["x"],orb["y"],r6)
            rg2.setColorAt(0,QColor("#ffffff")); rg2.setColorAt(0.3,oc.lighter(160))
            rg2.setColorAt(0.72,oc); rg2.setColorAt(1,oc.darker(190))
            p.setBrush(QBrush(rg2)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(orb["x"]-r6,orb["y"]-r6,r6*2,r6*2))
            p.setFont(QFont("Courier New",max(7,int(r6)-4),QFont.Weight.Bold))
            p.setPen(QColor("#000000"))
            p.drawText(QRectF(orb["x"]-r6+1,orb["y"]-r6+1,r6*2,r6*2),Qt.AlignmentFlag.AlignCenter,f"+{orb['val']}")
            p.setPen(QColor("#ffffff"))
            p.drawText(QRectF(orb["x"]-r6,orb["y"]-r6,r6*2,r6*2),Qt.AlignmentFlag.AlignCenter,f"+{orb['val']}")

        # Heat bar
        hm_x,hm_y,hm_w,hm_h=W-155,50,100,10
        p.fillRect(hm_x,hm_y,hm_w,hm_h,QColor(15,15,35,200))
        hc2=QColor(int(_lerp(0x22,0xff,self._heat)),int(_lerp(0xd3,0x15,self._heat)),int(_lerp(0xee,0x15,self._heat)))
        p.fillRect(hm_x,hm_y,int(hm_w*self._heat),hm_h,hc2)
        p.setPen(QPen(QColor(80,80,130,150),1)); p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(hm_x,hm_y,hm_w,hm_h)
        p.setFont(QFont("Courier New",7)); p.setPen(QColor("#707098"))
        p.drawText(hm_x,hm_y+hm_h+11,"DRIFT HEAT")

        # Iskry
        _draw_particles(p,self._sparks)

        # Gracz
        _bloom(p,self._px,self._py,self._cw,QColor(self.ACC_COL),layers=4,spread=1.8)
        _draw_car(p,self._px,self._py,self._cw,self._ch,"#b070f0",
                  angle_deg=self._angle,is_player=True,speed_ratio=abs(self._vel)/9.8)

        # Combo
        if self._combo>=2 and self._combo_t>0:
            cf=self._combo_t/110.0; cc=QColor("#fde047"); cc.setAlpha(int(255*cf))
            fs=int(18+self._combo*2)
            p.setFont(QFont("Courier New",fs,QFont.Weight.Bold))
            p.setPen(QColor(0,0,0,90))
            p.drawText(QRect(2,H//2-48,W,48),Qt.AlignmentFlag.AlignCenter,f"x{self._combo} COMBO!")
            p.setPen(cc)
            p.drawText(QRect(0,H//2-50,W,48),Qt.AlignmentFlag.AlignCenter,f"x{self._combo} COMBO!")

        _draw_hud(p,W,H,self._score,1,acc_col=self.ACC_COL,
                  speed=abs(self._vel),max_spd=9.8,
                  left_info=f"COMBO x{max(1,self._combo)}",right_info="WASD = drive")
        if not self._running and not self._game_over:
            _draw_overlay(p,W,H,"NEON DRIFT","WASD = gaz/skręt  ·  zbieraj kule  ·  unikaj blokad!",self.ACC_COL)
        elif not self._running:
            _draw_overlay(p,W,H,"PAUZA","P = wznów",self.ACC_COL)


# ══════════════════════════════════════════════════════════════════════════════
#  GRA 4 — OBSTACLE RUSH
#  Nocna ulica, bogatsze przeszkody z cieniami, trzy typy monet z bloomem
# ══════════════════════════════════════════════════════════════════════════════
class ObstacleRushWidget(BaseRaceGame):
    GAME_ID   = "obstacle_rush"
    GAME_NAME = "Obstacle Rush"
    ACC_COL   = "#4ade80"
    LANES     = 5

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent); self._keys: set = set(); self._tgt=2

    def _tick_ms(self): return 20

    def _init_game(self):
        W,H=self.width(),self.height()
        self._tgt=2; self._lane_x=float(self._lx(2))
        self._py=H-H//6; self._cw=max(24,W//18); self._ch=max(36,W//12)
        self._speed=5.0; self._level=1; self._lives=5; self._inv=0; self._dist=0
        self._obs=[]; self._coins=[]; self._sparks=[]; self._smoke=[]
        self._scroll=0.0; self._move_cd=0
        self._bldgs=self._gen_buildings(W,H)
        self._keys.clear(); self._spawn_obs(4); self._spawn_coins(7); self._set_score(0)

    def _gen_buildings(self,W,H):
        rng=random.Random(42); bldgs=[]
        for bx in range(0,W+40,38):
            bh2=rng.randint(50,180)
            bldgs.append({"x":bx,"h":bh2,
                           "col":QColor(rng.randint(10,22),rng.randint(10,22),rng.randint(18,32))})
        return bldgs

    def _lx(self,lane):
        W=self.width(); step=W/(self.LANES+1); return step*(lane+1)

    def _spawn_obs(self,n=1):
        shapes=["barrel","cone","truck","barrier","oil"]
        colors={"barrel":"#ef4444","cone":"#f97316","truck":"#6b7280","barrier":"#94a3b8","oil":"#1e293b"}
        for _ in range(n):
            lane=random.randint(0,self.LANES-1); shape=random.choice(shapes)
            self._obs.append({
                "lane":lane,"x":float(self._lx(lane)),"y":float(-random.randint(60,380)),
                "shape":shape,"col":colors[shape],"w":self._cw,"h":self._ch,
                "spin":random.uniform(0,360),
            })

    def _spawn_coins(self,n=1):
        types=[("gold","#fde047","#f59e0b",5),
               ("silver","#e2e8f0","#94a3b8",3),
               ("diamond","#67e8f9","#0891b2",15),
               ("ruby","#fca5a5","#dc2626",8)]
        for _ in range(n):
            lane=random.randint(0,self.LANES-1)
            t=random.choice(types)
            self._coins.append({
                "lane":lane,"x":float(self._lx(lane)),"y":float(-random.randint(80,650)),
                "pulse":random.uniform(0,math.pi*2),"type":t[0],
                "col":t[1],"rim":t[2],"val":t[3],
            })

    def _tick(self):
        super()._tick()
        if not self._running: return
        W,H=self.width(),self.height()
        if self._move_cd>0: self._move_cd-=1
        self._lane_x+=(self._lx(self._tgt)-self._lane_x)*0.24
        self._scroll=(self._scroll+self._speed)%80
        for obj in self._obs+self._coins:
            obj["y"]+=self._speed; obj["x"]=self._lx(obj["lane"])
        for ob in self._obs: ob["spin"]=(ob["spin"]+2.5)%360
        self._obs=[o for o in self._obs if o["y"]<H+90]
        self._coins=[c for c in self._coins if c["y"]<H+70]
        while len(self._obs)<4: self._spawn_obs()
        while len(self._coins)<6: self._spawn_coins()
        for c in self._coins: c["pulse"]+=0.1
        px,py=self._lane_x,self._py
        if self._inv>0: self._inv-=1
        else:
            for ob in self._obs:
                if abs(ob["x"]-px)<(self._cw+ob["w"])//2-4 and abs(ob["y"]-py)<(self._ch+ob["h"])//2-4:
                    self._lives-=1; self._inv=45
                    self._sparks+=_new_spark(px,py,cols=[ob["col"],"#fff","#fde047"],count=16)
                    if self._lives<=0: self._end_game(); return
                    break
        for coin in self._coins[:]:
            if abs(coin["x"]-px)<self._cw and abs(coin["y"]-py)<self._ch:
                self._set_score(self._score+coin["val"]*self._level)
                self._sparks+=_new_spark(coin["x"],coin["y"],
                                         cols=[coin["col"],"#ffffff"],count=6)
                self._coins.remove(coin)
        if self._tick_n%5==0:
            self._smoke+=_new_smoke(px,py+self._ch//2+2,col="#9090b0",count=1)
        self._smoke=_tick_particles(self._smoke,gravity=-0.04,drag=0.95,fade=9)
        self._sparks=_tick_particles(self._sparks,gravity=0.22,drag=0.93,fade=7)
        self._dist+=1
        if self._dist%3==0: self._set_score(self._score+1)
        if self._dist%200==0: self._level+=1; self._speed=min(15.0,5.0+self._level*0.7)
        self.update()

    def _key(self,e):
        if self._move_cd>0: return
        if e.key() in (Qt.Key.Key_Left,Qt.Key.Key_A):
            self._tgt=max(0,self._tgt-1); self._move_cd=8
        elif e.key() in (Qt.Key.Key_Right,Qt.Key.Key_D):
            self._tgt=min(self.LANES-1,self._tgt+1); self._move_cd=8

    def keyPressEvent(self,e):
        self._keys.add(e.key())
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        else: self._key(e)
        e.accept()
    def keyReleaseEvent(self,e): self._keys.discard(e.key()); e.accept()

    def paintEvent(self, ev):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W,H=self.width(),self.height()
        if W==0 or H==0: return

        # Nocne miasto
        bg=QLinearGradient(0,0,0,H)
        bg.setColorAt(0,QColor("#060610")); bg.setColorAt(1,QColor("#0e0e22"))
        p.fillRect(0,0,W,H,QBrush(bg))
        # Budynki z oknami
        H_ground=int(H*0.92)
        for bd in self._bldgs:
            p.fillRect(bd["x"],H_ground-bd["h"],38,bd["h"],bd["col"])
            rng3=random.Random(bd["x"]*3+bd["h"])
            for wy in range(H_ground-bd["h"]+4, H_ground-4, 11):
                for wxr in range(bd["x"]+3, bd["x"]+36, 9):
                    if rng3.random()<0.55:
                        wc=QColor(rng3.randint(180,240),rng3.randint(160,220),rng3.randint(60,130),180)
                        p.fillRect(wxr,wy,6,7,wc)

        _draw_road_td(p,W,H,0,W,self._scroll,self.LANES)

        # Mokry refleks miejski (odblask neonów)
        ref2=QLinearGradient(0,H*0.55,0,H)
        ref2.setColorAt(0,QColor(40,50,100,0)); ref2.setColorAt(1,QColor(50,70,150,35))
        p.fillRect(0,int(H*0.55),W,H,QBrush(ref2))

        # Monety
        for coin in self._coins:
            pulse2=abs(math.sin(coin["pulse"]))*0.32+0.80; r7=int(12*pulse2)
            _bloom(p,coin["x"],coin["y"],r7*1.8,QColor(coin["col"]),layers=3,spread=1.4)
            cg3=QRadialGradient(coin["x"]-r7*0.28,coin["y"]-r7*0.28,r7*1.4)
            cg3.setColorAt(0,QColor("#ffffff"))
            cg3.setColorAt(0.4,QColor(coin["col"]))
            cg3.setColorAt(1,QColor(coin["rim"]))
            p.setBrush(QBrush(cg3)); p.setPen(QPen(QColor(coin["rim"]).darker(130),1.2))
            p.drawEllipse(QRectF(coin["x"]-r7,coin["y"]-r7,r7*2,r7*2))
            label={"gold":"$","silver":"S","diamond":"◆","ruby":"♦"}.get(coin["type"],"★")
            p.setFont(QFont("Courier New",max(6,r7-4),QFont.Weight.Bold))
            p.setPen(QColor("#000")); p.drawText(QRectF(coin["x"]-r7+1,coin["y"]-r7+1,r7*2,r7*2),Qt.AlignmentFlag.AlignCenter,label)
            p.setPen(QColor("#fff")); p.drawText(QRectF(coin["x"]-r7,coin["y"]-r7,r7*2,r7*2),Qt.AlignmentFlag.AlignCenter,label)

        # Przeszkody
        for ob in self._obs:
            ox,oy=int(ob["x"]),int(ob["y"]); ow,oh=ob["w"],ob["h"]; s4=ob["shape"]
            p.save(); p.translate(ox,oy)
            if s4=="barrel":
                p.rotate(ob["spin"]*0.35)
                rg4=QRadialGradient(-ow*0.18,-oh*0.18,ow*0.82)
                rg4.setColorAt(0,QColor(ob["col"]).lighter(190))
                rg4.setColorAt(0.5,QColor(ob["col"]))
                rg4.setColorAt(1,QColor(ob["col"]).darker(160))
                p.setBrush(QBrush(rg4)); p.setPen(QPen(QColor(ob["col"]).darker(190),1.5))
                p.drawEllipse(QRectF(-ow//2,-oh//2,ow,oh))
                p.setPen(QPen(QColor("#111"),2.5))
                for sy3 in [-oh//4,0,oh//4]: p.drawLine(-ow//2+3,sy3,ow//2-3,sy3)
                p.setFont(QFont("Arial",max(9,ow//5))); p.setPen(QColor("#fff"))
                p.drawText(QRectF(-ow//2,-oh//2,ow,oh),Qt.AlignmentFlag.AlignCenter,"☢")
            elif s4=="cone":
                path3=QPainterPath()
                path3.moveTo(0,-oh//2); path3.lineTo(-ow//2,oh//2); path3.lineTo(ow//2,oh//2); path3.closeSubpath()
                cg4=QLinearGradient(-ow//2,-oh//2,ow//2,oh//2)
                cg4.setColorAt(0,QColor(ob["col"]).lighter(160)); cg4.setColorAt(0.5,QColor(ob["col"])); cg4.setColorAt(1,QColor(ob["col"]).darker(140))
                p.fillPath(path3,QBrush(cg4))
                for si in range(1,3):
                    fy2=-oh//2+si*oh//3; fw2=int(ow*(0.3+si*0.22))
                    sc9=QColor("#ffffff"); sc9.setAlpha(110); p.fillRect(-fw2//2,fy2,fw2,max(3,oh//8),sc9)
                p.setBrush(QBrush(QColor(255,255,255,70))); p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QRectF(-5,-oh//2,10,7))
            elif s4=="truck":
                p.restore(); _draw_car(p,ox,oy,int(ow*1.4),int(oh*1.6),ob["col"],speed_ratio=0.25); p.save(); p.translate(ox,oy)
            elif s4=="barrier":
                bg4=QLinearGradient(-ow,-oh//3,ow,oh//3)
                bg4.setColorAt(0,QColor("#94a3b8")); bg4.setColorAt(0.5,QColor("#64748b")); bg4.setColorAt(1,QColor("#475569"))
                p.setBrush(QBrush(bg4)); p.setPen(QPen(QColor("#334155"),2))
                p.drawRoundedRect(-ow,-oh//3,ow*2,oh//2,6,6)
                # hazard stripes
                stripe_pw=ow//4
                for si2 in range(0,ow*2,stripe_pw*2):
                    sc10=QColor("#fbbf24"); sc10.setAlpha(160)
                    p.fillRect(-ow+si2,-oh//3+3,stripe_pw,oh//2-6,sc10)
                p.setFont(QFont("Courier New",max(7,oh//8),QFont.Weight.Bold)); p.setPen(QColor("#fff"))
                p.drawText(QRectF(-ow,-oh//3,ow*2,oh//2),Qt.AlignmentFlag.AlignCenter,"STOP")
            elif s4=="oil":
                og2=QRadialGradient(0,0,ow//2)
                og2.setColorAt(0,QColor("#1e293b")); og2.setColorAt(0.6,QColor("#0a0f18")); og2.setColorAt(1,QColor(0,0,0,0))
                p.setBrush(QBrush(og2)); p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QRectF(-ow//2,-oh//4,ow,oh//2))
                for ii2 in range(8):
                    hc3=QColor(); hc3.setHsvF(ii2/8.0,0.75,0.85); hc3.setAlpha(32)
                    p.setBrush(QBrush(hc3))
                    p.drawEllipse(QRectF(-ow//2+ii2*ow//9,-oh//8,ow//9,oh//4))
            p.restore()
            _bloom(p,ox,oy,ow//2,QColor(ob["col"]),layers=1,spread=0.8)

        _draw_particles(p,self._smoke,max_a=110)
        _draw_particles(p,self._sparks)

        inv_flash=(self._inv>0 and self._inv%8<4)
        if not inv_flash:
            _bloom(p,self._lane_x,self._py,self._cw,QColor(self.ACC_COL),layers=3)
            _draw_car(p,self._lane_x,self._py,self._cw,self._ch,"#4ade80",
                      is_player=True,speed_ratio=self._speed/15.0)

        hearts3="❤"*self._lives+"♡"*(5-self._lives)
        _draw_hud(p,W,H,self._score,self._level,acc_col=self.ACC_COL,
                  speed=self._speed,max_spd=15.0,left_info=hearts3)
        if not self._running and not self._game_over:
            _draw_overlay(p,W,H,"OBSTACLE RUSH","← →/A/D = pas  ·  zbieraj monety  ·  unikaj przeszkód!",self.ACC_COL)
        elif self._game_over:
            _draw_overlay(p,W,H,"CRASH!",f"Wynik: {self._score}    R = restart",self.ACC_COL)
        elif not self._running:
            _draw_overlay(p,W,H,"PAUZA","P = wznów",self.ACC_COL)


# ══════════════════════════════════════════════════════════════════════════════
#  GRA 5 — HIGHWAY STAR
#  Pseudo-3D highway, cykl dzień/noc, deszcz, turbo ogień, wyprzedzanie
# ══════════════════════════════════════════════════════════════════════════════
class HighwayStarWidget(BaseRaceGame):
    GAME_ID   = "highway_star"
    GAME_NAME = "Highway Star"
    ACC_COL   = "#fde047"
    LANES     = 4

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent); self._keys: set = set()

    def _tick_ms(self): return 16

    def _init_game(self):
        W,H=self.width(),self.height()
        self._scroll=0.0; self._player_lane=1; self._lane_x=float(self._lx(1))
        self._py=H-H//5; self._cw=max(26,W//19); self._ch=max(40,W//12)
        self._speed=5.0; self._boost=0; self._level=1
        self._traffic=[]; self._sparks=[]; self._flame=[]; self._inv=0
        self._overtakes=0; self._move_cd=0; self._sky_phase=0.62
        self._rain=[(random.uniform(0,W), random.uniform(0,H),
                     random.uniform(10,22), random.uniform(0.6,1.8))
                    for _ in range(100)]
        self._smoke=[]; self._seg_h=36
        seg_n=80; rw0=W*1.0; cx0=W/2
        self._segments=[]
        for i in range(seg_n):
            self._segments.append({"cx":cx0,"w":rw0})  # prosta autostrada
        self._keys.clear(); self._spawn_traffic(8); self._set_score(0)

    def _lx(self,lane):
        W=self.width(); step=W/(self.LANES+1); return step*(lane+1)

    def _spawn_traffic(self,n=1):
        colors=["#ef4444","#3b82f6","#eab308","#22c55e","#a855f7",
                "#06b6d4","#f472b6","#14b8a6","#f59e0b","#6366f1","#84cc16"]
        for _ in range(n):
            lane=random.randint(0,self.LANES-1)
            self._traffic.append({
                "lane":lane,"x":float(self._lx(lane)),
                "y":float(-random.randint(80,700)),
                "spd":random.uniform(1.5,max(2,self._speed*0.52)),
                "col":random.choice(colors),"passed":False,"smoke":[],
            })

    def _tick(self):
        super()._tick()
        if not self._running: return
        W,H=self.width(),self.height()
        act=self._speed*(1.8 if self._boost>0 else 1.0)
        if self._boost>0: self._boost-=1
        if self._move_cd>0: self._move_cd-=1
        self._lane_x+=(self._lx(self._player_lane)-self._lane_x)*0.20
        self._scroll=(self._scroll+act)%80
        self._sky_phase=(self._sky_phase+0.00018)%1.0
        # turbo ogień
        if self._boost>0:
            for _ in range(5):
                self._flame.append({
                    "x":self._lane_x+random.uniform(-self._cw*0.35,self._cw*0.35),
                    "y":self._py+self._ch//2+2,
                    "vx":random.uniform(-2,2),"vy":random.uniform(3,7),
                    "life":random.randint(7,20),"a":240,
                    "col":random.choice(["#ff5500","#ffaa00","#ff2200","#ffee00","#ffffff"]),
                    "r":random.uniform(5,14),
                })
        for fl in self._flame:
            fl["x"]+=fl["vx"]; fl["y"]+=fl["vy"]; fl["r"]*=0.91; fl["a"]-=14; fl["life"]-=1
        self._flame=[f for f in self._flame if f["life"]>0 and f["a"]>0]
        # deszcz
        sf=act/5.0
        for drop in self._rain: drop[1]=(drop[1]+drop[3]*sf*6)%H
        # traffic
        for car in self._traffic:
            car["y"]+=act-car["spd"]; car["x"]=self._lx(car["lane"])
            if not car["passed"] and car["y"]>self._py+self._ch:
                if car["lane"]==self._player_lane:
                    car["passed"]=True; self._overtakes+=1
                    self._set_score(self._score+18*self._level)
                    self._sparks+=_new_spark(car["x"],car["y"],
                                             cols=["#22d3ee","#ffffff","#fde047"],count=10)
            if self._tick_n%5==0:
                car["smoke"]+=_new_smoke(car["x"],car["y"]+self._ch//2+2,count=1)
            car["smoke"]=_tick_particles(car["smoke"],gravity=-0.04,drag=0.96,fade=7)
        self._traffic=[c for c in self._traffic if c["y"]<H+130]
        while len(self._traffic)<8: self._spawn_traffic()
        # player smoke
        if self._tick_n%4==0:
            self._smoke+=_new_smoke(self._lane_x,self._py+self._ch//2+2,col="#9090b0",count=1)
        self._smoke=_tick_particles(self._smoke,gravity=-0.04,drag=0.95,fade=9)
        # collision
        if self._inv>0: self._inv-=1
        else:
            for car in self._traffic:
                if abs(car["x"]-self._lane_x)<self._cw-3 and abs(car["y"]-self._py)<self._ch-4:
                    self._sparks+=_new_spark(self._lane_x,self._py,
                                             cols=["#f97316","#fde047","#ef4444","#fff"],count=26)
                    self._end_game(); return
        self._sparks=_tick_particles(self._sparks,gravity=0.28,drag=0.92,fade=6)
        self._set_score(self._score+1)
        if self._score%500==0 and self._score>0:
            self._level+=1; self._speed=min(14.0,5.0+self._level*0.7)
        self.update()

    def _key(self,e):
        if self._move_cd>0: return
        if e.key() in (Qt.Key.Key_Left,Qt.Key.Key_A):
            self._player_lane=max(0,self._player_lane-1); self._move_cd=6
        elif e.key() in (Qt.Key.Key_Right,Qt.Key.Key_D):
            self._player_lane=min(self.LANES-1,self._player_lane+1); self._move_cd=6
        elif e.key() in (Qt.Key.Key_Space,Qt.Key.Key_W,Qt.Key.Key_Up):
            self._boost=38

    def keyPressEvent(self,e):
        self._keys.add(e.key())
        if e.key()==Qt.Key.Key_P: self.pause_resume()
        elif e.key()==Qt.Key.Key_R and self._game_over: self.start_game()
        else: self._key(e)
        e.accept()
    def keyReleaseEvent(self,e): self._keys.discard(e.key()); e.accept()

    def paintEvent(self, ev):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W,H=self.width(),self.height()
        if W==0 or H==0: return
        hy=H*0.38
        _draw_sky(p,W,hy,phase=self._sky_phase)
        _draw_mountains(p,W,hy,scroll=self._scroll*0.06)
        # Teren poniżej horyzontu
        tg=QLinearGradient(0,hy,0,H)
        tg.setColorAt(0,QColor("#141020")); tg.setColorAt(1,QColor("#0a0814"))
        p.fillRect(0,int(hy),W,H,QBrush(tg))
        # Pseudo-3D droga
        _draw_road_3d(p,W,H,hy,self._scroll,self._segments,self._seg_h,lanes=self.LANES)
        # Vanishing point fog
        vg3=QLinearGradient(0,int(hy),0,int(hy+H*0.18))
        vg3.setColorAt(0,QColor("#141020")); vg3.setColorAt(1,QColor(0,0,0,0))
        p.fillRect(0,int(hy),W,int(H*0.18),QBrush(vg3))

        # Deszcz
        rain_a=int(55+20*min(1,self._speed/12))
        p.setPen(QPen(QColor(180,205,245,rain_a),1.2))
        sf2=self._speed/5.0
        for drop in self._rain:
            x2,y2,length2,_=drop
            ex=x2-int(4*sf2); ey=y2+int(length2*sf2)
            p.drawLine(int(x2),int(y2),ex,ey)

        # Dym z aut
        for car in self._traffic:
            _draw_particles(p,car["smoke"],max_a=100)

        # Auta ruchu
        for car in self._traffic:
            _draw_car(p,car["x"],car["y"],self._cw,self._ch,car["col"],
                      speed_ratio=car["spd"]/10.0)

        # Iskry
        _draw_particles(p,self._sparks)

        # Turbo ogień
        for fl in self._flame:
            fc2=QColor(fl["col"]); fc2.setAlpha(int(fl["a"]))
            _bloom(p,fl["x"],fl["y"],fl["r"]*1.6,fc2,layers=2,spread=1.2)
            p.setBrush(QBrush(fc2)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(fl["x"]-fl["r"],fl["y"]-fl["r"],fl["r"]*2,fl["r"]*2))

        # Dym gracza
        _draw_particles(p,self._smoke,max_a=100)

        # Gracz
        pcol="#818cf8" if self._boost==0 else "#fde047"
        _bloom(p,self._lane_x,self._py,self._cw,QColor(self.ACC_COL),layers=3,spread=1.5)
        _draw_car(p,self._lane_x,self._py,self._cw,self._ch,pcol,
                  is_player=True,speed_ratio=self._speed/14.0)

        # Turbo flash
        if self._boost>30:
            frac=(self._boost-30)/8.0
            p.fillRect(0,0,W,H,QColor(255,240,100,int(80*frac)))
            p.setFont(QFont("Courier New",22,QFont.Weight.Bold))
            p.setPen(QColor(self.ACC_COL))
            p.drawText(QRect(0,H//2-32,W,44),Qt.AlignmentFlag.AlignCenter,"⚡ TURBO ⚡")

        # Krople deszczu na ekranie
        splat=random.Random(self._tick_n//3)
        for _ in range(6):
            sx5=splat.randint(0,W); sy5=splat.randint(0,H)
            p.fillRect(sx5,sy5,2,1,QColor(170,200,240,splat.randint(8,22)))

        act2=self._speed*(1.8 if self._boost else 1.0)
        _draw_hud(p,W,H,self._score,self._level,acc_col=self.ACC_COL,
                  speed=act2,max_spd=14.0*1.8,
                  left_info=f"wyprzedzone: {self._overtakes}",
                  right_info="SPACJA = TURBO",
                  lap_info=f"LVL {self._level}")

        if not self._running and not self._game_over:
            _draw_overlay(p,W,H,"HIGHWAY STAR","← →/A/D = pas  ·  Spacja/W = TURBO  ·  wyprzedzaj auta!",self.ACC_COL)
        elif self._game_over:
            _draw_overlay(p,W,H,"KOLIZJA!",f"Wynik: {self._score}    Wyprzedzonych: {self._overtakes}    R = restart",self.ACC_COL)
        elif not self._running:
            _draw_overlay(p,W,H,"PAUZA","P = wznów",self.ACC_COL)


# ══════════════════════════════════════════════════════════════════════════════
#  PLUGIN EXPORT
# ══════════════════════════════════════════════════════════════════════════════
PLUGIN_GAMES = [
    ("topdown_racer",  "TopDown Racer",  TopDownRacerWidget),
    ("pixel_rally",    "Pixel Rally",    PixelRallyWidget),
    ("neon_drift",     "Neon Drift",     NeonDriftWidget),
    ("obstacle_rush",  "Obstacle Rush",  ObstacleRushWidget),
    ("highway_star",   "Highway Star",   HighwayStarWidget),
]
PLUGIN_ICONS = {
    "topdown_racer":"🚗","pixel_rally":"🏁","neon_drift":"💫",
    "obstacle_rush":"🚧","highway_star":"⭐",
}
PLUGIN_HINTS = {
    "topdown_racer": "A/D lub Strzałki=zmień pas\nP=pauza  R=restart",
    "pixel_rally":   "A/D lub Strzałki=kieruj\nP=pauza  R=restart",
    "neon_drift":    "WASD=gaz/skręt\nP=pauza  R=restart",
    "obstacle_rush": "← → lub A/D=zmień pas\nP=pauza  R=restart",
    "highway_star":  "← →/A/D=pas  Spacja=TURBO\nP=pauza  R=restart",
}
