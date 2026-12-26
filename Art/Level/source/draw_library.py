"""The palm-leaf library: halls of carved wood, full of manuscripts wrapped in cloth."""
from draw_parts import *

R = random.Random(31)
TEAK = ramp('34183c 5c2844 8c4444 c0684c e8a064')
WALL = ramp('4c1c48 7c2c50 a43c54 c85c5c')
PAPER = ramp('a87050 dcac70 f8dc9c fff8d4')
NIGHT = ramp('283478 3c54a8 6c90d4 b4d4f0')
STYLE = dict(ink=INK, course=5, top=ramp('5c2844 944c48 cc8454 f0bc74 ffecac'), body=[ramp('3c1c40 6c3048 8c4450'), ramp('301840 502848 6c3450'), ramp('24143c 3c2044 4c2848'), ramp('180c2c 24143c 341c44')], trim=GOLD, wood=TEAK, cloths=(RED, SPICE[1]), spike=ramp('8c4434 c88434 f4bc48 fff098 ffffe0'), mote=rgb('ffe094'))
WRAPS = [RED, TEAL, VIOLET, SPICE[1], BLUE, SPICE[2], SPICE[4], PAPER]

def bundle(w, h):
    """A manuscript: palm leaves between two boards, wrapped in cloth and tied"""
    a = Art(w, h); C = R.choice(WRAPS); a.rect(0, 0, w, h, C[1]); a.rect(0, 0, w, h - 2, C[2]); a.rect(1, 0, w - 2, 1, C[3]); a.rect(w - 2, 1, 2, h - 1, C[1]); [a.rect(x, 0, 1, h, PAPER[2]) for x in ((w // 2,) if w < 14 else (w // 4, w * 3 // 4))]
    if R.random() < .3: a.rect(0, 1, 2, h - 2, PAPER[3]); a.rect(0, h // 2, 2, 1, PAPER[0])
    return a
def scrolls(): a = Art(16, 11); [(a.disc(x, y, 2, PAPER[1]), a.disc(x - .4, y - .4, 1, PAPER[3]), a.dot(x, y, TEAK[1])) for x, y in ((2, 8), (7, 8), (12, 8), (4, 4), (9, 4), (7, 1))]; return a
def shelves(a, x, y, w, h, step=17):
    """A bookcase from the floor to the ceiling"""
    a.rect(x, y, w, h, DEEP[0]); a.rect(x + 4, y, w - 8, h, DEEP[1])
    for v in range(y + step - 3, y + h + step, step):
        q = x + 6
        while q < x + w - 9:
            k = R.random(); room = x + w - 6 - q
            if k < .12: q += 7; continue
            if k < .22 and room > 17: t = scrolls()
            elif k < .30 and room > 12: t = jar('small', R.choice((GOLD, CLAY)))
            else:
                n = min(room, R.randrange(10, 20)); hh = R.choice((3, 4, 4, 5)); t = Art(n, 13); z = 13
                for _ in range(R.choice((1, 2, 2, 3))):
                    if z - hh < 0: break
                    m = n - R.choice((0, 0, 2)); a_ = bundle(m, hh); z -= hh; t.put(a_, R.choice((0, n - m)), z)
            a.put(t, q, v - t.h); q += t.w + R.choice((1, 1, 2))
        a.rect(x + 3, v, w - 6, 3, TEAK[2]); a.rect(x + 3, v, w - 6, 1, TEAK[4]); a.rect(x + 3, v + 3, w - 6, 2, DEEP[0])
    for q in (x, x + w - 5): a.rect(q, y, 5, h, TEAK[2]); a.rect(q, y, 1, h, TEAK[4]); a.rect(q + 4, y, 1, h, TEAK[0])
def column(h):
    """A carved pillar of teak with brass bands"""
    a = Art(42, h); c = 21; a.rect(c - 8, 0, 16, h, TEAK[2]); a.rect(c - 8, 0, 5, h, TEAK[3]); a.rect(c - 7, 0, 1, h, TEAK[4]); a.rect(c + 4, 0, 4, h, TEAK[1]); slab(a, c - 14, h - 10, 28, 10, TEAK); slab(a, c - 11, h - 16, 22, 6, TEAK)
    for y in (46, h // 2 + 4, h - 58): a.oval(c - 12, y, 24, 16, TEAK[1]); a.oval(c - 12, y, 21, 14, TEAK[3]); a.oval(c - 8, y + 1, 9, 7, TEAK[4]); [a.rect(c - 10, v, 20, 3, GOLD[2]) or a.rect(c - 10, v, 9, 1, GOLD[4]) for v in (y - 4, y + 17)]
    for k in range(4): a.rect(c - 11 - k * 3, 26 - k * 7, 22 + k * 6, 6, TEAK[2 + k % 2]); a.rect(c - 11 - k * 3, 26 - k * 7, 22 + k * 6, 1, TEAK[4])
    return a.outlined(INK)
def lattice(w, h):
    """A carved wooden screen with the night behind it"""
    a = Art(w, h); a.rect(0, 0, w, h, TEAK[1]); a.rect(2, 2, w - 4, h - 4, TEAK[3]); a.rect(5, 5, w - 10, h - 10, NIGHT[1]); a.rect(5, 5, w - 10, h // 3, NIGHT[0]); a.disc(w * .66, h * .28, 11, NIGHT[2]); a.disc(w * .66, h * .28, 8, NIGHT[3])
    for x in range(5, w - 5, 8):
        for y in range(5, h - 5, 8): a.stamp(x, y, ('22.....2', '2.......', '...22...', '..2..2..', '..2..2..', '...22...', '2.......', '22.....2'), TEAK)
    a.rect(0, 0, w, 1, TEAK[4]); a.rect(0, h // 2 - 2, w, 4, TEAK[3]); a.rect(0, h // 2 - 2, w, 1, TEAK[4]); a.rect(-1, h - 5, w + 2, 5, TEAK[3]); return a.outlined(INK)
def desk():
    """A low writing desk with an open palm-leaf book, a stylus and a lamp"""
    a = Art(64, 40); a.rect(2, 22, 60, 4, TEAK[4]); a.rect(2, 24, 60, 2, TEAK[3]); a.rect(5, 26, 54, 14, TEAK[1]); [slab(a, x, 28, 14, 10, TEAK) for x in (8, 25, 42)]; a.poly([(12, 21), (16, 14), (42, 14), (46, 21)], PAPER[2]); [a.rect(17, y, 26, 1, PAPER[0]) for y in (16, 18)]; a.line([(12, 21), (16, 14), (42, 14)], PAPER[3]); a.line([(38, 17), (45, 8)], GOLD[3]); a = a.outlined(INK); l = standing_lamp(26, GOLD, 1); a.put(l, 42, -3); return a
def ladder(h): a = Art(22, h); [a.rect(3, y, 16, 2, TEAK[4]) or a.rect(3, y + 2, 16, 1, TEAK[1]) for y in range(5, h, 10)]; [a.rect(x, 0, 3, h, TEAK[3]) or a.rect(x + 2, 0, 1, h, TEAK[1]) for x in (0, 19)]; return a.outlined(INK)
def pile(): a = Art(34, 22); y = 22; [(a.put(b := bundle(R.randrange(20, 32), 5), R.randrange(0, 4), (y := y - 5))) for _ in range(4)]; return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; a.rect(0, 0, 825, 275, WALL[0]); lot = (0, 165, 330, 495, 660)
    for i, x in enumerate(lot):
        if i in (1, 3): a.rect(x + 20, 0, 145, base, WALL[1]); [a.stamp(q, v, ('..2..', '.232.', '23.32', '.232.', '..2..'), WALL) for v in range(16, 170, 22) for q in range(x + 34 + (v // 22 % 2) * 9, x + 150, 18)]; t = lattice(75, 78); a.put(t, x + 55, 94); a.rect(x + 20, base - 72, 145, 4, TEAK[3]); a.rect(x + 20, base - 72, 145, 1, TEAK[4]); a.rect(x + 20, base - 68, 145, 60, TEAK[1]); [slab(a, q, base - 62, 26, 44, TEAK) for q in range(x + 27, x + 150, 30)]
        else: shelves(a, x + 18, -4, 76, base - 2, 19); shelves(a, x + 94, -4, 74, base - 2, 19)
    x = lot[3] + 21; g = np.array(a.im); g[112:base - 6, x:x + 143] = 0; a._set(g); a.rect(x, 104, 143, 9, TEAK[2]); a.rect(x, 104, 143, 1, TEAK[4]); a.rect(x, 112, 143, 1, INK)      # an opening to the next hall
    for k in range(12): a.stamp(x + 1 + k * 12, 113, ('02222222220.', '0222222222..', '.02222220...', '..022220....', '....00......'), RED if k % 2 else SPICE[1])
    a.rect(0, base - 6, 825, 40, TEAK[1]); y = base - 6
    for h, w in ((4, 46), (6, 58), (8, 70), (14, 84)): a.rect(0, y, 825, 1, TEAK[3]); a.rect(0, y + 1, 825, h - 1, TEAK[2]); [a.rect(q, y, 1, h, TEAK[0]) for q in range(h * 7 % 30, 825, w)]; y += h
    a.rect(0, 0, 825, 9, TEAK[2]); a.rect(0, 8, 825, 2, TEAK[0]); a.rect(0, 0, 825, 1, TEAK[4]); [a.stamp(q, 3, ('.3.', '343', '.3.'), GOLD) for q in range(3, 825, 11)]
    for x in lot: p = column(base + 1); a.put(p, x - 14, 0, wrap=True)
    for i, x in enumerate(lot): [a.rect(x + 92, 10 + k * 7, 1, 5, GOLD[1]) or a.dot(x + 92, 12 + k * 7, GOLD[3]) for k in range(5 + i % 2 * 0)]; a.put(lamp(), x + 84, 38)
    for x, t in ((54, ladder(150)), (430, ladder(170)), (212, desk()), (546, desk()), (130, pile()), (376, pile()), (292, standing_lamp(50)), (626, standing_lamp(50)), (700, pile()), (776, jar('big', GOLD)), (456, jar('big', CLAY)), (752, jar('tall', BLUE))): a.put(t, x, base + 4 - t.h)
    return behind(a, '3c1c50', .74, .20, .14)

def mid():
    """The next hall, seen through the opening"""
    a = Art(396, 156); a.rect(0, 0, 396, 156, WALL[1])
    for x in range(0, 396, 99): shelves(a, x + 12, 0, 87, 150, 16); a.rect(x, 0, 14, 156, TEAK[2]); a.rect(x, 0, 4, 156, TEAK[4]); a.rect(x + 11, 0, 3, 156, TEAK[1]); a.oval(x - 3, 60, 20, 13, TEAK[3]); a.rect(x - 1, 57, 16, 2, GOLD[3]); a.rect(x - 1, 74, 16, 2, GOLD[3]); a.put(lamp(), x + 48, 18)
    a.rect(0, 146, 396, 10, TEAK[2]); a.rect(0, 146, 396, 1, TEAK[4]); return hazy(a, '8c5470', .52, .40)

def far(): return Art(600, 350, WALL[0])
