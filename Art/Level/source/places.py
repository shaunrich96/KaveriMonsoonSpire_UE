"""The places of the game: their order, the nine gates, which story pieces stand where, and which levels are a place at another hour.

The rain was stolen and shut behind nine gates. Until the first gate she finds dry tanks and empty pots; behind it the stolen water is kept, in sealed vessels and chained clouds;
the last lands lie under the eclipse.
"""
import numpy as np

LEVELS = ['Temple', 'Bazaar', 'Jungle', 'Aqueduct', 'Grove', 'Library', 'Mine', 'Palace', 'Spire', 'Core',
          'Paddy', 'Harbour', 'GroveStorm', 'Mangrove', 'Tank', 'Saltpan', 'TempleStorm', 'Falls', 'AqueductNight', 'Reef',
          'Hills', 'Bamboo', 'JungleNight', 'Boulder', 'Ember', 'Gorge', 'MineEmber', 'Jasmine', 'HillsStorm', 'Banyan',
          'Weavers', 'BazaarNight', 'Carver', 'Fort', 'Festival', 'PalaceNight', 'Drums', 'TempleNight', 'LibraryDusk', 'Foundry',
          'PaddyEclipse', 'HarbourEclipse', 'JungleEclipse', 'TankEclipse', 'Puppet', 'Riverbed', 'PalaceEclipse', 'FallsEclipse', 'SpireEclipse', 'Crown']
GATES = (10, 15, 20, 25, 30, 35, 40, 45, 50)                               # the levels that end at one of the nine gates
BESIDE = ['Courtyard', 'SanctumSpring', 'SanctumFalls', 'SanctumMist', 'SanctumLamps', 'SanctumLast']      # places that are not one of the fifty levels: where she starts from, and the hidden ones
def number(place): return LEVELS.index(place) + 1 if place in LEVELS else 0
def opened(place): return sum(g < number(place) for g in GATES)            # how many gates she has opened before she comes here

INDOORS = {'Library', 'Mine', 'Spire', 'Core', 'MineEmber', 'Drums', 'LibraryDusk', 'Puppet', 'SpireEclipse', 'Crown', 'Carver', 'Banyan', 'Bamboo'}   # no open sky, or the Spire itself
STORIES = {
    'Temple': 'offering well carving', 'Bazaar': 'pots theft offering', 'Jungle': 'offering altar carving', 'Aqueduct': 'dry_vessel gates bones', 'Grove': 'well pots bones', 'Library': 'record theft gates', 'Mine': 'pots well altar', 'Palace': 'veena climb carving', 'Spire': 'gates altar offering', 'Core': 'altar dry_vessel theft',
    'Paddy': 'vessel cloud offering', 'Harbour': 'vessel gates cloud', 'GroveStorm': 'cloud vessel offering', 'Mangrove': 'vessel altar cloud', 'Tank': 'vessel carving gates', 'Saltpan': 'bones vessel pots', 'TempleStorm': 'cloud carving vessel', 'Falls': 'cloud vessel altar', 'AqueductNight': 'vessel gates cloud', 'Reef': 'bones vessel carving',
    'Hills': 'net offering cloud', 'Bamboo': 'net pots offering', 'JungleNight': 'offering altar net', 'Boulder': 'carving gates net', 'Ember': 'altar bones dry_vessel', 'Gorge': 'net cloud offering', 'MineEmber': 'altar pots dry_vessel', 'Jasmine': 'veena offering carving2', 'HillsStorm': 'net cloud vessel', 'Banyan': 'offering veena theft',
    'Weavers': 'theft pots gates', 'BazaarNight': 'pots offering altar', 'Carver': 'carving gates carving2', 'Fort': 'altar vessel gates', 'Festival': 'climb pots veena', 'PalaceNight': 'veena vessel carving', 'Drums': 'veena theft carving2', 'TempleNight': 'offering carving altar', 'LibraryDusk': 'record altar theft', 'Foundry': 'vessel altar pots',
    'PaddyEclipse': 'well dry_vessel bones', 'HarbourEclipse': 'bones altar dry_vessel', 'JungleEclipse': 'altar dry_vessel offering', 'TankEclipse': 'bones pots altar', 'Puppet': 'theft gates climb', 'Riverbed': 'bones well dry_vessel', 'PalaceEclipse': 'altar dry_vessel veena', 'FallsEclipse': 'altar bones dry_vessel', 'SpireEclipse': 'gates altar dry_vessel', 'Crown': 'altar vessel cloud'}


# ------------------------------------------------------------ another hour
def warm(c): return c[0] > 205 and c[1] > 130 and c[2] < 150 and c[0] - c[2] > 80      # flames and gold keep their light
def wither(c): r, g, b = c; return (g, (r + g) * .44, min(r, b) * .7) if g > r else c   # green and water turn to straw and mud
def ember(c): r, g, b = c; return (min(255, b * 1.1), g * .62, r * .66) if b > r else c   # blue rock turns red, and the crystals turn to fire
def same(c): return c

