"""Four-legged beasts: bodies and legs that are drawn anew for every frame."""
import numpy as np
import beast_parts as bp
import build_enemies as be
from build_enemies import TAU, about, ease
from scales import ramp, tube, is_gold

def bent(hip, foot, l1, l2, way):
    """Where the knee goes. way: +1 bends it to the right, -1 to the left."""
    h, f = np.array(hip, float), np.array(foot, float); v = f - h; d = min(max(np.hypot(*v), abs(l1 - l2) + 1), (l1 + l2) * .995); v = v / max(np.hypot(*v), 1e-6); a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); e = np.sqrt(max(l1 * l1 - a * a, 0)); n = np.array([-v[1], v[0]]); n = n if n[0] * way > 0 else -n
    return h + v * a + n * e
def limbs(hip, foot, radii, cols, size, way, paw, shade=0., tilt=0., reach=(1.1, 1.05), ink=1., band=True):
    """A leg from hip to foot with its paw, and a gold band at the ankle."""
    h, f = np.array(hip, float), np.array(foot, float); d = np.hypot(*(f - h)); long = max(d, 1.); l1, l2 = LEN = reach[0], reach[1]; k = bent(h, f, l1, l2, way); r0, r1, r2 = radii
    pts = [(*(h + (k - h) * -.62), r0 * .12), (*(h + (k - h) * -.5), r0 * .55), (*(h + (k - h) * -.28), r0 * .88), (*h, r0), (*(h + (k - h) * .55), (r0 + r1) * .52), (*k, r1), (*(k + (f - k) * .5), r2 * 1.12), (*f, r2)]
    out = [tube(pts, cols, size, side=0, shade=shade, ink=ink, step=1.7)]; q = bp.placed(paw, 1, f, tilt); out.append((q.p, q.c * (1 - shade * 1.6), q.a))
    if band: u = (f - k) / np.hypot(*(f - k)); out.append(tube([(*(f - u * r2 * 1.5), r2 * 1.22), (*(f - u * r2 * .55), r2 * 1.26)], bp.GOLD, r2 * .5, side=0, shade=shade, ink=ink * .8, step=1.5))
    return out

