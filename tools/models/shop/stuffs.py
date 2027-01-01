"""What things are made of. Each stuff is one material in the finished file.

pic    the picture set in the textures folder (pic_c colour, pic_n bumps, pic_o hollows, roughness and metal)
tile   metres across one repeat of the picture
gain   how much to lift a tint, because a picture is never pure white
rough  multiplies the picture's roughness; metal likewise
dirt   how readily it takes shade and grime, 0 to 1
glow   its light: a colour, or "tint" for the colour of its corners; lights says whether it also lights what is round it after dark
alpha  None, "MASK" for cut-outs, "BLEND" for see-through
A stuff whose name starts with "atlas" has its pictures laid out by hand, so its uv runs 0 to 1 and is left alone.
"""
import sys


def stuff(pic=None, tile=1., gain=1.25, rough=1., metal=0., dirt=1., alpha=None, two=False, glow=None, bump=1., lights=True):
    return dict(pic=pic, tile=tile, gain=gain, rough=rough, metal=metal, dirt=dirt, alpha=alpha, two=two, glow=glow, bump=bump, lights=lights)


STUFFS = {
    # timber: the grain runs along u
    "paint": stuff("wood_paint", 1.3),                        # painted boards, tinted
    "gloss": stuff("wood_paint", 1.3, rough=.55, bump=.5),    # doors and trim painted with care
    "bare": stuff("wood_bare", 1.3, gain=1.1),                # boards gone silver in the sun
    "dock": stuff("wood_dock", 1.1, gain=1.1),                # rough grey dock timber
    "dark": stuff("wood_dark", 1.2, gain=1.1),                # stained or creosoted timber
    "varnish": stuff("wood_dark", 1.2, gain=1.1, rough=.45),  # oiled hardwood
    "teak": stuff("teak", .8, gain=1.1, rough=.9),            # a yacht's deck, the strips running along u
    "ply": stuff("plywood", 1.2, gain=1.1),                   # plywood stained brown by years
    "freshply": stuff("ply_fresh", 1.2, gain=1.1),            # straight from the yard: storm boards, a new wing, crates
    "palmbark": stuff("bark_palm", .85),                      # a palm's trunk, the scars of its leaves across u: '#c6beb0', a royal palm '#dcd8ce'
    "bark": stuff("bark_tree", 1.2),                          # smooth bark that flakes, along u: grey '#b9ada0', gumbo limbo '#c9a083', dark '#7d7064'
    # walls
    "stucco": stuff("stucco", 2.),
    "smooth": stuff("plaster", 2.5, bump=.6),                 # smooth render, ceilings
    "block": stuff("block_paint", 1.6),                       # painted concrete block
    "cinder": stuff("block_bare", 1.6, gain=1.1),             # bare concrete block
    "brick": stuff("brick", 1.6, gain=1.1),
    "oldbrick": stuff("brick_old", 1.8, gain=1.1),
    "redbrick": stuff("brick_red", 1.6, gain=1.1),            # pressed brick, orange red, with pale mortar
    "tanbrick": stuff("brick_tan", 1.45, gain=1.1),           # the same in tan
    "whitebrick": stuff("brick_paint", 1.6),                  # painted brick, tinted
    "concrete": stuff("concrete", 2.5),
    "cement": stuff("concrete_old", 2., gain=1.1),            # weathered concrete, natural colour
    "form": stuff("concrete_form", 3., gain=1.1),             # board-marked concrete
    "coral": stuff("coral_wall", 2., gain=1.1),               # fort walls of coral rag
    "ashlar": stuff("ashlar", 1.8, gain=1.1),                 # squared blocks
    "rubble": stuff("rubble", 2., gain=1.1),
    "stone": stuff("stone", 1.5),                             # cut keystone, tinted
    "marble": stuff("marble", 1.6, rough=.5, bump=.3),
    "travertine": stuff("travertine", 2.4, gain=1.1, rough=.85),      # slabs of 1.2 by .6 m, on walls and floors
    # roofs and metal
    "seam": stuff("metal_paint", 2., rough=.8),               # painted metal sheet, tinted
    "steel": stuff("metal_paint", 1., rough=.75),             # painted metalwork, tinted
    "zinc": stuff("zinc", 1.6, gain=1.1, metal=1.),           # galvanised sheet
    "iron": stuff("metal_paint", 1., rough=.7),
    "foil": stuff("foil", 1.1, gain=1.1, metal=1.),           # crinkled foil: lagging round pipes, the walls of a grow room, a rescue blanket if tinted gold
    "rust": stuff("rust", 1.2, gain=1.1),
    "tread": stuff("tread", 1., rough=.9),                    # raised-pattern steel plate, tinted
    "chrome": stuff("metal_paint", 1., gain=1.1, rough=.25, metal=1., bump=.2),
    "brass": stuff("metal_paint", 1., gain=1.1, rough=.45, metal=1., bump=.3),
    "claytile": stuff("roof_tile", 2.4, gain=1.1),            # barrel tile, laid on a wave made to fit it
    "shingle": stuff("shingle", 2., gain=1.1),
    "thatch": stuff("thatch", 1.6, gain=1.1, two=True),                  # one looks up between its courses
    "tar": stuff("tar", 2.5, gain=1.1),
    "membrane": stuff("membrane", 3.),                        # the welded white skin of a modern flat roof, tinted
    # floors
    "terracotta": stuff("floor_terracotta", 1.6, gain=1.1, rough=.8),
    "saltillo": stuff("saltillo", 2.7, gain=1.1, rough=.8),   # hand-made clay tiles, 30 cm, every one its own shade
    "checker": stuff("floor_checker", 1.6, gain=1.1, rough=.6),
    "paving": stuff("paving", 2., gain=1.1),
    "terrazzo": stuff("terrazzo", 1.8, gain=1.1, metal=1.),   # polished, with brass strips .9 m apart
    "brickfloor": stuff("brick_floor", 2., gain=1.1),
    "tiles": stuff("tiles", 1.4, rough=.6),                   # small square glazed tiles, tinted
    "pooltiles": stuff("pooltiles", 1.2, gain=1.1, rough=.5),
    "azulejo": stuff("azulejo", 1.2, gain=1., rough=.45),     # blue and white painted tiles, 15 cm
    "azulejoband": stuff("azulejo_band", 1.2, gain=1., rough=.45),
    "gravel": stuff("gravel", 1.6, gain=1.1),
    "grit": stuff("grit", 1.5),                               # small even gravel, tinted: crushed shell, white marl, grey chippings
    "sand": stuff("sand", 2.5, gain=1.1),
    "soil": stuff("soil", 1.5, gain=1.1),
    "lawn": stuff("lawn", 2., gain=1.1),
    "mown": stuff("turf", .9, bump=.6),                       # grass cut short, tinted: a putting green '#9cc25c', a fort's lawn '#8a9a50', plastic grass '#5fa858'
    # soft things
    "canvas": stuff("canvas", .5, two=True),
    "stripes": stuff("stripes", .8, gain=1.1, two=True),
    "wicker": stuff("wicker", .5, gain=1.1),
    "rope": stuff("rope", .35, gain=1.1),
    "rubber": stuff("rubber", .8, gain=1.1, dirt=.5),
    "plastic": stuff("plastic", .8, rough=.6),
    "milky": stuff(None, gain=1., rough=.5, dirt=.7, alpha="BLEND", two=True),      # fibreglass sheet that lets light through: fade=.7, and a pale tint
    "leaves": stuff("hedge", 1.2, gain=1.1, dirt=.5),
    # glass and light
    "glass": stuff(None, gain=1., rough=.05, dirt=0., alpha="BLEND"),
    "water": stuff("ripple", 3., gain=1.2, rough=.1, dirt=0., alpha="BLEND"),  # tint it; what lies under it shows through
    "lamp": stuff(None, gain=1., rough=.4, dirt=0., glow=(1., .82, .55)),
    "neon": stuff(None, gain=1., rough=.4, dirt=0., glow="tint"),
    "led": stuff(None, gain=1., rough=.4, dirt=0., glow="tint", lights=False),      # screens, digits and pilot lights: they shine themselves and light nothing else
    # thin layers laid over the rest
    "chips": stuff("chips", 1.3, gain=1.1, alpha="MASK"),     # paint gone from timber
    "spall": stuff("spall_block", 1.9, gain=1.1, alpha="MASK"),     # render fallen off, down to block
    "wallpaint": stuff("wallpaint", 2., alpha="MASK"),        # old paint on render, flaking: fade says how much is left
    "spallbrick": stuff("spall_brick", 1.9, gain=1.1, alpha="MASK"),     # the same on an older house
    "spallraw": stuff("spall_raw", 1.9, gain=1.1, alpha="MASK"),     # skin gone from a concrete wall or floor
    "rustspots": stuff("rustspots", 1.4, gain=1.1, alpha="MASK"),
    "atlas_grime": stuff("grime", 1., gain=1., dirt=0., alpha="BLEND"),  # streaks, splashes, soot
    "mesh": stuff("chainlink", .8, gain=1.1, alpha="MASK", two=True),
    "gabion": stuff("gabion", .8, gain=1.1, alpha="MASK", two=True),
    "net": stuff("net", 1., gain=1.1, alpha="MASK", two=True),
    "screen": stuff("screen", .1, gain=1., dirt=0., alpha="BLEND", two=True),
    # hand-laid pictures
    "atlas_rooms": stuff("rooms", 1., gain=1., rough=1., dirt=0.),        # window panes with a room behind
    "atlas_halls": stuff("halls", 1., gain=1., rough=1., dirt=0.),        # and with a wide one
    "atlas_props": stuff("props", 1., gain=1.1, metal=1., two=True),       # the shared props
    "atlas_signs": stuff("signs", 1., gain=1.),
    "atlas_leaves": stuff("foliage", 1., gain=1., dirt=.4, alpha="MASK", two=True),
}


GRAIN = ("wood", "teak", "ply")          # pictures with a grain that runs along u


def add(name, *pic, **how):
    """A part's own stuff, added by the file that needs it: add("moss", "moss", 1.2, gain=1.1). Two files may add the same one, but not two that differ."""
    new = stuff(*pic, **how)
    if STUFFS.get(name, new) != new:
        print(f"the stuff {name} is added twice, and differently: what it looks like depends on who comes last", file=sys.stderr)
    STUFFS[name] = new


def look(name):
    """A stuff by name. Scanned props bring their own: 'atlas_scan_x' uses the pictures scan_x."""
    if name in STUFFS:
        return STUFFS[name]
    if name.startswith("atlas_"):
        return stuff(name[6:], 1., gain=1.)
    raise KeyError(f"no stuff called {name}")
