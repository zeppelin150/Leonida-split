"""What each island map contains, in source-image pixels.

metres_per_px    ground size of one source pixel
labels           boxes of lettering or legend sitting on open water
bridges          (centre line, width px) of road decks over water (built later, not land)
shore_fixes      polygons of land hidden under lettering
channels         (centre line, width px) of water cut through land
harbours         boxes with docks and boats: (x0, y0, x1, y1, dredged depth m)
ship_lanes       dredged ways out to sea: (centre line, flat half width m, half width at the rim m, depth m)
drop_off         how far in from the map edge the bottom starts falling, and to what depth
hills            (x, y, radius px, metres) added to the base ground
flats            (polygon, metres) levelled ground such as runways

Scale. The scale bars printed on the source pictures disagree with each other, so
they are ignored. Size comes from the overview map instead, which is anchored to
the real game: VCIA is at (-2373, -774) and Mile Zero at (-7064, -6877) in game
coordinates, 7,698 m apart and 382 px apart on the overview, or 20.2 m/px. Rockstar's
printed map scale puts Leonida at about 17.6 km north to south, 825 px, or 21.3 m/px.
We use 20.5, and size each island so its land area matches the overview.
"""

from shapely.geometry import Polygon

import layout_cayo
import layout_cayo_third as third
import layout_key_west as kw
import layout_sol
import sol_ground
import sol_land

CAYO = dict(
    key="cayo_hueso", title="Cayo Hueso", source="cayo.png", metres_per_px=2.30,
    base_height=1.7, base_reach=130.0, noise=0.35, deep=-24.0, shelf=-2.2, shore_slope=0.035,
    labels=[(800, 0, 985, 72), (970, 138, 1062, 168), (728, 232, 808, 256), (1132, 222, 1230, 248),
            (1380, 0, 1672, 152), (1185, 343, 1292, 372), (1345, 410, 1412, 436), (302, 744, 378, 768),
            (872, 690, 972, 722), (1222, 772, 1292, 794), (1396, 608, 1452, 650), (655, 800, 1015, 890),
            (1452, 695, 1655, 915)],
    bridges=[([(738, -5), (788, 58), (812, 112), (848, 155), (895, 188), (925, 235), (940, 290), (946, 316)], 38),
             ([(766, 112), (815, 102)], 14), ([(860, 188), (884, 180)], 14), ([(884, 182), (906, 173)], 14),
             ([(327, 562), (373, 560)], 30)],
    channels=[], shore_fixes=[[(870, 688), (974, 688), (974, 701), (870, 713)]], quay_px=9, pond_px=260,
    harbours=[(1120, 268, 1478, 470, -7.0), (1062, 385, 1222, 440, -6.0)],
    hills=[(985, 580, 120, 3.4), (840, 470, 150, 1.4), (590, 625, 90, 1.8), (1300, 525, 110, 1.3),
           (1350, 610, 42, 4.2), (650, 95, 45, 1.2)],
    flats=[([(148, 200), (188, 200), (165, 712), (120, 712)], 2.4),
           ([(208, 360), (290, 360), (290, 550), (200, 550)], 2.4)],
    places=[("Old Town", 985, 580), ("El Faro Point", 1350, 610), ("Airport", 155, 460),
            ("Cayo Harbor", 1290, 350), ("Palm Grove", 835, 440), ("Sunset Heights", 588, 620),
            ("Coral Point", 1300, 525), ("Bayside Residences", 560, 450), ("Manatee Key", 645, 100),
            ("Cayo Beach", 920, 700)],
)

SOL = dict(
    key="islas_del_sol", title="Islas del Sol", metres_per_px=sol_land.SCALE, world_centre=(5400, -11000),
    masks=sol_ground.masks, bed=sol_ground.bed, cliffs=sol_ground.cliffs,
    base_height=2.7, base_reach=220.0, noise=0.8, deep=sol_land.DEEP, harbours=[],
    hills=[(*sol_land.px((x, y)), radius / sol_land.SCALE, metres) for x, y, radius, metres in sol_land.HILLS],
    flats=[(sol_land.pixels(outline), metres) for outline, metres in sol_land.FLATS],
    places=[(name, *Polygon(area).representative_point().coords[0]) for name, area in ((d["name"], d["area"]) for d in layout_sol.DISTRICTS)],
    runways=layout_sol.RUNWAYS, aprons=layout_sol.APRONS, streets=layout_sol.STREETS,
)

CAYO_KW = dict(
    key="cayo_hueso_kw", title="Cayo Hueso, Key West layout", metres_per_px=kw.SCALE,
    base_height=1.7, base_reach=130.0, noise=0.35, deep=-20.0, shelf=-1.8, shore_slope=0.03,
    drawn=dict(size=kw.SIZE, land=kw.LAND, ponds=kw.PONDS, sand=kw.SAND, shoals=kw.SHOALS),
    harbours=kw.HARBOURS, hills=kw.HILLS, flats=[(kw.RUNWAY, 2.2)],
    places=[], landmarks=[(name, *kw.px(w, n)) for name, w, n in kw.LANDMARKS],
    roads=kw.ROADS, districts=kw.DISTRICTS, roundabouts=kw.ROUNDABOUTS, decks=kw.DECKS,
    no_streets=["Conch Cemetery"],
)

CAYO_THIRD = dict(
    key="cayo_hueso_3", title="Cayo Hueso, third draft", metres_per_px=third.SCALE, world_centre=(-8984, -11480),
    base_height=1.7, base_reach=130.0, noise=0.35, deep=-20.0, shelf=-1.8, shore_slope=0.03,
    drawn=dict(size=third.SIZE, land=third.LAND, ponds=third.PONDS, sand=third.SAND, shoals=third.SHOALS,
               stamps=third.STAMPS, stamp_source=CAYO, grove=True),
    harbours=third.HARBOURS, hollows=third.HOLLOWS, deep_north=(560.0, -23.5), hills=third.HILLS, flats=[(third.PLATE, 2.6)], runways=third.RUNWAYS, aprons=third.APRONS,
    helipads=third.HELIPADS,
    places=[], landmarks=third.LANDMARKS, roads=third.ROADS, districts=third.DISTRICTS,
    roundabouts=third.ROUNDABOUTS, decks=third.DECKS, no_streets=["Conch Cemetery"],
)

for region, layout in ((CAYO, layout_cayo), (SOL, layout_sol)):
    region.update(roads=layout.ROADS, districts=layout.DISTRICTS, roundabouts=layout.ROUNDABOUTS, decks=layout.DECKS)

REGIONS = [CAYO, CAYO_KW, CAYO_THIRD, SOL]
