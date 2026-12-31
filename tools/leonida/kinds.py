#!/usr/bin/env python3
"""What each name on the map stands for, judged by the words in it."""
import re

AREA = re.compile(r"^(ky|vk|ap|lo|ma|nb|ds|ss|sb|bk|dn|tw\d+|fh|tr|id|sn|vi|nm|po|fi|sea|prefab|ex|am)(_|\d)")          # the game's own districts, and its kits of parts
TERRAIN = re.compile(r"^[ns]\d+_[ew]\d+")


def words(text):
    """Matches a name with one of these words in it, numbered or lettered or not."""
    return re.compile(r"(^|_)(" + "|".join(text.split()) + r")\d*[a-z]?(_|$|\d)")


# parts of a building that lie inside its own box, things too thin to see, and things that aren't there to be seen
SKIP = words(r"\w*details? details? dtls? det dt decals? dcl\w* cloth glass pane fakeint cables? cbl occl \w*rope \w*conveyor\w* pipe\w* water lod slod proxy vfx fx lights? lp gf gfa int inte?rior\w* room\w* lobby corridor kitchen bathroom"
             r" bedroom toilet ceiling curtains? branding iridescence algae scum emissive em rope net seats? flags? baluster hinge poster graffiti litter rubbish debris seaweed barnacles cobweb"
             r" spline mesh twist sag wiring wires? pipes? smallpipes pipeline pipework ladders? bolts strings? sprinklers? hatch\w* roof\w*dtl roofdtl roofdetails? smudge stains? dirt\w* leaves plants? foliage"
             r" ivy vines? hedges? trees? bush\w* palms? turf uber glue cutscene fizzblocker collision col shadow\w* sleeve trim trims skirting gutter\w* awnings? blinds? lamps? sconce aircon vents? ducts? louvres?")
# things that lie flat or run along the ground; their boxes cover land that is really open
FLAT = words(r"road\w* roadside\w* ground\w* gnd grnd\w* grounds terrain grass lawn pavement\w* pave\w* paths? footpath walkway verge junc junction\w* tracks? trk rtrk drttrk dirttrack gokarttrack racefig"
             r" \w*court courts tennis\w* \w*ndations? foundation\w* tunblk\w* rubble\w* \w*rubble cutting gully pitch plaza\w* mat layer lyr bog river rvr pond cliff\w* beach rocks? swamp karst cave mines? quarry embankment culv\w* hollowearth trashisle templandscaping landscap\w* dust\w* geo"
             r" floor\w* kerb\w* curb\w* steps slab slabs driveway\w* patio\w* pool\w* mud sand soil gravel trench ditch channel cnl sewage tarp\w* ramp ramps line lines marking\w* runway taxiway apron helipad concrete")
WALL = words(r"\w*walls? canalbank breaker walls? seawall\w* coastal\w* costal\w* retaining\w* rtnwall retwall barriers? metb\w* metba\w* fences? fencing fenders? hoarding railings? rails? handrail\w* banister prisonwall perimeter\w* structuredwall"
             r" guardrail trellis gates? gateway bollards? posts? pillars? columns? supports? beams? frame frames scaffold\w* struts? girders? arch bars grille mesh cage netting banners? boards? sponsor hoardings?")
SPAN = words(r"fw freeway\w* bridge\w* \w*bridge brdg bridgewest csbridge span viaduct overpass flyover metror metrorail monorail bascule contraflow tunnel\w* roadtunnel junctionbridge crossing")
PIER = words(r"\w*jett\w* \w*jetty jetties pier piers pire docks? boardwalk\w* pontoon\w* decking deck decks platform\w* quay wharf slipway marina_walk")
THIN = words(r"pylon\w* crane\w* antenna\w* mast\w* aerial\w* radio\w* lattice telecom\w* watertower floodlight\w* derrick rig drill")
ROUND = words(r"tanks? silos? coolingtowers? gasometer chimney\w* stack stacks vats? drum drums dome domes funnel column_round")
ROOFED = words(r"canop\w* carport\w* shelter\w* pergola\w* gazebo\w* shade\w* marquee tents? roof\w* bandstand gasstation_top overhang parasols? cabana\w* tiki\w* thatch\w*")
GROUPS = words(r"signs structures struc assets props elements? strelem buildings sheds huts cabins stalls shelters tables seating banners tents things clutter stuff temp set dressing towers poles")          # many separate things in one model
AFLOAT = words(r"ships? boats? yachts? cruise\w* tanker\w* barge\w* cargo ferry submarine sub")

