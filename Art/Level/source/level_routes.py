# One route for each level. Cells and links take turns: small letters are under the open sky, capitals indoors.
# s start, x door, e way on to the boss, b bell, p place for a hidden spring, h hall, o open air without a floor, # rock, . nothing, w a wall she can't get over
# - and | are ways, = a sealed gate. down: rows under the ground
P = {}
def L(n, text, down=0):
    P[n] = ([l.rstrip() for l in text.strip('\n').split('\n')], down)
L(2, """
b-h-P . .
  | |
s-H h=H-x""")
L(5, """
. o-o-b .
  |
s-h-h-p=X""")
L(6, """
H-H-B .
|   |
P-H H .
  | |
S-H H=E""")
L(7, """
s-h x
  | |
H-H=H
| |
H-P-B""", 2)
L(8, """
H-H=x
|
H B-P
| |
S-H-H""")
L(9, """
. . w . .

o-o-H-P .
|   | |
o . B H .
|     |
s-h-h H=e""")
L(10, """
H-H-B .
| |
H H-P .
|   |
S-H H=E""")
L(11, """
. . h-p=X
    |
. h-h-H #
  |
s-h-B # #""")
L(12, """
b-o . . .
  |
. o-h-p .
  |   |
s-h H-h=X""")
L(13, """
b-o-o-o .
  |   |
. o . o .
  |   |
s-h-p-h=X""")
L(14, """
s-h-H H-x
| | | |
H B-P=H #""", 1)
L(15, """
. . w .

s-h H=e
  | |
H-H H #
|   |
B-P-H #""", 2)
L(16, """
. o-o-B . .
  |
s-h-h-h=h-x
    | |
# # P-H # #""", 1)
L(17, """
s-h-h b
    | |
H-H-H-H
|
H-P-H=X""")
L(18, """
. . . w .

o-o-o-B .
|     |
o . . H .
|     |
o P-H-H .
|     |
s-h . H=X""")
L(19, """
. B-H . . .
    |
s-h-h H-h-x
  |   |
# H-P=H-H #""", 1)
L(20, """
. . . w .

s-h-h H=e
  |   |
B-H-H H #
    | |
# P-H-H #""", 2)
L(21, """
. . b . .
    |
. h-h-h .
  |   |
h-h-H h .
|     |
s-h P-H=X""")
L(22, """
. o-o-b .
  |   |
. o . o .
  |   |
o-o . o .
|     |
s-h-p-h=X""")
L(23, """
. b-o-o .
    |
. . o . .
    |
s-h-h H-X
  |   |
# P-H=H #""", 1)
L(24, """
. h-b . H .
  |     |
h-h-h-h-H .
|     |
s-H H-H-P=X""")
L(25, """
. . w . .

o-o-H-B .
|   |
o . H-P .
|   |
s-h H-H=e""")
L(26, """
. o-o-b .
  |
s-o-o-p=X
  | |
# o o-H #
  | |
# h-b # #""", 2)
L(27, """
S-H # H-x
  |   |
H-H # H #
|     |
H-H-P=H #
  |
# H-H-B #""", 3)
L(28, """
b-o . o-b
  |   |
. o . o .
  |   |
h-h-s-h-h
  |
# H-P=X #""", 1)
L(29, """
. . . h-p=X
      |
. . h-h-H #
    |
. h-h-B # #
  |
s-h-H-B # #""")
L(30, """
. . . w .

b-o-o w .
|   |
o . o-P .
|     |
h . . H .
|     |
s-h-h H=e""")
L(31, """
h-h-h-B .
|   |
H-H H-P .
| | |
s-H H-H=X""")
L(32, """
b-h w H=X
  |   |
H-H H-H .
  | |
s-h-h-P .""")
L(33, """
H-H-H-H
|     |
H X=H-H
|     |
S-P-B B""")
L(34, """
b-h-h-h-B .
|     | |
H . P-H H .
|       |
s-H-H . H=X""")
L(35, """
. . . w .

b-o . w .
|
o . h-H .
|   | |
o-o-h H .
|     |
s-h-P H=e""")
L(36, """
x=H . B
  |   |
H-H-P-H
|     |
H-B . H
|     |
H-H-H-S""")
L(37, """
B-H-H=X
    |
H-H-H .
|
H-P-H .
    |
S-H-B .""")
L(38, """
. . . w .

. h-b-H .
  |   |
H-H H-H .
|   |
H . H . .
|   |
s-p H-H=X""")
L(39, """
S-H B-H
  |   |
H-H-H-H
|   |
H-P H-B
    |
X=H-H-H""")
L(40, """
B-H . . .
  |
S-H . H=E
  |   |
H-H-B H #
|     |
H-P-H-H #""", 2)
L(41, """
. o-o-b .
  |
s-h . . .
  |
. h-h-b .
      |
X=H-P-h-B""")
L(42, """
b-o-o-b . .
  |   |
. o . o . .
  |   |
. h-h-h . .
  |   |
s-H P-H-h=X""")
L(43, """
o-o-b . .
|   |
o . o-o .
|   | |
s-h-h-h X
  |     |
# B-P-H=H""", 1)
L(44, """
s-o-o H-X
  | | |
# o o H #
  | | |
# o-o H #
  |   |
B-h-P=H #""", 3)
L(45, """
H-H-B .
|   |
H P-H .
|   |
H-H-H .
|   |
S-B H=E""")
L(46, """
. o-b . o-b .
  |     |
s-h-h-h-h-h=X
  | | |
# H-P H-H-B #""", 1)
L(47, """
B . X=H-H
|       |
H . . . H
|       |
H-H-P-H-H
|     |
H-H-S-H-B""")
L(48, """
s-o-b w H-X
  |     |
# h # # H #
  |     |
# h-h-B H #
  |     |
# h-H-P=H #""", 3)
L(49, """
b-o-o-p=X
    |
o-o-o w .
|
o-H-B-H .
|
o-o-h-H .
|
s-h-h-H .""")
L(50, """
H-H-H-B .
|   |
H B-H P .
|   | |
H-H H-H .
|     |
S-H-B H=E""")

# Which of the many possible drawings of a route is in the game. Levels 1, 3 and 4 are drawn by hand in LevelMaps.cpp
DICE = {
    2: 202, 5: 207, 6: 0, 7: 0, 8: 204, 9: 1001, 10: 0, 11: 200, 12: 212, 13: 114, 14: 200, 15: 1,
    16: 606, 17: 202, 18: 1, 19: 200, 20: 200, 21: 0, 22: 407, 23: 200, 24: 1, 25: 201, 26: 373, 27: 0,
    28: 38, 29: 200, 30: 250, 31: 201, 32: 200, 33: 0, 34: 200, 35: 9, 36: 0, 37: 0, 38: 200, 39: 0,
    40: 201, 41: 204, 42: 3, 43: 2203, 44: 581, 45: 11, 46: 3, 47: 200, 48: 403, 49: 1200, 50: 401,
}