def tone(M, much=1., keep=.8):
    """Returns the change of colour of a mood; much: 1 for scenery, less for what she stands on"""
    grey, tint, add, first = M['grey'], np.array(M['tint']), np.array(M['add']), M.get('first', same)
    def f(c):
        o = np.array(c, float); v = np.array(first(c), float); n = (v * (1 - grey) + v.mean() * grey) * tint + add; k = much * (1 - keep if warm(c) else 1); return tuple(int(min(255, max(0, q))) for q in o * (1 - k) + n * k)
    return f

def mood(base, kind, sky_, grey, tint, add, **more): return dict(base=base, kind=kind, sky=sky_, grey=grey, tint=tint, add=add, **more)
MOODS = {
    'GroveStorm': mood('Grove', 'storm', '142c48 1c3c58 28506c 38687c 508088 709890 98b09c c0c8a8', .38, (.50, .68, .76), (8, 20, 34), bolt='4c8c9c b0e8e0 ffffff', rain='88b8b8'),
    'TempleStorm': mood('Temple', 'storm', '28284c 383864 4c5078 64708c 8090a0 a0acac c0c4b4 dcd8bc', .42, (.60, .68, .86), (8, 14, 30), bolt='7878b4 d0d0fc ffffff', rain='a8bccc'),
    'HillsStorm': mood('Hills', 'storm', '30204c 442c60 5c3c70 7c5480 a07088 c8948c e4b88c f4d898', .30, (.62, .60, .74), (18, 8, 34), bolt='a868c4 f0c0fc ffffff', rain='c0a0bc'),
    'AqueductNight': mood('Aqueduct', 'night', '0c1c4c 142c60 1c3c74 285088 38689c 5084ac 74a4bc a0c4cc', .35, (.42, .60, .82), (8, 14, 44)),
    'JungleNight': mood('Jungle', 'night', '04203c 082c44 0c3c50 144c58 1c6060 2c7868 48946c 74b474', .20, (.36, .56, .72), (4, 12, 34), lit='fireflies'),
    'BazaarNight': mood('Bazaar', 'night', '1c1048 28185c 382070 502c84 6c3c94 90509c b86ca0 dc94a0', .15, (.58, .46, .80), (10, 4, 36), lit='lamps'),
    'PalaceNight': mood('Palace', 'night', '08185c 0c2470 143488 20489c 3460ac 4c80bc 74a4c8 a8c8d0', .15, (.48, .52, .82), (6, 6, 40), lit='lamps'),
    'TempleNight': mood('Temple', 'night', '200c40 301454 441c64 602874 803878 a44c74 cc6c70 f09870', .20, (.70, .48, .66), (12, 2, 32), lit='lamps'),
    'MineEmber': mood('Mine', 'fire', '', .05, (.92, .86, .84), (6, 0, 6), first=ember, lit='fires'),
    'LibraryDusk': mood('Library', 'fire', '', .05, (.92, .54, .50), (16, 0, 10), lit='fires'),
    'PaddyEclipse': mood('Paddy', 'eclipse', '240c30 3c143c 5c2044 802c48 a4404c c45c4c e08050 f0a860', .22, (.72, .54, .56), (14, 0, 22), first=wither),
    'HarbourEclipse': mood('Harbour', 'eclipse', '0c1434 142040 203450 304c60 48686c 688474 98a080 c8bc8c', .55, (.52, .64, .66), (4, 8, 24)),
    'JungleEclipse': mood('Jungle', 'eclipse', '10062c 1c0c40 301454 4c1c68 702878 983880 c05084 e47c90', .55, (.62, .36, .74), (6, 0, 28)),
    'TankEclipse': mood('Tank', 'eclipse', '1c0c2c 30142c 4c1c2c 74282c 9c3c30 c45c34 e08844 f0b464', .30, (.74, .46, .44), (12, 0, 24), first=wither),
    'PalaceEclipse': mood('Palace', 'eclipse', '0c0424 180834 280c48 40145c 602070 883080 b44c84 dc7c88', .30, (.56, .38, .66), (10, 0, 30)),
    'FallsEclipse': mood('Falls', 'eclipse', '14102c 20183c 30284c 443c60 605878 807890 a89ca4 ccc0b4', .72, (.58, .52, .68), (10, 4, 26)),
    'SpireEclipse': mood('Spire', 'eclipse', '08041c 140830 240c44 3c1058 5c186c 882470 bc3c70 f06870', .35, (.66, .36, .52), (10, 0, 30)),
}

