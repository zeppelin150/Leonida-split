"""What each island map contains, in source-image pixels.

metres_per_px    ground size of one source pixel
labels           boxes of lettering or legend sitting on open water
bridges          (centre line, width px) of road decks over water (built later, not land)
shore_fixes      polygons of land hidden under lettering
channels         (centre line, width px) of water cut through land
harbours         boxes with docks and boats: (x0, y0, x1, y1, dredged depth m)
hills            (x, y, radius px, metres) added to the base ground
flats            (polygon, metres) levelled ground such as runways

Scale. The scale bars printed on the source pictures disagree with each other, so
they are ignored. Size comes from the overview map instead, which is anchored to
the real game: VCIA is at (-2373, -774) and Mile Zero at (-7064, -6877) in game
coordinates, 7,698 m apart and 382 px apart on the overview, or 20.2 m/px. Rockstar's
printed map scale puts Leonida at about 17.6 km north to south, 825 px, or 21.3 m/px.
We use 20.5, and size each island so its land area matches the overview.
"""

import layout_cayo
import layout_cayo_third as third
import layout_key_west as kw
import layout_sol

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
    key="islas_del_sol", title="Islas del Sol", source="sol.png", metres_per_px=3.95,
    base_height=2.6, base_reach=260.0, noise=1.1, deep=-60.0, shelf=-3.0, shore_slope=0.045,
    labels=[(30, 10, 315, 128), (1270, 762, 1590, 898), (935, 408, 1020, 442)],
    bridges=[], channels=[([(1109, 602), (1112, 542)], 15)],
    shore_fixes=[[(846, 486), (908, 490), (916, 516), (884, 524), (858, 504)]], quay_px=6, pond_px=700,
    harbours=[(835, 385, 1040, 585, -9.0), (1072, 575, 1150, 660, -4.5), (1092, 540, 1130, 600, -4.5)],
    hills=[(1055, 285, 75, 27.0), (1125, 300, 60, 15.0), (520, 445, 70, 11.0), (420, 435, 40, 7.0),
           (640, 555, 70, 9.0), (735, 430, 110, 6.0), (1225, 565, 75, 12.0), (1035, 605, 60, 9.0),
           (1370, 570, 60, 8.0), (420, 170, 45, 9.0), (1420, 310, 45, 10.0), (1190, 88, 60, 7.0),
           (690, 780, 40, 8.0), (180, 405, 40, 6.0), (1285, 735, 40, 6.0), (860, 840, 60, 5.0),
           (285, 595, 40, 6.0), (1490, 185, 45, 6.0), (650, 205, 55, 6.0)],
    flats=[([(465, 325), (815, 245), (822, 280), (475, 358)], 4.5),
           ([(575, 345), (780, 285), (780, 330), (600, 390)], 4.5)],
    places=[("Sunset Heights", 1055, 285), ("Islas del Sol City", 795, 425), ("Airport", 645, 300),
            ("Palm Grove", 535, 428), ("Coral Point", 643, 560), ("Marina District", 900, 510),
            ("Bayside District", 922, 370), ("Bahía Vista", 1030, 610), ("Cayo Marina", 1225, 590)],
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
    key="cayo_hueso_3", title="Cayo Hueso, third draft", metres_per_px=third.SCALE, world_centre=(-3234, -11480),
    base_height=1.7, base_reach=130.0, noise=0.35, deep=-20.0, shelf=-1.8, shore_slope=0.03,
    drawn=dict(size=third.SIZE, land=third.LAND, ponds=third.PONDS, sand=third.SAND, shoals=third.SHOALS,
               stamps=third.STAMPS, stamp_source=CAYO),
    harbours=third.HARBOURS, hills=third.HILLS, flats=[(third.PLATE, 2.6)], runways=third.RUNWAYS, aprons=third.APRONS,
    helipads=third.HELIPADS,
    places=[], landmarks=third.LANDMARKS, roads=third.ROADS, districts=third.DISTRICTS,
    roundabouts=third.ROUNDABOUTS, decks=third.DECKS, no_streets=["Conch Cemetery"],
)

for region, layout in ((CAYO, layout_cayo), (SOL, layout_sol)):
    region.update(roads=layout.ROADS, districts=layout.DISTRICTS, roundabouts=layout.ROUNDABOUTS, decks=layout.DECKS)

REGIONS = [CAYO, CAYO_KW, CAYO_THIRD, SOL]