class Yali:
    """The lion of the temple pillars. Drawn about 900 wide, with its feet at y 800."""
    HIDE = [(48, 18, 12), (116, 52, 22), (186, 104, 40), (232, 164, 78), (255, 226, 156)]; MANE = [(48, 6, 14), (124, 20, 24), (204, 58, 30), (246, 138, 50), (255, 222, 130)]; CLOTH = [(10, 26, 52), (18, 64, 104), (40, 120, 158), (120, 196, 206)]; TRUNK = False
    def beast(self):
        import importlib; keep = be.ENLARGE, be.SPRITE_SCALE; bb = importlib.import_module('build_bosses'); be.ENLARGE, be.SPRITE_SCALE = keep; h = bb.Yaksha().l['head']; c, p = h.c, h.p; l = c.mean(1) / 172; gold = is_gold(c); s = 1.72
        keep_ = (np.abs(p - (344, 228)) < (32, 22)).all(1) & (c.mean(1) > 120) | sum(((p - e) ** 2).sum(1) < 100 for e in bb.Yaksha.EYES).astype(bool)
        hair = ((p[:, 0] > 404) | (p[:, 1] < 140) | (p[:, 0] < 312) & (p[:, 1] < 238)) & ~gold; new = ramp(l * 1.1, self.HIDE); new[hair] = ramp(l[hair] * 1.7 + .08, self.MANE); new[keep_] = c[keep_]; new[gold] = np.clip(c[gold] * (1.12, 1.04, .86), 0, 255)
        self.face = be.Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); self.face.p = (p - (400, 235)) * s; self.face.c = new; self.face.a = h.a * s * s; self.paw = bp.paw(self.HIDE); self.curls = bp.mane(self.MANE, be.Spirit())
    def quad(self, t=0., x=0., y=0., pitch=0., nod=0., tail=0., feet=((0, 0),) * 4, jaw=0.):
        """feet: how far each paw is from its rest place: far front, far back, near front, near back."""
        c = np.array([470, 480.]); m = about(pitch, c, c + (x, y)); at = lambda a, b: m(np.array([[a, b]], float))[0]; breath = 4 * np.sin(t); out = []; H = self.HIDE
        w = lambda k, a: a * np.sin(t - k); q = [(700, 420, 40), (800, 380 + tail * .3, 30), (880 + w(1, 14), 280 + tail * .7, 25), (860 + w(1.5, 22), 170 + tail, 22), (780 + w(2, 30), 130 + tail, 20)]; tl = [(*at(a, b), r) for a, b, r in q]; out.append(tube(tl, H, 16, side=0, step=1.7))
        e = np.array(tl[-1][:2]); h = self.curls; hp = bp.flowing if hasattr(bp, 'flowing') else None; v = h.p.copy(); v[:, 1] += 16 * np.sin(v[:, 0] / 70 - t); out.append((about(200 + w(2.4, 14), (0, 0))(v) * .42 + e, h.c, h.a))
        def leg(hx, hy, rest, off, way, r, shade): return limbs(at(hx, hy), (rest + x + off[0], 760 + off[1]), r, H, 17, way, self.paw, shade, tilt=off[2] if len(off) > 2 else 0, reach=(150, 140) if way > 0 else (170, 165))
        out += leg(330, 500, 300, feet[0], 1, (78, 48, 36), .15) + leg(690, 480, 700, feet[1], -1, (92, 52, 36), .15)
        body = [(*at(830, 450), 16), (*at(800, 440), 78), (*at(720, 432), 118), (*at(600, 440), 120 + breath), (*at(460, 440), 128 + breath), (*at(340, 410), 142), (*at(260, 350), 120), (*at(220, 280), 90)]; out.append(tube(body, H, 18, side=-1, step=1.7))
        cl = [(*at(560, 330), 14), (*at(585, 440), 20), (*at(570, 548), 14)]; sad = tube([(*at(610, 318), 74), (*at(622, 400), 86), (*at(616, 486), 70)], self.CLOTH, 22, side=0, step=1.7); out.append(sad)
        for dx in (-78, 82): out.append(tube([(*at(612 + dx * .94, 330), 9), (*at(622 + dx, 410), 11), (*at(616 + dx * .86, 492), 9)], bp.GOLD, 13, side=0, step=1.5, ink=.7))
        out.append(tube([(*at(540, 500), 10), (*at(616, 556), 14), (*at(694, 496), 10)], bp.GOLD, 14, side=0, step=1.5, ink=.7))
        out += leg(380, 510, 360, feet[2], 1, (88, 52, 38), 0) + leg(724, 480, 760, feet[3], -1, (100, 56, 38), 0)
        neck = at(250, 300); f = about(pitch * .5 + nod, (0, 0)); lay = lambda turn, size, a: f(about(turn, (0, 0))(v) * size + a) + neck
        for turn, size, a, k in ((66, .78, (60, -40), .7), (40, .84, (50, -90), .8), (92, .7, (10, 10), .9), (14, .8, (40, -130), .9), (70, .6, (40, 0), 1.05)): out.append((lay(turn, size, a), h.c * k, h.a))
        out.append((f(self.face.p) + neck + (0, -30), self.face.c, self.face.a))
        if self.TRUNK:
            g = lambda a, b: f(np.array([[a, b]], float))[0] + neck + (0, -30); curl = jaw; T = [(*g(-66, -30), 6), (*g(-76, -22), 30), (*g(-104, 0), 40), (*g(-150, 34), 38), (*g(-190, 100), 33), (*g(-200 - curl * .3, 180 - curl), 27), (*g(-240 - curl * .5, 230 - curl * 1.8), 21), (*g(-290 - curl * .3, 210 - curl * 2.4), 16), (*g(-290, 170 - curl * 2.6), 11)]
            out.append(tube([(*g(-70, 60), 17), (*g(-130, 92), 14), (*g(-184, 60), 5)], bp.BONE, 30, side=0, step=1.5, ink=.8)); out.append(tube(T, H, 16, side=1, step=1.6))
        return out
