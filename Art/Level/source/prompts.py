"""The words the paintings are asked for with, in Canva's image tool: python3 prompts.py [n] [ledger] prints the next n that are still missing, with the picture to give as reference.

A place needs far, mid and near, and shares its tiles with another place: six strips on one picture, tiles_<a>_<b>.jpg, the first three for a."""
import os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'painted')
REFERENCE = dict(far='MAHfCHWueq0', mid='MAHfCFR8uOA', near='MAHfCG4Xq-Y', tiles='MAHfCMoBt_o', lore='MAHfCKxoVKI')      # the temple's own, in Canva
FAR = 'Detailed 2D pixel-art game background in exactly the pixel-art style, pixel size and shading of the reference image, but a completely new scene: %s. Nothing close to the viewer, no people, no statues of gods, no text.'
MID = 'Pixel-art game layer in the same pixel-art style and the same layout as the reference image: one continuous horizontal strip across the full width, seen straight from the side, standing on the bottom edge, about two thirds of the height, with only flat solid magenta #FF00FF above it. Replace the temple by %s. A strip of %s along the bottom. Even all along, no people, no gods, no text, nothing pink or magenta in the scene.'
NEAR = 'Pixel-art game sprite sheet in the same pixel-art style and the same layout as the reference image: six separate objects in one row on flat solid magenta #FF00FF, wide empty gaps between them, all bases on the same line. New South Indian objects, left to right: 1 a very tall %s, reaching the top of the picture; 2 a big %s; 3 %s; 4 %s; 5 %s; 6 %s. No people, no gods, no text, nothing pink or magenta in the objects.'
TILES = 'Pixel-art game tile sheet in the same pixel-art style as the reference image, but with six horizontal strips one under the other instead of three, each across the full width, with clear gaps of flat solid magenta #FF00FF between them. First set of three: strip 1, a walkway of %s, its flat top face showing; strip 2, a taller wall of %s; strip 3, a thin platform of %s. Second set of three in quite different materials: strip 4, a walkway of %s, its flat top face showing; strip 5, a taller wall of %s; strip 6, a thin platform of %s. Straight side view, even all along, no text, nothing pink or magenta.'
LORE = 'Pixel-art game sprite sheet in the same pixel-art style, stone and shading as the reference image: four separate objects in one row on flat solid magenta #FF00FF, wide empty gaps between them, all bases on the same line. Left to right: 1 %s; 2 %s; 3 %s; 4 %s. No gods, no text, nothing pink or magenta.'
# far; mid, its ground; the six near things; floor, wall, ledge
P = {
 'Bazaar': ('a South Indian spice market town at golden sunset, orange and gold sky with big sunlit clouds over the upper two thirds, tiled roofs, cloth awnings, palms and one far gopuram along the lower third',
  'a row of South Indian market houses: ochre plaster walls, carved wooden porches, terracotta tiled roofs, shuttered windows, striped cloth awnings, sacks and baskets in the shade', 'packed earth and paving',
  ('carved wooden post with brass bands and a marigold garland', 'spice stall with a red and cream striped awning, brass scales and heaps of turmeric, chilli and pepper in baskets', 'a tall brass oil lamp', 'a pile of open jute sacks full of red, yellow and brown spices', 'a stack of terracotta jars and woven baskets', 'a wooden handcart with rolled cloth'),
  ('warm worn terracotta and sandstone paving with a red and cream kolam border on its front', 'old red-brown bricks with patches of ochre plaster', 'dark carved wood with a red and yellow cloth fringe and small brass bells')),
 'Jungle': ('a deep South Indian rain forest in soft green light, giant trees fading into mist, shafts of light and fine rain, pale green sky between the crowns',
  'a dense wall of jungle: banyan trunks with hanging roots, ferns, wild banana leaves and moss-covered carved stones half swallowed by roots', 'mossy ground with leaves and roots',
  ('banyan trunk with hanging aerial roots and a little crown', 'ruined mossy stone shrine gripped by strangler roots', 'a carved mossy guardian lion stone', 'a clump of big ferns', 'wild banana plants', 'mossy boulders with small orange mushrooms'),
  ('mossy flat stones with grass and small ferns along the edge', 'dark earth full of roots and buried carved stones', 'a thick mossy branch with hanging vines')),
 'Aqueduct': ('drowned South Indian ruins in a teal morning: an old stone aqueduct with waterfalls far away, lagoon, reeds, soft clouds over the upper two thirds',
  'the arches of a flooded old stone aqueduct with thin waterfalls, water lilies and reeds at its foot, small stepwell stairs', 'wet stone and shallow teal water',
  ('mossy stone aqueduct pillar with a carved capital', 'stepwell pavilion of grey stone with water pouring from a spout', 'a stone water spout shaped like a makara head with falling water', 'lotus plants with white flowers in a stone basin', 'tall reeds', 'broken carved column pieces with moss'),
  ('wet grey-green granite slabs with a carved wave border', 'grey-green granite blocks with moss and water stains', 'grey stone slab with dripping moss and small lilies')),
 'Grove': ('Kerala backwaters in late golden afternoon light: wide calm water, rows of coconut palms, far low huts, big warm clouds over the upper two thirds',
  'a coconut grove by the backwaters: palm trunks, thatched huts, low laterite walls, banana plants, a wooden boat pulled ashore', 'sandy mud with fallen palm leaves',
  ('coconut palm with a full crown and coconuts', 'thatched palm-leaf hut on a laterite base with a wooden door', 'fishing net on bamboo poles', 'a heap of coconuts and husks', 'banana plants', 'a small upturned wooden canoe'),
  ('sandy earth with short grass and shells along the edge', 'orange-red laterite blocks and sandy clay', 'lashed bamboo poles with a palm-leaf fringe')),
 'Library': ('a vast dim South Indian palace library hall: endless carved teak shelves and galleries fading into warm brown haze, hanging brass lamps, light falling through carved screens',
  'tall carved teak shelves full of palm-leaf manuscripts wrapped in red and yellow cloth, carved wooden pillars and arched gallery railings', 'polished dark wooden floor',
  ('carved teak pillar with a lotus capital', 'cabinet of carved wood full of palm-leaf manuscripts in red cloth', 'a brass reading lamp', 'a low writing desk with palm leaves and a stylus', 'a stack of wooden manuscript chests', 'a wooden ladder with a bundle of scrolls'),
  ('polished teak planks with a carved lotus border', 'dark carved wooden panels with small niches', 'a carved teak shelf with manuscript bundles hanging below')),
 'Mine': ('a huge dark spice mine cave under a hill: timber scaffolds, far lantern lights, blue-violet rock fading into the dark, seams of glowing orange crystal',
  'a rock face in a mine: timber props and beams, ore carts on rails, seams of orange and teal crystals, lanterns', 'gravel with wooden rail sleepers',
  ('timber mine prop with a beam bracket and a lantern', 'wooden winch tower with rope and an iron bucket', 'a cluster of orange crystals', 'an ore cart full of spice-coloured rock', 'crates and barrels', 'a pile of rocks with pickaxes'),
  ('hewn slate slabs with a timber edge and iron nails', 'dark blue-violet rock with orange crystal seams', 'heavy timber beam with iron bands and a hanging lantern')),
 'Palace': ('a South Indian royal garden palace at bright noon: white pillared halls with red tiled roofs, garden ponds and palms far away, clear blue sky with big white clouds over the upper two thirds',
  'a palace gallery: white pillars bound with gold, red tiled sloping roof, blue-painted back wall with mural borders, doors with brass studs', 'polished red oxide floor',
  ('white and gold palace pillar with a carved capital', 'royal swing bed of carved wood with brass chains and silk cushions', 'a tall brass lamp with a peacock on top', 'a brass urn with white lotus flowers', 'a potted jasmine tree', 'a carved ivory-white elephant statue with gold trappings'),
  ('polished red oxide stone with a white and gold border', 'white plaster with gold bands and carved lotus panels', 'white marble with a gold edge and a string of white flowers')),
 'Spire': ('high above a sea of clouds by night: deep blue and violet starry sky, moonlit clouds filling the lower third, far tips of pale stone towers',
  'pale moonlit stone terraces of a tower above the clouds: small stepped shrines, lamp pillars, carved balustrades, clouds drifting between them', 'pale stone paving',
  ('pale stone pillar of lamps with many small flames', 'pale stone shrine with a stepped roof and a blue light inside', 'a stone lantern', 'a carved balustrade piece with a lotus', 'a bronze bell in a stone frame', 'a swirl of white cloud over broken stone'),
  ('pale blue-grey carved stone with a lotus border', 'pale blue-violet stone blocks with carved bands', 'pale stone slab with small hanging bells and wisps of cloud')),
 'Core': ('the inside of a black eclipse: a burning golden ring in a dark red sky, black floating rocks with broken South Indian temple towers on them, stepped, in many carved tiers with a barrel roof, no round columns, nothing Greek, a sea of lava along the lower third',
  'black jagged rock with glowing lava cracks and broken dark temple pillars, chains hanging between them, lava falls', 'black basalt with glowing cracks',
  ('broken black stone pillar with glowing red cracks', 'ruined black temple gateway with fire glowing inside', 'an iron brazier with a high flame', 'black spiky rocks with lava cracks', 'a heap of broken black carved stones', 'a thick iron chain rising from a cracked stone'),
  ('black basalt slabs with a glowing red carved border', 'black basalt with glowing lava cracks', 'black stone slab with iron chains and embers below')),
 'Paddy': ('green rice terraces below blue hills on a bright morning after rain, mirrors of water, far palms, fresh blue sky with white clouds over the upper two thirds',
  'terraced rice fields: earth banks, rows of bright young rice in water, palms, a small tiled farm house, a wooden water lift', 'wet earth bank with grass',
  ('areca palm with a slim trunk', 'farm hut with a tiled roof and hay beside it', 'a scarecrow of straw and cloth', 'a thick bundle of ripe rice', 'a wooden plough', 'a clump of rice plants in a puddle'),
  ('grass on a wet earth bank with rice shoots', 'rich brown earth with roots and stones', 'bamboo planks tied with rope with rice sheaves hanging below')),
 'Harbour': ('an old South Indian pearl harbour on a bright day: turquoise sea, stitched wooden sailing ships with square sails far away, a lighthouse, white clouds over the upper two thirds',
  'a harbour quay: tiled warehouses, wooden cranes, masts and furled sails, stacked cargo, nets drying', 'worn wooden pier planks',
  ('ship mast with rope ladder and a furled cream sail', 'wooden harbour crane with a hanging cargo net', 'a brass ship lantern on a post', 'crates and barrels with rope', 'an open chest of pearls and shells', 'coils of rope and an iron anchor'),
  ('salt-worn wooden planks with rope edging', 'pale sea-worn stone blocks with shells and barnacles', 'ship planks hung with ropes and a fishing net')),
 'Mangrove': ('a mangrove swamp at low tide in dark green light, still water with reflections, trunks fading into green mist',
  'mangrove trees with high arched stilt roots, dense leaves, dark water between them, an old boat stuck in the roots', 'dark mud with small roots',
  ('mangrove tree on high arched roots', 'old wooden boat hung up in mangrove roots', 'a fish trap of woven cane on a pole', 'mangrove seedlings and roots', 'a clump of dark green reeds', 'a mossy stump with oysters'),
  ('woven mangrove roots and dark mud with moss', 'dark green-brown mud full of roots and shells', 'twisted roots tied together with hanging moss')),
 'Tank': ('a huge South Indian stepped temple tank at noon seen from inside: endless flights of small stone stairs going up, a strip of hot sky with clouds over the upper half',
  'flights of small stone steps of a temple tank in a zigzag pattern with little shrines and landings', 'stone steps by green water',
  ('stone pillar of a tank pavilion', 'small pavilion of sandstone that stands in the water', 'a stone post with a bronze water pot', 'brass bathing pots', 'lotus leaves with white flowers', 'a stone lion spout'),
  ('ochre sandstone steps with a carved edge', 'ochre sandstone in small stair patterns', 'ochre stone slab with carved lotus drops')),
 'Saltpan': ('salt flats at a pale rose and blue dusk: mirrors of water, white salt heaps, a far flock of birds, wide soft sky over the upper two thirds',
  'salt works: white heaps of salt, thatched open sheds, wooden sluices and low windmills', 'white salt crust',
  ('wooden windmill pump with cloth sails', 'thatched salt shed with white heaps under it', 'a wooden sluice gate', 'a cone of white salt', 'woven baskets full of salt', 'salt rakes and a wooden barrow'),
  ('white salt crust with blue shadows', 'layered white salt and grey clay', 'bleached planks with salt crystals hanging below')),
 'Falls': ('a giant waterfall in the Western Ghats: white water between blue-green cliffs, foam, a rainbow, mist, bright sky at the top',
  'wet dark rock ledges beside a waterfall: thin falls, ferns, moss, foam at the foot', 'wet black rock and foam',
  ('column of wet rock with a thin waterfall down its face', 'rock arch with ferns and falling water', 'a stone lamp post covered with moss', 'big wet ferns', 'round wet stones with foam', 'a fallen mossy trunk'),
  ('wet dark blue rock with bright moss', 'dark wet blue-grey rock with thin streams of water', 'wet rock ledge with ferns and dripping water')),
 'Reef': ('a sunken South Indian shore temple under a clear blue-green sea: shafts of light, far temple towers in blue haze, small fish',
  'sunken temple ruins overgrown with orange and yellow coral, sea weeds, fan corals and rising bubbles', 'rippled sand with shells',
  ('sunken temple pillar with corals', 'sunken stone shrine with corals and a blue glow', 'orange branching coral', 'tall green sea weed', 'a giant clam with a pearl', 'an old amphora with barnacles'),
  ('sea-worn carved stone with small corals', 'blue-green sea-worn stone blocks with barnacles', 'coral-covered stone slab with hanging weeds')),
 'Hills': ('cardamom hills in cool morning mist: rows of blue and lilac hills, tea terraces, tall silver trees, pale gold sky over the upper two thirds',
  'tea terraces: rounded rows of tea bushes, tall silver oak trees, a planter shed on stilts, misty', 'grass path with stones',
  ('slim silver oak tree', 'tea shed on wooden stilts with a tin and tile roof', 'cardamom plants', 'round tea bushes', 'a basket of tea leaves', 'a milestone with wild flowers'),
  ('short grass on red earth', 'red-brown hill earth with stones and roots', 'wooden planks with tea leaves and moss')),
 'Bamboo': ('a tall bamboo forest with green-gold light between countless stems fading into mist',
  'a bamboo grove: thick green stems, woven bamboo fences, a stone spring with a bamboo spout', 'ground of dry bamboo leaves',
  ('clump of thick green bamboo stems with leaves', 'bamboo gatehouse with a thatched roof', 'a bamboo water spout over a stone basin', 'a woven fence panel', 'young bamboo shoots', 'a stack of cut bamboo'),
  ('flat bamboo slats with moss and dry leaves', 'dark earth with bamboo roots', 'tied green bamboo poles with hanging leaves')),
 'Boulder': ('a ruined granite kingdom at sunset like Hampi: hills of round giant boulders, far pillared halls, orange and violet sky with clouds over the upper two thirds',
  'round granite boulders stacked on each other with a pillared stone hall between them', 'pale granite ground',
  ('monolithic granite pillar with a carved horse', 'pillared granite pavilion with a flat roof', 'two balancing boulders', 'a stone chariot wheel', 'dry thorn bushes', 'a broken carved lintel'),
  ('pale rose-grey granite slabs', 'rounded pale granite boulders packed together', 'granite beam with carved drops')),
 'Ember': ('a burned forest at dusk that still glows: black trunks, orange embers and smoke, dark red sky',
  'burned black trees with glowing cracks, ash heaps, low flames, a stone wall that still stands', 'grey ash with embers',
  ('burned black tree trunk with glowing cracks', 'small soot-black stone shrine still standing among embers', 'a burning stump', 'heaps of ash with embers', 'burned bushes', 'a fallen glowing log'),
  ('ash-covered dark stone with glowing cracks', 'charred earth with glowing roots', 'charred log with embers below')),
 'Gorge': ('a windy gorge of banded red and orange cliffs, clouds blown into thin streaks, far rope bridges, turquoise sky over the upper half',
  'banded red cliffs with rock-cut doorways, long wind-torn prayer flags and rope bridges', 'red rock',
  ('wind-carved red rock column with a long yellow flag', 'rock-cut cave shrine front in red stone', 'a pole with long blue and yellow flags', 'wind-bent grass', 'red stones', 'a wind chime of brass in a wooden frame'),
  ('banded red sandstone', 'layers of red, orange and cream rock', 'rope bridge planks with small flags below')),
 'Jasmine': ('a South Indian night garden: deep blue and teal sky with stars, far garden pavilions, small lamps, dark trees',
  'jasmine trellises full of small white flowers, garden walls, ponds, small oil lamps, dark leaves', 'garden path of blue-grey stone',
  ('wooden trellis post wrapped in white jasmine', 'garden pavilion of pale stone with jasmine on its roof', 'a stone garden lamp', 'a jasmine bush full of white flowers', 'a small lotus pond in a stone rim', 'a basket of white flowers'),
  ('blue-grey garden stone with small white flowers', 'dark blue-green brick with creepers', 'wooden trellis beam with hanging jasmine garlands')),
 'Banyan': ('inside a gigantic banyan tree: halls of golden-brown roots and branches fading into amber light, thousands of leaves',
  'walls of thick twisting golden banyan roots with small bells and coloured cloth strips tied to them, oil lamps between', 'roots covered with fallen leaves',
  ('column of twisted golden banyan roots', 'hollow in the roots with a glowing lamp and offerings', 'brass bells hung on a root', 'a rope swing on a root arch', 'heaps of golden leaves', 'a stone bench overgrown by roots'),
  ('thick flat roots with leaves', 'woven golden-brown roots', 'a thick root with small bells and cloth strips')),
 'Weavers': ('a silk weavers town in morning light: tiled roofs, long coloured cloths drying on poles in the wind, pale blue sky with clouds over the upper two thirds',
  'a weavers lane: tiled porches with wooden looms, long blue, green and yellow silk cloths hung to dry, vats of dye', 'swept earth with paving',
  ('wooden pole with long blue and gold silk cloths', 'wooden handloom under a tiled porch with blue silk', 'a spinning wheel', 'clay vats of blue and yellow dye', 'bundles of coloured thread', 'folded silk in a stack'),
  ('pale lime-washed stone with a blue woven pattern border', 'lime-washed brick with blue plaster', 'wooden beam with blue and gold silk fringe')),
 'Carver': ('a giant stone carvers hall: half-finished pillars and stone elephants fading into dusty golden light',
  'half-carved granite pillars, bamboo scaffolds, stone elephants and unfinished panels with dancers', 'stone dust and chips',
  ('half-finished granite pillar with bamboo scaffold', 'half-carved stone elephant', 'a carved panel of a dancer', 'chisels and hammers on a block', 'a heap of stone chips', 'a stone lotus on a wooden sledge'),
  ('pale chiselled granite with a half-carved border', 'pale granite blocks with chisel marks and carved bands', 'bamboo scaffold planks with ropes')),
 'Fort': ('a granite hill fort in dry yellow light: far walls climbing over hills, watch towers, big dusty clouds over the upper two thirds',
  'thick sloping granite fort walls with rounded square battlements, round towers, red banners and war drums', 'dusty paving',
  ('fort watch pole with a long red banner', 'round granite watch tower with a wooden door', 'a bronze cannon on wheels', 'a war drum on a stand', 'a rack of spears and round shields', 'stacked granite balls'),
  ('large grey granite slabs with an iron edge', 'huge grey granite blocks', 'iron-bound timber with red cloth')),
 'Festival': ('a South Indian festival evening: warm blue dusk, far temple tower strung with lights, sparks and big soft clouds over the upper two thirds',
  'a chariot street: houses with banana plants at the doors, marigold garlands, bright cloth canopies, strings of lamps, wheels of a temple car', 'ground with white kolam drawings',
  ('festival pole with marigold garlands and a cloth parasol', 'wooden temple chariot with carved wheels and red and yellow cloth top', 'a banana plant tied to a post', 'a tray of fruit and flowers', 'two festival drums', 'a cluster of oil lamps'),
  ('red-brown paving with a white kolam border', 'red and white striped temple wall', 'painted wood with marigold garlands and mango leaves')),
 'Drums': ('a gigantic dark hall of drums: huge round red and gold drums hung in rows fading into deep red darkness, beams of golden light',
  'huge round drums with cream skins in red and gold frames between dark carved pillars, ropes and tassels', 'polished dark red stone',
  ('dark carved pillar with gold bands and red tassels', 'giant drum on a carved golden stand', 'a tall double-headed drum', 'a bronze gong in a frame', 'a stack of small drums', 'crossed drumsticks on a red cushion'),
  ('dark red polished stone with a gold border', 'dark red wood panels with gold studs', 'dark lacquered wood with golden tassels')),
 'Foundry': ('a huge bell foundry cave: rivers of molten bronze, furnaces, giant hanging bells fading into orange smoke',
  'brick furnaces with fire inside, giant bronze bells on chains, channels of molten bronze, clay moulds', 'soot-black bricks',
  ('brick chimney with iron bands and a fire door', 'giant bronze bell on a timber frame', 'a crucible pouring molten bronze', 'clay bell moulds', 'an anvil with hammers', 'a heap of small bronze bells'),
  ('iron plates with rivets on soot-black brick', 'soot-black and red brick with glowing joints', 'iron beam with chains and small bells')),
 'Puppet': ('a gigantic lit shadow-theatre cloth: warm amber glowing screen with cut-leather shadow shapes of palms, hills, clouds and towers',
  'a shadow puppet stage: red curtains, wooden frames, cut-leather patterned screens of trees and ships, rows of oil lamps', 'dark wooden stage boards',
  ('red stage curtain tied to a carved pole', 'leather puppet screen in a carved frame showing a patterned tree', 'a row of oil lamps on a stand', 'a leather puppet of a deer on sticks', 'a rolled-up curtain with ropes', 'a wooden puppet chest'),
  ('dark stage boards with a painted gold border', 'dark red wood with cut-leather patterns glowing amber', 'wooden batten with a red curtain fringe')),
 'Riverbed': ('the dry bed of a great river under a dim brown and violet sky: cracked mud to the horizon, far bathing steps and temple towers in dust',
  'dry river banks: stone bathing steps, stranded wooden boats on their sides, dead reeds, cracked mud', 'cracked mud',
  ('leaning wooden ferry post with torn cloth', 'stranded wooden river boat on its side', 'broken bathing steps with a pillar', 'dead reeds', 'fish bones and shells', 'cracked empty pots'),
  ('cracked pale mud plates', 'layers of dry grey-brown mud with pebbles', 'boat planks with dry weeds hanging')),
 'Crown': ('the crown of the world right under a black sun with a thin golden ring: dark violet sky with stars, black and gold tower tips over a sea of dark clouds in the lower third',
  'black stone and gold terraces: carved black pillars with gold bands, golden lotus finials, balustrades, thin blue light', 'polished black stone with gold lines',
  ('black stone pillar with gold carving', 'black and gold gateway with blue rain light inside', 'a golden lamp with a blue flame', 'a golden lotus on a black base', 'a black urn bound with gold chains', 'a broken golden ring on a black block'),
  ('polished black stone with a gold lotus border', 'black stone blocks with fine gold inlay', 'black stone slab with a gold edge and small gold bells')),
 'Sanctum': ('a hidden rocky glen where soft rain falls: teal cliffs with many thin waterfalls, ferns, pale misty light above',
  'rock walls with thin waterfalls, ferns and moss, small stone shrines between them, a pool with lotus leaves', 'wet stone at a pool',
  ('column of mossy rock with a waterfall', 'small stone shrine with a blue light in a lotus pool', 'a stone lamp', 'big ferns', 'lotus leaves with white flowers', 'mossy rocks'),
  ('smooth wet teal stone with moss and a lotus border', 'teal rock blocks with moss', 'stone slab with hanging ferns and drops of water')),
}
DEEP = ('old dark blue slate with small ferns', 'dark blue slate with thin streams of water', 'a mossy log with hanging roots')      # the other floor of the Sanctums
COURTYARD = ('neem tree with a wide crown', 'dance stage: open pillared hall with carved steps, a tiled roof and marigold garlands', 'a tulsi stand with a small lamp', 'a mridangam drum on a red cushion', 'brass water pots', 'a wooden swing on ropes')
LORES = {'lore1': ('a carved stone wall panel in a frame: a dark giant shadow pulls rain clouds from the sky with ropes', 'a carved stone wall panel in a frame: a tower with nine gates one above the other, clouds at its top', 'a carved stone wall panel in a frame: a small dancing woman with long hair climbs a stair towards the sun', 'a wooden rack of palm-leaf manuscripts tied with red thread, a small clay jar beside it'),
 'lore2': ('a great sealed bronze urn on a stone base, bound with chains, blue water glowing through its seams', 'the same great bronze urn cracked and empty, its chains broken', 'a small dark blue storm cloud held down by golden chains between two stone posts, rain falling from it', 'a big net on two wooden poles with small white clouds caught in it'),
 'lore3': ('a low black stone altar with a red sun disc and dry thorns', 'a South Indian veena leaning on a carved wooden stand with a cushion', 'a long row of empty terracotta water pots, some broken', 'the dry bones of a buffalo half sunk in sand'),
 'gate': ('a huge stone temple gateway shut with two red doors with gold studs, crossed golden chains and a round golden seal', 'the same stone gateway standing open, blue rain light inside, broken golden chains on the ground')}

