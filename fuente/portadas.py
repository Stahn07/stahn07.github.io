#!/usr/bin/env python3
"""Dibuja las portadas de img/portadas/. Solo hace falta ejecutarlo si se cambia un dibujo."""
import math, random
from pathlib import Path
SAL = Path(__file__).resolve().parent.parent / "img" / "portadas"

def grad(i, *c, x2=0, y2=1):
    p = "".join(f'<stop offset="{o}" stop-color="{k}"{f" stop-opacity=\"{a}\"" if a != 1 else ""}/>' for o, k, a in c)
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{p}</linearGradient>'
def rad(i, *c):
    p = "".join(f'<stop offset="{o}" stop-color="{k}" stop-opacity="{a}"/>' for o, k, a in c)
    return f'<radialGradient id="{i}">{p}</radialGradient>'
def rect(x, y, w, h, f, extra=""): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}" {extra}/>'
def path(d, f, extra=""): return f'<path d="{d}" fill="{f}" {extra}/>'
def guarda(n, defs, cuerpo):
    (SAL / f"{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice"><defs>{defs}</defs>{"".join(cuerpo)}</svg>', "utf-8")

def bosque(r, base, alto, color, paso=26):
    d = f"M-20 1000V{base}"
    x = -20
    while x < 1020:
        h = alto * r.uniform(.55, 1); w = paso * r.uniform(.8, 1.3)
        d += f"L{x+w*.24:.0f} {base-h*.42:.0f}H{x+w*.34:.0f}L{x+w/2:.0f} {base-h:.0f}L{x+w*.66:.0f} {base-h*.42:.0f}H{x+w*.76:.0f}L{x+w:.0f} {base}"
        x += w
    return path(d + "V1000Z", color)

def rosa(x, y, s, giro=0):
    p = ['<g transform="translate(%g %g) rotate(%g) scale(%g)">' % (x, y, giro, s)]
    for a in range(0, 360, 72):
        p.append(f'<ellipse cx="0" cy="-23" rx="27" ry="25" fill="#8e1431" transform="rotate({a})"/>')
    for a in range(36, 396, 72):
        p.append(f'<ellipse cx="0" cy="-15" rx="20" ry="19" fill="#b81e40" transform="rotate({a})"/>')
    p.append('<circle r="19" fill="#d8375a"/><path d="M-13 3C-13-14 11-16 12-1C12 11-5 12-6 2C-6-5 4-6 5 0" fill="none" stroke="#7d0f2a" stroke-width="4.5" stroke-linecap="round"/>')
    p.append('<path d="M-38-24C-28-44-8-50 8-47" fill="none" stroke="#f0708a" stroke-width="4" stroke-linecap="round" opacity=".7"/></g>')
    return "".join(p)

def hoja(x, y, a, s=1):
    return f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><path d="M0 0C14-26 44-30 66-8C46 14 18 16 0 0Z" fill="#1d3a2b"/><path d="M0 0C14-26 44-30 66-8Z" fill="#2f5a40"/></g>'

def mansion():
    r = random.Random(4)
    d = grad("c", (0, "#2a0d2b", 1), (.45, "#7a1c3f", 1), (.8, "#d9674f", 1), (1, "#f0a36b", 1)) + rad("h", (0, "#ffe9c9", .75), (1, "#ffe9c9", 0)) + grad("m", (0, "#34142f", 1), (1, "#1c0a1d", 1)) + grad("s", (0, "#f3b27c", 1), (1, "#7a2a3c", 1))
    b = [rect(0, 0, 1000, 1000, "url(#c)"), '<circle cx="655" cy="300" r="330" fill="url(#h)"/>', '<circle cx="655" cy="300" r="128" fill="#fff0d6"/>', '<circle cx="615" cy="270" r="22" fill="#f3d9b4"/><circle cx="700" cy="335" r="34" fill="#f3d9b4"/><circle cx="668" cy="232" r="12" fill="#f3d9b4"/>']
    for x, y, w in ((90, 210, 330), (560, 375, 420), (-60, 420, 360)):
        b.append(path(f"M{x} {y}C{x+w*.2:g} {y-26} {x+w*.35:g} {y-10} {x+w*.5:g} {y-24}S{x+w*.85:g} {y-16} {x+w} {y}C{x+w*.8:g} {y+9} {x+w*.2:g} {y+9} {x} {y}Z", "#f7b98a", 'opacity=".38"'))
    b += [bosque(r, 640, 95, "#a03b4c", 34), bosque(r, 690, 120, "#6b2140", 38)]
    # casa: cuerpo, dos alas y torre
    M, T, L = "url(#m)", "#1a081b", "#6d2a45"
    def casa(x, y, w, h): return rect(x, y, w, h, M) + rect(x + w - 7, y, 7, h, L)
    def tejado(x, y, w, h, v=16): return path(f"M{x-v} {y}L{x+w*.22:g} {y-h}H{x+w*.78:g}L{x+w+v} {y}Z", T) + path(f"M{x+w*.78:g} {y-h}L{x+w+v} {y}h-11L{x+w*.75:g} {y-h}Z", L)
    def pico(x, y, w, h): return path(f"M{x-12} {y}L{x+w/2:g} {y-h}L{x+w+12} {y}Z", T) + path(f"M{x+w/2:g} {y-h}L{x+w+12} {y}h-13Z", L) + rect(x + w/2 - 2, y - h - 30, 4, 34, T)
    def ventana(x, y, w=22, h=44, luz=True):
        k = "#ffd27d" if luz else "#4a1d3a"
        return path(f"M{x} {y+h}V{y+w/2:g}A{w/2:g} {w/2:g} 0 0 1 {x+w} {y+w/2:g}V{y+h}Z", k) + rect(x + w/2 - 1.5, y, 3, h, T) + rect(x, y + h*.55, w, 3, T)
    b += [rect(300, 455, 26, 80, T), rect(690, 440, 26, 90, T)]
    b += [casa(230, 590, 180, 190), tejado(230, 590, 180, 70), casa(620, 590, 170, 190), tejado(620, 590, 170, 70)]
    b += [casa(385, 530, 260, 250), tejado(385, 530, 260, 90), casa(560, 420, 84, 360), pico(560, 420, 84, 130)]
    b += [path("M430 535L490 440L550 535Z", M), path("M422 540L490 432L558 540L548 540L490 450L432 540Z", T), '<circle cx="490" cy="500" r="17" fill="#ffd27d"/><path d="M473 500h34M490 483v34" stroke="#1a081b" stroke-width="3"/>']
    luces = {(255, 620), (590, 455), (425, 570), (515, 650), (690, 620), (335, 690)}
    for x, y in [(255, 620), (305, 620), (355, 620), (255, 700), (305, 700), (355, 700), (645, 620), (690, 620), (735, 620), (645, 700), (690, 700), (735, 700), (425, 570), (470, 570), (515, 570), (425, 650), (515, 650), (590, 455), (590, 560), (590, 650)]:
        b.append(ventana(x, y, luz=(x, y) in luces or r.random() < .3))
    b += [path("M462 780V706A25 25 0 0 1 512 706V780Z", "#0f0410"), path("M468 780V708A19 19 0 0 1 506 708V780Z", "#ffbe68")]
    b += [path("M-10 792C200 752 380 772 487 772S800 752 1010 798V1000H-10Z", "#2b0f27"), path("M462 778H512C520 850 600 890 640 1000H350C400 890 456 850 462 778Z", "url(#s)", 'opacity=".75"')]
    # rosal en primer plano
    b.append(path("M-10 880C120 838 250 900 380 930S640 962 760 918S930 850 1010 872V1010H-10Z", "#130613"))
    b.append('<g fill="none" stroke="#132a1f" stroke-width="9" stroke-linecap="round"><path d="M-10 960C80 900 120 830 90 740M60 1000C160 940 220 900 265 850M1010 960C930 900 900 820 925 720M960 1000C880 950 800 930 760 865M200 1000C300 960 340 950 380 925"/></g>')
    for a in ((95, 800, -30), (90, 780, 190), (200, 905, 20), (225, 885, -140), (920, 790, 200), (905, 830, -20), (800, 910, 170), (830, 935, 10), (330, 958, -60), (40, 920, -80), (975, 915, 220)): b.append(hoja(*a, 1.15))
    for a in ((88, 735, 1.35, 10), (268, 846, 1.1, 40), (928, 712, 1.4, -15), (757, 862, 1.12, 25), (30, 895, 1.0, 60), (985, 868, 1.05, 80), (385, 928, .8, 15), (160, 965, 1.15, -30), (870, 968, 1.2, 0)): b.append(rosa(*a))
    guarda("fata-morgana", d, b)

def nieve():
    r = random.Random(11)
    d = grad("c", (0, "#0f2350", 1), (.5, "#3a63a8", 1), (.82, "#a9c8ec", 1), (1, "#dcebfb", 1)) + rad("h", (0, "#ffe6ad", .95), (.35, "#ffdc96", .4), (1, "#ffdc96", 0)) + grad("n", (0, "#ffffff", 1), (1, "#bcd4f0", 1)) + grad("l", (0, "#ffe9b8", .55), (1, "#ffe9b8", 0)) + grad("g", (0, "#d98b45", 1), (1, "#8f4a22", 1), x2=1)
    b = [rect(0, 0, 1000, 1000, "url(#c)")]
    for base, col, luz, hmin, hmax, pr in ((760, "#7fa3d6", "#cfe2f8", 130, 330, .18), (790, "#456fae", "#ffe3a3", 110, 280, .34), (815, "#26457f", "#ffd987", 60, 200, .42)):
        x = -20
        while x < 1010:
            w = r.randint(62, 128); h = r.randint(hmin, hmax); y = base - h
            b.append(rect(x, y, w, h + 60, col)); b.append(rect(x - 3, y - 7, w + 6, 10, "#eef6ff"))
            if r.random() < .3: b.append(rect(x + w*.6, y - 42, 5, 40, col))
            for wy in range(int(y) + 20, base - 12, 26):
                for wx in range(int(x) + 11, int(x + w) - 14, 19):
                    if r.random() < pr: b.append(rect(wx, wy, 9, 13, luz))
            x += w + r.choice((0, 0, 7))
    b.append(path("M-10 800C160 768 330 806 520 794S850 768 1010 800V1000H-10Z", "#c6dcf5"))
    # farola
    b += ['<circle cx="648" cy="352" r="330" fill="url(#h)"/>', path("M606 372L430 880H880L690 372Z", "url(#l)")]
    b += ['<ellipse cx="655" cy="866" rx="225" ry="26" fill="#fff0c9" opacity=".8"/>']
    b += [rect(641, 392, 14, 470, "#14244a"), rect(651, 392, 4, 470, "#6f8fc4"), rect(628, 820, 40, 44, "#14244a"), rect(618, 856, 60, 14, "#14244a"), rect(630, 470, 36, 9, "#14244a")]
    b += [path("M612 312H684L672 388H624Z", "#fff3cf"), path("M600 314L648 268L696 314Z", "#14244a"), path("M598 312C612 286 632 268 648 262C666 268 686 286 698 312C670 300 626 300 598 312Z", "#ffffff"), rect(620, 386, 56, 10, "#14244a"), rect(646, 312, 4, 76, "#14244a")]
    # banco
    b += [rect(268, 742, 300, 17, "#5b3a35"), rect(268, 772, 300, 17, "#4c2f2d"), rect(256, 812, 324, 18, "#6d463d"), rect(286, 738, 12, 140, "#14244a"), rect(536, 738, 12, 140, "#14244a")]
    b += [path("M262 744C300 728 350 734 400 730S520 728 574 744C540 752 300 752 262 744Z", "#fff"), path("M250 814C300 796 380 804 420 800S550 798 586 814C560 824 280 824 250 814Z", "#fff")]
    # guitarra apoyada en el banco
    b.append('<g transform="translate(418 730) rotate(14)"><path d="M-62 70C-66 34-46 20-43 0C-42-30-22-44 0-44S42-30 43 0C46 20 66 34 62 70C60 112 32 128 0 128S-60 112-62 70Z" fill="#5a2c16"/><path d="M-54 70C-58 38-39 22-36 0C-35-25-19-37 0-37S35-25 36 0C39 22 58 38 54 70C52 104 28 120 0 120S-52 104-54 70Z" fill="url(#g)"/><circle cy="28" r="19" fill="#2c1410"/><circle cy="28" r="24" fill="none" stroke="#ffdca0" stroke-width="3"/><rect x="-22" y="82" width="44" height="9" rx="3" fill="#2c1410"/><rect x="-9" y="-222" width="18" height="236" fill="#3a1d14"/><path d="M-9-190h18M-9-160h18M-9-132h18M-9-106h18M-9-82h18M-9-60h18M-9-40h18" stroke="#e8c48c" stroke-width="2"/><path d="M-14-222L-12-278H12L14-222Z" fill="#5a2c16"/><g fill="#f3e2bf"><circle cx="-18" cy="-264" r="5"/><circle cx="-18" cy="-248" r="5"/><circle cx="-18" cy="-232" r="5"/><circle cx="18" cy="-264" r="5"/><circle cx="18" cy="-248" r="5"/><circle cx="18" cy="-232" r="5"/></g><path d="M-5-222V84M0-222V84M5-222V84" stroke="#fff1cf" stroke-width="1.3"/></g>')
    b += [path("M-10 872C140 834 300 880 470 866S820 842 1010 878V1010H-10Z", "url(#n)"), path("M-10 940C200 900 420 950 640 930S900 918 1010 940V1010H-10Z", "#ffffff")]
    for i in range(8): b.append(f'<ellipse cx="{742+i*34+(i%2)*10}" cy="{886+i*13-(i%2)*9}" rx="{9+i*.8:g}" ry="{4+i*.4:g}" fill="#93b4de"/>')
    for i in range(150):
        k = r.choice((2.2, 3, 4, 5.5, 8)); b.append(f'<circle cx="{r.randint(0,1000)}" cy="{r.randint(0,960)}" r="{k}" fill="#fff" opacity="{r.choice((.55,.75,.95))}"/>')
    guarda("white-album-2", d, b)

def teatro():
    r = random.Random(3)
    d = grad("f", (0, "#1c1b4e", 1), (.6, "#5a4aa8", 1), (1, "#e9a5c0", 1)) + grad("t", (0, "#5c0f3c", 1), (.5, "#c42a6a", 1), (1, "#5c0f3c", 1), x2=1, y2=0) + grad("p", (0, "#e8b26a", 1), (1, "#8a4a35", 1)) + grad("z", (0, "#fff6d2", .75), (1, "#fff6d2", .12)) + grad("o", (0, "#ffe7a3", 1), (.5, "#d9a03a", 1), (1, "#9a6420", 1))
    b = [rect(0, 0, 1000, 1000, "url(#f)")]
    # decorado: luna y estrellas colgadas, colinas pintadas
    for x, y, s in ((300, 330, 20), (385, 250, 14), (455, 385, 17), (560, 262, 15), (690, 372, 22), (735, 270, 13), (330, 455, 12)):
        pts = " ".join(f"{x+(s if i%2==0 else s*.42)*math.sin(i*math.pi/5):.1f},{y-(s if i%2==0 else s*.42)*math.cos(i*math.pi/5):.1f}" for i in range(10))
        b.append(f'<path d="M{x} 0V{y-s}" stroke="#c9b8f0" stroke-width="1.5" opacity=".6"/><polygon points="{pts}" fill="#ffe08a"/>')
    b.append('<path d="M622 0V330" stroke="#c9b8f0" stroke-width="1.5" opacity=".6"/>' + path("M660 330A74 74 0 1 0 668 470A92 92 0 0 1 660 330Z", "#fff1c4"))
    b += [path("M100 640C240 520 350 560 470 610S760 520 900 640V760H100Z", "#7d5cc0"), path("M100 690C260 610 380 660 520 670S760 610 900 690V760H100Z", "#4d3594")]
    # escenario y foco
    b += [path("M90 730H910L1000 868H0Z", "url(#p)")]
    for i in range(-7, 8): b.append(f'<path d="M{500+i*56} 730L{500+i*74} 868" stroke="#7a3f2d" stroke-width="2.5" opacity=".55"/>')
    b += [path("M470 0H530L690 800H310Z", "url(#z)"), '<ellipse cx="500" cy="798" rx="190" ry="37" fill="#fff3c4"/>']
    # silla con chistera y rosa
    b += ['<ellipse cx="506" cy="812" rx="92" ry="13" fill="#b77a4a"/>', '<g fill="none" stroke="#3a1730" stroke-width="11" stroke-linecap="round"><path d="M446 690L434 806M554 690L566 806M462 690V796M538 690V796M448 688V566C448 524 552 524 552 566V688"/><path d="M474 682V562M500 682V548M526 682V562" stroke-width="6"/></g>', path("M432 684H568L576 704H424Z", "#c42a6a"), path("M432 684H568L570 690H430Z", "#f286ae")]
    b += ['<g transform="translate(500 678) rotate(-5)"><ellipse cy="0" rx="62" ry="11" fill="#15102b"/><path d="M-40 0L-44-68C-30-76 30-76 44-68L40 0C24 7-24 7-40 0Z" fill="#241b45"/><path d="M-41-20L-40 0C-24 7 24 7 40 0L41-20C24-13-24-13-41-20Z" fill="#e8b84f"/><ellipse cy="-69" rx="44" ry="8" fill="#3c2f6b"/><path d="M30-62L27-22" stroke="#6b5aa8" stroke-width="5" stroke-linecap="round"/></g>']
    b += [path("M0 868H1000V905H0Z", "#5e2b2f"), rect(0, 868, 1000, 7, "#f3c884")]
    for x in range(70, 1000, 107): b += [path(f"M{x-24} 868A24 20 0 0 1 {x+24} 868Z", "#e8b84f"), path(f"M{x-13} 868A13 11 0 0 1 {x+13} 868Z", "#fff6d2")]
    # telones con pliegues, recogidos a los lados
    for esp in (False, True):
        g = []
        for i in range(6):
            a, z = i * 46 - 20, (i + 1) * 46 - 20
            g.append(path(f"M{a} 0H{z+2}C{z} 260 {z*.95:g} 430 {z*.42:.0f} 590C{z*.5:.0f} 700 {z*.72:.0f} 780 {z*.74:.0f} 880H{a*.74:.0f}C{a*.72:.0f} 780 {a*.5:.0f} 700 {a*.42:.0f} 590C{a*.95:g} 430 {a} 260 {a} 0Z", "url(#t)"))
        g.append(path("M-10 572C40 590 80 590 118 566L126 598C84 624 40 624-10 606Z", "url(#o)") + '<circle cx="116" cy="588" r="16" fill="#e8b84f"/><path d="M108 602L98 676H134L124 602Z" fill="#d9a03a"/>')
        b.append(f'<g{" transform=\"matrix(-1 0 0 1 1000 0)\"" if esp else ""}>{"".join(g)}</g>')
    n = 7; w = 1000 / n
    for i in range(n):
        x = i * w; b.append(path(f"M{x:.1f} 0H{x+w:.1f}V96C{x+w*.8:.1f} 182 {x+w*.2:.1f} 182 {x:.1f} 96Z", "url(#t)") + f'<path d="M{x:.1f} 96C{x+w*.2:.1f} 182 {x+w*.8:.1f} 182 {x+w:.1f} 96" fill="none" stroke="#e8b84f" stroke-width="9"/>')
    b += [rect(0, 0, 1000, 34, "url(#o)")]
    # butacas
    b.append(rect(0, 905, 1000, 95, "#2a0c28"))
    for fila, (y, s, k, k2) in enumerate(((905, 104, "#3b1238", "#6e2358"), (955, 124, "#22091f", "#4a1740"))):
        b.append(rect(0, y + 34, 1000, 100, k))
        for x in range(-60 + fila * 40, 1040, s): b.append(path(f"M{x+6} 1010V{y+28}C{x+6} {y-12} {x+s-6} {y-12} {x+s-6} {y+28}V1010Z", k) + path(f"M{x+14} {y+20}C{x+22} {y-4} {x+s-22} {y-4} {x+s-14} {y+20}C{x+s-26} {y+6} {x+26} {y+6} {x+14} {y+20}Z", k2))
    guarda("jack-jeanne", d, b)

if __name__ == "__main__":
    SAL.mkdir(parents=True, exist_ok=True); mansion(); nieve(); teatro()
    print("Portadas dibujadas en", SAL)
