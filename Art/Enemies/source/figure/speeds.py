"""How many frames a second each walk needs so that the feet don't slide at 200 units a second. Writes parts/walkfps.json"""

import json, os
import numpy as np
import beastmoves as BM, cast, moves as M

SPEED = 200.0  # DrawnMoveSpeed in EnemyAI.h must match
o = {}
for n, st in M.STYLE.items():
    if st.get('coil'):
        o[n] = 26.0
        continue
    if 'gait' not in st:
        continue
    F = cast.fig(n)
    N = st['gait'][0]
    out = M.steps(n, N)[0]
    P = {S: [] for S in 'NF'}
    toe, heel = F.lg['toe'] - F.lg['ankle'], F.lg['heel'] - F.lg['ankle']
    for p, q in out:
        for S in 'NF':
            _, E = F.leg(None, '', 0j, ang=q[S][:2], foot=q[S][2])
            u = np.exp(-1j * np.radians(q[S][2]))
            P[S].append((E.real, max((toe * u).imag, (heel * u).imag) + E.imag))
    d = []
    for i in range(N):
        S = max('NF', key=lambda s: P[s][i][1] + P[s][(i + 1) % N][1])
        d.append(P[S][i][0] - P[S][(i + 1) % N][0])
    d = np.sort(d)[N // 5 : -(N // 5)]
    g = float(np.mean(d)) * N * 0.6
    if n in ('jala', 'kutti', 'imp'):
        x = [p[0] for p in P['N']]
        g = (max(x) - min(x)) / 0.62 * 0.6  # big feet on short legs: from the length of the step
    o[n] = round(SPEED * N / g, 1)
    print(n, round(g), o[n])
for n in ('yali', 'mahayali', 'nakra', 'makara'):
    N = BM.KIND[n]['walk'][0]
    g = BM.speed(n)
    o[n] = round(SPEED * N / g, 1)
    print(n, round(g), o[n])
json.dump(o, open(os.path.dirname(os.path.abspath(__file__)) + '/parts/walkfps.json', 'w'))