HALLS = re.compile(r"hang[ae]r|warehouse|whs|silo|shed|stadium|factory|plant|barn|church|carpark|parking|conveyor|crane|rack|dome|theatre|depot|refinery|mill|sign|tower_mono|roof|stair|chimney|grandstand|arena|rig|gas|wheel|coaster|tank|vat")          # tall, but without floors of windows
COMPANION = re.compile(r"_(details?|dtls?|det|hd_dtl)\d*[a-z]?$")          # the fine detail that goes with a building of the same name

BOARDS = words(r"\w*billboard\w* bbd bbb bbboard \w*signs? signs? \w*signage hoarding\w* led\w* screens? scoreboard")
KINDS = BUILDING, NAMELESS, DECK, MAST, TANK, SHIP, ROOF, DRAWN, BOARD = range(9)
FITTINGS = re.compile(r"aircon|roof_|vent|walllight|door|window|antenna|satellite|electricbox|cctv_camera|ceilinglight|fakeint|gutter")          # fixed to buildings
OUTSIDE = re.compile(r"^prop_am_(streetlight|utilitypole_\d|firehydrant|trafficlight|parking_meter|mailbox|roadcone|fence_|fencetech_|gate_|bench_\d|bollard|barrier_(concrete|plastic|metal|impact)|traffic"
                     r"|dumpster|sign_(reg|road|turn|crossing|noenter|parking)|table_picnic|bikerack|pathlight|haybale|portobog|container|racing|dock_|marina|buoy|lounger|parasol|headstone|garden_)|^veg_(tree_|debris_)|^rock_")


def kind(name):
    """One of KINDS for a named thing, or None for something that makes no block of its own."""
    if SKIP.search(name) or FLAT.search(name) or WALL.search(name) or SPAN.search(name):
        return None
    for pattern, value in ((BOARDS, BOARD), (PIER, DECK), (THIN, MAST), (ROUND, TANK), (AFLOAT, SHIP), (ROOFED, ROOF)):
        if pattern.search(name):
            return value
    return BUILDING


SPANS = re.compile(r"(^|_)(fw|bridge\w*|\w*bridge|brdg|csbridge|span|viaduct|overpass|flyover|freeway\w*|contraflow|junc\w*)(\d|_|$)")
NOT_SPANS = re.compile(r"^(prop|mint|prefab|rock|veg)|cable|rail|water|metb|barrier|dtl|detail|decal|light|pipe|_dec(_|$)|fx|lod|sign|wall|glass|billboard|proxy|board|loading|boat|jump|foot|occl|net|poster|graff|emissive|puddle|litter")


def span(name):
    """Whether this is a stretch of bridge or raised freeway."""
    return bool(SPANS.search(name)) and not NOT_SPANS.search(name)


TRACKS = re.compile(r"(^|_)rails?(_|\d|$)|(^|_)metro[a-z]?(_|\d|$)|tram")
NOT_TRACKS = re.compile(r"^(prop|mint|prefab|rock|veg)|railing|guardrail|cable|water|decal|light|detail|dtl|_dec(_|$)|fx|lod|sign|wall|glass|metb|barrier|trailer|pipe|station|fence|occl|fizz|roof|stair|canopy|entrance")


def track(name):
    """Whether this is a stretch of railway, on the ground or on a viaduct."""
    return bool(TRACKS.search(name)) and not NOT_TRACKS.search(name)
