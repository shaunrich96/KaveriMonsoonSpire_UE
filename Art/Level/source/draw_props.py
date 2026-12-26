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

def props(): return {'BreakableWall': (weak_wall(), MIDDLE), 'Pot': (pot(), FOOT), 'Chest': (chest(), FOOT), 'Door': (door(), FOOT)}
