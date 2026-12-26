"""What every place shares: the pot, the chest, the door and the wall that can be broken. They are on the temple's sheet."""
from draw_blocks import bricks, FOOT, MIDDLE
from draw_parts import *

def pot():
    """A clay pot with a white pattern. Brighter than the pots of the scenery, because it can be broken"""
    p = turned((4, 5, 5, 4, 4, 6, 7, 7, 8, 8, 8, 8, 7, 7, 6, 5, 4), CLAY); a = Art(17, 17); a.put(p, 0, 0); m = a.mask()
    for x in range(17):
        for y, on in ((7, 1), (9 + abs(x % 4 - 2) - 1, 1), (12, x % 3)):
            if on and 0 < x < 16 and m[y, x]: a.dot(x, y, CLOTH[2] if x < 10 else CLOTH[1])
    a.rect(4, 0, 9, 1, CLAY[4]); return a.outlined(INK)

def chest():
    a = Art(22, 16); a.rect(1, 0, 20, 7, WOOD[3]); a.rect(0, 2, 22, 5, WOOD[3]); a.rect(1, 0, 20, 2, WOOD[4]); a.rect(0, 5, 22, 2, WOOD[2]); a.rect(0, 7, 22, 9, WOOD[2]); a.rect(0, 11, 22, 1, WOOD[1]); a.rect(0, 14, 22, 2, WOOD[1])
    for x in (0, 5, 14, 19): a.rect(x, 0 if x else 1, 3, 16, GOLD[2]); a.rect(x, 1, 1, 15, GOLD[4]); a.rect(x + 2, 1, 1, 15, GOLD[1])
    a.rect(0, 6, 22, 2, GOLD[2]); a.rect(0, 6, 22, 1, GOLD[4]); a.rect(0, 8, 22, 1, INK); a.rect(8, 5, 6, 7, INK); a.rect(9, 5, 4, 6, GOLD[3]); a.rect(9, 5, 4, 1, GOLD[4]); a.rect(10, 7, 2, 3, INK); a.dot(0, 0, INK); return a.outlined(INK)

def door():
    """The gateway at the end of a level: carved pillars, a small tower above, and a swirl of light"""
    S = ramp('54385c 94685c cc9c70 f0cc94 fff0c4'); a = Art(41, 56); c = 20
    a.rect(2, 16, 37, 40, S[1]); a.rect(8, 22, 25, 34, INK); a.rect(9, 23, 23, 33, TEAL[0])
    for k, (rx, ry) in enumerate(((11, 15), (8, 11), (5, 7), (2, 3))): a.oval(c - rx, 39 - ry, 2 * rx + 1, 2 * ry + 1, (TEAL[1], TEAL[2], TEAL[3], (255, 255, 255))[k])
    for k in range(26): t = k / 26; r = 2 + 9 * t; a.dot(c + r * math.cos(t * 9), 39 + r * 1.35 * math.sin(t * 9), TEAL[3]); a.dot(c - r * math.cos(t * 9), 39 - r * 1.35 * math.sin(t * 9), TEAL[0])
    for x in (1, 32): a.rect(x, 20, 8, 36, S[2]); a.rect(x, 20, 3, 36, S[3]); a.rect(x + 6, 20, 2, 36, S[1]); [slab(a, x - 1, y, 10, 6, S) for y in (50, 34)]; a.rect(x - 1, 21, 10, 3, S[4]); a.rect(x - 1, 24, 10, 1, S[0]); a.rect(x + 2, 36, 3, 2, GOLD[3])
    a.rect(0, 15, 41, 6, S[3]); a.rect(0, 15, 41, 1, S[4]); a.rect(0, 20, 41, 1, S[0]); [a.stamp(x, 17, ('.4.', '141', '.1.'), S) for x in range(1, 40, 5)]
    a.rect(4, 9, 33, 6, S[2]); a.rect(4, 9, 33, 1, S[4]); a.rect(27, 10, 10, 5, S[1]); [a.rect(x, 11, 3, 4, S[0]) for x in range(6, 36, 6)]; a.rect(9, 4, 23, 5, S[2]); a.rect(9, 4, 23, 1, S[4]); a.rect(25, 5, 7, 4, S[1]); [a.rect(x, 6, 3, 3, S[0]) for x in range(11, 31, 6)]
    a.rect(12, 2, 17, 2, S[3]); [a.rect(x, 0, 1, 2, GOLD[3]) for x in (14, 17, 20, 23, 26)]; return a.outlined(INK)