def wanted():
    """Every painting: (file, kind, words), in the order of the levels"""
    names = list(P)
    for i, n in enumerate(names):
        far, mid, ground, near, _ = P[n]; f = n.lower()
        yield f + '/near', 'near', NEAR % near
        yield f + '/mid', 'mid', MID % (mid, ground)
        if i % 2 == 0: two = names[i + 1] if i + 1 < len(names) else 'Deep'; yield 'tiles/' + (n + '_' + two).lower(), 'tiles', TILES % (P[n][4] + (P[two][4] if two in P else DEEP))
        yield f + '/far', 'far', FAR % far
        if n == 'Jungle':
            for k, v in LORES.items(): yield 'lore/' + k, 'lore', (LORE % v) if len(v) == 4 else (LORE.replace('four', 'two') .replace('; 3 %s; 4 %s', '') % v)
    yield 'courtyard/near', 'near', NEAR % COURTYARD
if __name__ == '__main__':
    asked = open(sys.argv[2]).read().split() if len(sys.argv) > 2 else []      # a file that lists what is painted but not saved here yet
    left = [w for w in wanted() if w[0] not in asked and not os.path.exists(os.path.join(HERE, w[0] + '.jpg'))]; left.sort(key=lambda w: dict(tiles=1, mid=2).get(w[1], 0)); print(len(left), 'missing')      # what paint_place can make from other paintings comes last
    for f, k, t in left[:int(sys.argv[1]) if len(sys.argv) > 1 else 3]: print('\n%s   reference %s\n%s' % (f, REFERENCE[k], t))