def weak_wall():
    """Clay bricks with a big crack, so that it looks breakable everywhere"""
    a = Art(25, 25); bricks(a, 0, 25, [CLAY[0], CLAY[2], CLAY[3]], 4, 5, 8); a.line([(12, 0), (10, 5), (14, 9), (9, 13), (14, 17), (11, 24)], INK, 2); a.line([(9, 13), (4, 16), (2, 20)], INK); a.line([(14, 9), (20, 7), (22, 3)], INK); a.line([(14, 17), (19, 20)], INK); [a.dot(x, y, CLAY[4]) for x, y in ((14, 5), (16, 10), (12, 14), (16, 18), (13, 23), (14, 1))]
    a.rect(0, 0, 25, 1, INK); a.rect(0, 24, 25, 1, INK); a.rect(0, 0, 1, 25, INK); a.rect(24, 0, 1, 25, INK); return a

def spring(open_):
    """A lotus of stone in a small basin, behind a weak wall. It opens under her hand, and water comes up through it"""
    S = ramp('2c3c60 48688c 7098ac a8ccc8 e8fce8'); a = Art(31, 30); slab(a, 3, 24, 25, 6, S); slab(a, 0, 20, 31, 5, S); a.rect(2, 20, 27, 1, TEAL[3] if open_ else S[0])
    if open_:
        for x, y, h in ((15, 0, 14), (11, 4, 10), (19, 4, 10), (8, 9, 6), (22, 9, 6)): a.rect(x, y, 1, h, TEAL[3]); a.dot(x, y, CLOTH[3])
        a.poly([(1, 13), (8, 12), (15, 20), (7, 20)], SPICE[4][1]); a.poly([(29, 13), (22, 12), (15, 20), (23, 20)], SPICE[4][1]); a.poly([(6, 8), (13, 13), (15, 20), (10, 19)], SPICE[4][2]); a.poly([(24, 8), (17, 13), (15, 20), (20, 19)], SPICE[4][2]); a.oval(13, 14, 5, 4, CLOTH[2]); a.dot(15, 15, CLOTH[3])
    else: a.poly([(15, 6), (21, 13), (19, 20), (11, 20), (9, 13)], S[2]); a.poly([(15, 6), (9, 13), (11, 20), (14, 20)], S[3]); a.line([(15, 6), (13, 13), (14, 19)], S[1]); a.line([(15, 6), (18, 13), (17, 19)], S[1])
    return a.outlined(INK)

def rain_bowl(full):
    """A brass bowl on a stand that catches the rain of a Sanctum. A drink from it heals her"""
    S = ramp('2c3c60 48688c 7098ac a8ccc8 e8fce8'); a = Art(37, 38); slab(a, 6, 32, 25, 6, S); slab(a, 11, 20, 15, 12, S); a.poly([(1, 10), (35, 10), (29, 20), (7, 20)], GOLD[2]); a.poly([(1, 10), (12, 10), (12, 20), (7, 20)], GOLD[3]); a.rect(0, 8, 37, 3, GOLD[3]); a.rect(0, 8, 37, 1, GOLD[4]); a.rect(27, 12, 5, 4, GOLD[1])
    if full: a.rect(3, 6, 31, 3, TEAL[2]); a.rect(3, 6, 31, 1, CLOTH[3]); [a.rect(x, y, 1, 4, TEAL[3]) for x, y in ((9, 1), (18, 0), (27, 2))]; [a.rect(x, 10, 1, h, TEAL[3]) for x, h in ((6, 6), (31, 9))]
    else: a.rect(4, 7, 29, 1, INK)
    return a.outlined(INK)

def props(): return {'Spring': (spring(False), FOOT), 'SpringOpen': (spring(True), FOOT), 'RainBowl': (rain_bowl(True), FOOT), 'RainBowlEmpty': (rain_bowl(False), FOOT), 'BreakableWall': (weak_wall(), MIDDLE), 'Pot': (pot(), FOOT), 'Chest': (chest(), FOOT), 'Door': (door(), FOOT)}
