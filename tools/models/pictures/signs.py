"""The signs picture: menus, adverts, posters, plates and the fronts of machines in one atlas. A second one has clear parts: flags, stickers, tags, scraps.

PIECES and CUT say what is on each piece as you would tell a sign painter: its size in dots, its width in metres, what it is made of, its ground, then one thing after
another (Card knows the words), split by ; . They are drawn three times as big, then worn with scans and noise. DRAWN are our own drawings; parts/signs.py paints them too."""
import functools
import math
import zlib

import numpy as np

from shop.colour import PAINTS
from shop.instead import turned
from shop.letters import grown, lay, moved, shapes, size_of
from shop.outline import area

from .fine import bumps
from .tools import natural, neutral, one, packed, save, soften, spread

S, GAP = 3, 8              # things are drawn this much bigger; dots between two pieces
EYE = np.array([.2126, .7152, .0722], np.float32)
SIZE = {"signs": (4096, 2048), "signs_cut": (2048, 1024)}
_hex = lambda paint: PAINTS.get(paint, paint)
FIT = {"signs": .95, "signs_cut": 1.}  # pieces are laid out on paper this much bigger than they end up, so that all go in

PIECES = {
    # food and drink
    "bar_menu": "512 768 .62 paper charcoal; box,o3 16 16 496 752 bone; box,o1 24 24 488 744 bone; script 256 76 40 cream Bar Menu; small 256 128 12 straw THE KITCHEN SHUTS WHEN THE COOK DOES; box 44 152 172 246 sky; art fish 108 242 86; box 44 262 172 356 sand; "
        "art lobster 108 352 88; box 44 372 172 466 conch; art glass 108 462 86; rows,plain 192 468 166 34 15 bone Grouper sandwich: 14 | Conch fritters: 9 | Smoked fish dip: 11 | Peel and eat shrimp: 16 | Pressed pork & pickle: 12 | Burger, no questions: 11 | "
        "Fish tacos: 13 | Fries: 5 | Key lime pie: 7; box 44 490 468 492 bone; lobster 256 522 24 yellow cold & wet; rows,plain 44 242 566 30 14 bone Draft: 4 | Bottle: 5 | Rum & something: 7 | Dark & windy: 8 | Swamp water: 7; rows,plain 272 468 566 30 14 bone Mojito: 9 | "
        "Cat 5 (limit two): 12 | Coffee: 2 | Water, bottled: 2 | Water, sea: free; stencil 256 720 14 straw CASH ONLY",
    "cafe_board": "704 400 1.7 wood cream; box 0 0 704 104 oxblood; lobster,sblack:4 352 54 52 butter Café Tía Remedios; box,o4 14 116 690 388 oxblood; rows,heavy 40 332 150 46 20 oxblood Cafecito: 1.50 | Cortadito: 2.25 | Colada: 2.75 | Con leche: 3.50 | Pastelito: 2.50; "
        "box 350 136 353 370 oxblood; rows,heavy 374 664 150 46 20 oxblood Croquetas: 1.75 | Tostada: 2.00 | Pan con lechón: 8.50 | Medianoche: 8.50 | Flan: 4.00",
    "catch_menu": "448 672 1.1 wood navy; box,o4 14 14 434 658 butter; lobster,t3 224 66 40 butter Today's Catch; art fish 224 236 150 butter=cream; rows,plain 44 404 274 42 20 cream Hogfish: 18 lb | Yellowtail: 16 lb | Grouper: 21 lb | Mahi: 15 lb | Stone crab: ask | "
        "Spiny lobster: 24 lb | Pink shrimp: 14 lb; hand 224 590 20 conch caught this morning, mostly; box 44 618 404 620 butter; small 224 638 11 butter WE CLEAN IT IF YOU TIP",
    "chalk_specials": "448 640 .7 chalk #25302b; hand,t4 224 70 50 #f2efe2 Specials; swell 70 378 122 5 7 #e6c65a 4; rows,hand 40 408 180 56 25 #f2efe2 conch chowder: 7 | fritters (6): 9 | blackened hogfish: 18 | rice & peas: 4 | guava duff: 6; "
        "art fish 150 560 130 butter=#25302b orange=#e58a5a royal=#8fc0d8 oxblood=#f2efe2; hand,t-5 306 500 26 #e6c65a soup of | hand,t-5 300 536 26 #e6c65a the day: | hand,t-5 306 576 34 #ee9aa5 RUM",
    "chalk_happy": "384 512 .6 chalk #232527; lobster,t6 192 84 46 #e6c65a Happy Hour; hand 192 160 40 #f2efe2 4 till 6-ish; art glass 88 330 120 sky=#9fc8dc; hand,l 170 226 24 #f2efe2 2 x 1 mojitos | hand,l 170 268 24 #8fd0c0 beer 3 | hand,l 170 310 24 #ee9aa5 wings 50¢; "
        "swell 40 344 356 5 9 #ee9aa5 4; hand 192 400 24 #f2efe2 bad advice free; hand 192 452 20 #8fd0c0 ask for Dolores",
    # things to hire and buy
    "rentals": "448 640 1.1 metal white; box 0 0 448 150 royal; heavy 224 50 52 white BOAT RENTALS; script 224 112 24 butter half day · full day; rows,plain 36 412 190 46 23 navy 16 ft skiff: 90 · 140 | Jon boat: 60 · 95 | Pontoon: 180 · 290 | Kayak: 25 · 40 | "
        "Paddle board: 20 · 35; art sail 110 560 150; hand,t4 310 456 24 red cash deposit; plain 300 500 15 navy YOU SINK IT, | plain 300 524 15 navy YOU BOUGHT IT; box 0 590 448 640 red; heavy 224 615 24 white ASK AT THE DOCK; bolts 14",
    "bait_ad": "512 384 1.3 metal yellow; box,o8 12 12 500 372 oxblood; slab,sbutter:5,w460 256 72 62 oxblood LIVE BAIT; art shrimp 130 300 176 coral=red; heavy,l 244 156 34 navy SHRIMP | heavy,l 244 202 34 navy PINFISH | heavy,l 244 248 34 navy CRABS; "
        "lobster 256 334 30 oxblood One-Eye Wanda's; bolts 26",
    "ice_ad": "384 512 1. metal white; box,r20 14 14 370 498 blue; box,r14 24 24 360 488 white; slab,enavy:8 192 150 150 blue ICE; poly white 66 76 116 70 118 92 104 86 96 104 84 90 72 96; poly white 136 76 206 72 210 96 196 88 186 108 172 92 160 104 146 92; "
        "poly white 226 76 318 72 318 98 304 90 296 112 280 92 262 106 250 92 234 98; lobster 192 264 30 red Brrnard's; box 40 300 344 303 blue; heavy 112 346 36 navy 10 LB | heavy 112 402 30 red 3.00 | heavy 272 346 36 navy 20 LB | heavy 272 402 30 red 5.00; "
        "plain 192 456 15 navy BLOCK · CRUSHED · DRY; bolts 32",
    "fuel_ad": "512 384 1.4 metal white; box 0 0 512 120 oxblood; box 0 120 512 138 butter; box 0 138 512 156 navy; motel,sblack:4 256 62 58 cream GASPARD; heavy,l 40 218 44 oxblood MARINE FUEL; rows,heavy 42 300 274 42 24 navy Gas: 4.89 | Diesel: 5.19; dot 408 268 86 navy; "
        "dot 408 268 78 white; art anchor 408 322 112; bolts 16",
    "beer_ad": "512 320 1.1 metal bottle; box,r24,o6 12 12 500 308 gold; script,sblack:4,w430 256 110 74 cream Keelbill; box,r16 96 184 416 236 red; heavy 256 210 30 cream ICE COLD LAGER; small 256 268 17 gold SINCE ABOUT NOON; bolts 20",
    "soda_ad": "384 384 .95 metal white; dot 192 192 190 lime; dot 192 192 170 green; lobster,t10,w300,sbottle:6 192 176 72 cream Soursip; plain,t10 212 250 20 butter THE SOURSOP SODA; art,t10 pineapple 108 142 92 yellow=butter mustard=sage green=lime; bolts 36",
    # posters
    "poster_music": "384 576 .6 paper coral; box 0 330 384 576 plum; dot 192 330 150 yellow; box 0 332 384 576 plum; art palm 66 430 210 bottle=black green=black brown=black sand=plum umber=black; "
        "art,x palm 318 430 230 bottle=black green=black brown=black sand=plum umber=black; heavy 192 34 24 cream FRIDAY · VIERNES; lobster,a.5,eplum:4,w350 192 120 56 cream Los Tuertos; retro 192 470 18 butter LIVE AT MILE END PIER; "
        "plain 192 508 18 cream 9 till the neighbours call; plain 192 546 13 conch FREE IN · BRING A CHAIR",
    "poster_regatta": "384 576 .6 paper cream; box 20 20 364 440 sky; dot 276 130 54 butter; art sail 190 424 300; art wave 110 458 150 navy=royal; art,x wave 284 458 170 navy=royal; art wave 200 470 130 navy=royal; box 20 440 364 560 navy; "
        "roman 192 472 27 cream PUERTO ROSA; roman 192 508 27 butter REGATTA; small 192 542 13 cream WORKBOATS · SKIFFS · ANYTHING THAT FLOATS",
    "poster_marlin": "384 576 .6 paper royal; box 0 0 384 118 navy; western 192 40 32 butter BIG FISH | western 192 88 24 cream WEEKEND; art,t16 marlin 196 438 330; box 0 430 384 576 butter; slab 192 470 34 oxblood 5,000; plain 192 512 20 navy FIRST PRIZE · CASH; "
        "small 192 546 13 navy WEIGH-IN AT THE FUEL DOCK, CAYO HUESO",
    "poster_crab": "384 576 .6 paper aqua; slab,a.35,eoxblood:5,w350 192 86 58 butter CRAB DAY; art crab 192 392 300; box 0 420 384 576 oxblood; lobster 192 456 30 cream all you can crack; plain 192 498 18 butter PIG CAY · SUNDAY · NOON; "
        "plain 192 534 14 cream BIBS PROVIDED. HAMMERS, NO.",
    "poster_domino": "384 544 .6 paper butter; box,o5 12 12 372 532 oxblood; slab,w330 192 62 40 oxblood CAMPEONATO; lobster 192 122 44 navy de Dominó; box,r14 120 168 264 400 black; box,r12 124 172 260 396 cream; box 132 282 252 286 black; dot 158 204 12 black; "
        "dot 226 204 12 black; dot 192 228 12 black; dot 158 252 12 black; dot 226 252 12 black; dot 158 316 12 black; dot 226 316 12 black; dot 158 342 12 black; dot 226 342 12 black; dot 158 368 12 black; dot 226 368 12 black; "
        "plain 192 432 20 oxblood SÁBADOS · 3 PM · LA BODEGA; small 192 466 15 navy PAREJAS 10 · SE PROHÍBE LLORAR; small 192 500 13 navy premio: un lechón entero",
    "newspaper": "256 336 .36 paper #e6e0d0; roman,w236 128 28 19 black EL PELÍCANO TUERTO; box 12 44 244 46 black; small 128 54 7 black ISLAS DEL SOL · THE PAPER OF RECORD, WHEN IT COMES; heavy 128 82 21 black STORM TURNS NORTH | heavy 128 110 15 black CLAIMS IT MEANT TO; "
        "box 12 126 136 212 grey; art,x sail 74 208 82 white=silver coral=grey red=charcoal brown=black; print 144 128 244 212 8; print 12 222 124 324 8; print 132 222 244 324 8",
    "map": "512 384 1. paper #cfe0dc; art,e#b3d3d0:56 isles 256 480 512; art,e#98c5c3:30 isles 256 480 512; art,e#8f8a62:5 isles 256 480 512; box,o9 0 0 512 384 #cfe0dc; box,o4 8 8 504 376 navy; box,r6 26 26 226 84 cream; roman 126 46 15 navy ISLAS DEL SOL; "
        "small 126 68 9 oxblood SOUNDINGS IN FEET · NOT TO BE TRUSTED; art sail 440 120 70",
    # typed, written and pinned up
    "lost_parrot": "320 448 .28 paper white; hand 160 44 42 black LOST PARROT; box 60 80 260 262 silver; art parrot 160 260 172 brown=grey; hand 160 292 20 royal answers to Capitán; hand 160 322 17 black swears in two languages; hand,t2 160 356 24 red REWARD; " +
        "; ".join(f"box {k * 40} 380 {k * 40 + 1} 448 #6b675e; plain,t90 {k * 40 + 20} 414 9 black 555-0148" for k in range(8)),
    "tide_table": "384 512 .42 paper #ece6d6; roman 192 34 22 navy TIDES; small 192 62 12 navy CAYO HUESO · MILE END PIER; box 24 78 360 80 navy; rows,typed 30 190 104 26 11 black Mon 04:12: 1.9 | Mon 10:31: 0.3 | Mon 16:50: 2.1 | Mon 22:58: 0.4 | Tue 05:01: 1.8 | "
        "Tue 11:14: 0.2 | Tue 17:39: 2.2 | Tue 23:47: 0.4; rows,typed 210 356 104 26 11 black Wed 05:52: 1.8 | Wed 11:59: 0.1 | Wed 18:27: 2.3 | Thu 00:35: 0.3 | Thu 06:44: 1.7 | Thu 12:46: 0.1 | Thu 19:15: 2.3 | Fri 01:24: 0.3; box 24 322 360 430 sky; "
        "swell 24 360 376 34 7 navy 3; swell 24 360 380 22 7 royal 2; hand,t3 190 470 20 red check the sky too",
    "for_rent": "320 416 .36 metal black; heavy 160 84 92 red FOR | heavy 160 196 92 red RENT; box 24 264 296 392 white; hand 160 294 23 navy 2 rooms, most of | hand 160 326 23 navy a roof. No goats. | hand 160 362 23 navy 555-0142",
    "notice": "320 448 .24 paper #efe9da; typed 160 38 20 black NOTICE; box 30 60 290 62 black; print 30 76 290 196 9; typed,w270 160 218 11 black BY ORDER OF THE HARBOUR BOARD; print 30 240 290 356 9; dot 226 390 38 oxblood; dot 226 390 34 #efe9da; "
        "army,t14 226 390 14 oxblood DENIED; swell 40 140 396 9 4 navy 3",
    "no_parking": "320 448 .32 metal white; box,r14,o7 10 10 310 438 red; heavy 160 82 72 red NO | heavy 160 168 52 red PARKING | plain 160 232 28 red ANY TIME; box 70 282 250 296 red; poly red 70 289 100 266 100 312; poly red 250 289 220 266 220 312; "
        "plain 160 352 18 red TOW AWAY ZONE | small 160 388 15 red SE LLEVA LA GRÚA; bolts 24 2",
    "dog": "384 256 .4 metal yellow; box,r10,o6 8 8 376 248 black; art dog 86 226 190; heavy 260 52 32 black BEWARE | heavy 260 98 32 black OF DOG; plain 260 146 19 oxblood CUIDADO | plain 260 174 19 oxblood CON EL PERRO; small 260 218 14 black THE CAT IS WORSE; bolts 18",
    "private": "384 256 .4 metal white; box 0 0 384 84 red; heavy 192 42 48 white PRIVATE; plain 192 126 28 black NO TRESPASSING | plain 192 166 20 black PROPIEDAD PRIVADA; small 192 214 15 black THIS MEANS YOU, RAYMOND; bolts 16",
    "danger": "256 384 .26 metal white; box 0 0 256 92 black; box,r42 20 6 236 86 red; heavy 128 46 40 white DANGER; poly yellow 128 112 222 272 34 272; art bolt 128 262 118; heavy 128 302 26 black HIGH VOLTAGE | plain 128 346 20 black ALTA TENSIÓN; bolts 14 2",
    "no_diving": "320 320 .4 metal white; dot 160 136 112 red; dot 160 136 90 white; art,t-62 swimmer 160 198 124; poly red 76 72 92 56 244 200 228 216; heavy 160 282 30 red NO DIVING; bolts 16",
    "manatees": "384 512 .55 metal white; box,o7 10 10 374 502 orange; heavy 192 62 44 black SLOW SPEED | plain 192 116 24 black MINIMUM WAKE; poly orange 192 142 348 270 192 398 36 270; poly white 192 164 320 270 192 376 64 270; art manatee 192 320 156 silver=white; "
        "heavy 192 444 34 black MANATEES; bolts 24 2",
    "warning": "320 448 .34 metal yellow; box,r12,o7 10 10 310 438 black; poly black 160 30 236 158 84 158; poly yellow 160 58 212 146 108 146; slab 160 112 46 black !; heavy 160 206 52 black WARNING | plain 160 266 26 black CROCODILES; plain 160 312 17 black DO NOT FEED | "
        "plain 160 338 17 black OR BE FED; small 160 392 16 black PELIGRO · COCODRILOS; bolts 24 2",
    "open": "320 160 .34 metal red; box,r8,o5 8 8 312 152 white; heavy 160 62 56 white OPEN; script 160 122 20 butter pásale; bolts 14 2",
    "closed": "320 160 .34 metal navy; box,r8,o5 8 8 312 152 white; heavy 160 60 50 white CLOSED; script 160 120 20 butter gone fishing; bolts 14 2",
    "restroom": "256 320 .26 wood teal; box,o4 8 8 248 312 cream; dot 82 74 22 cream; poly cream 52 104 112 104 106 176 98 176 98 236 86 236 82 190 78 236 66 236 66 176 58 176; dot 174 74 22 cream; "
        "poly cream 152 104 196 104 222 194 194 194 194 236 180 236 180 194 168 194 168 236 154 236 154 194 126 194; lobster 128 278 24 cream Baños",
    "camera": "256 320 .26 metal yellow; box,r8,o5 8 8 248 312 black; box,r6 58 74 168 130 black; poly black 168 90 206 76 206 128 168 114; box 104 130 118 166 black; box 84 162 138 172 black; dot 84 102 14 yellow; heavy 128 212 34 black SMILE; "
        "plain 128 256 18 black YOU ARE ON CAMERA | small 128 288 14 black THE COOK IS WATCHING; bolts 16",
    "plate_leonida": "256 128 .305 metal white; box 0 0 256 34 coral; motel 128 17 15 white LEONIDA; dot 128 84 34 butter; art palm 128 112 66; heavy 62 78 44 bottle KTB | heavy 194 78 44 bottle 40Q; bolts 12 1",
    "plate_sol": "256 128 .305 metal butter; box 0 104 256 128 royal; heavy,w200 128 54 56 navy IS·2184; small 128 116 13 white ISLAS DEL SOL; bolts 12 1",
    "plate_taxi": "256 128 .305 metal white; heavy 128 56 54 red TAXI 77; small 128 110 13 black CAYO HUESO · LICENSED, BARELY; bolts 12 1",
    "plate_boat": "256 128 .305 metal navy; heavy,w210 128 54 52 white RS·603·C; small 128 108 13 butter ISLA ROSA; bolts 12 1",
    "digits": "1120 144 1.1 plastic cream; " +
        "; ".join(f"box,o7 {k * 112 + 3} 3 {k * 112 + 109} 141 royal; box,o2 {k * 112 + 14} 14 {k * 112 + 98} 130 royal; carved {k * 112 + 56} 72 72 navy {k}" for k in range(10)),
    # the fronts of machines
    "payphone": "384 640 .5 plastic charcoal; box,r16 10 10 374 630 #4a4f55; box 24 24 360 92 royal; heavy 192 58 36 white TELÉFONO; box,r8 30 112 142 560 black; box,r14 62 170 110 500 #3a3e42; box,r22 44 130 128 226 #45494e; box,r22 44 448 128 544 #45494e; "
        "box,r12 72 200 84 470 #565b61; box 170 112 354 196 white; plain 262 130 11 red LOCAL CALLS 50¢; print 180 144 344 190 7; keys,heavy 170 216 3 4 64 52 54 42 silver 1 2 3 4 5 6 7 8 9 * 0 #; box,r6 176 440 226 454 black; box,r6 250 434 350 460 silver; "
        "box,r4 262 444 338 450 black; box,r10 250 484 350 560 black; box,o3,r10 250 484 350 560 silver; small 300 578 9 white COIN RETURN; dot 200 520 18 silver; dot 200 520 8 black; small 192 606 10 silver OUT OF ORDER CALLS: 555-0100",
    "vending": "480 896 .9 plastic green; box 14 14 340 882 lime; poly green 14 882 14 560 340 300 340 882; poly cream 14 590 14 556 340 296 340 330; lobster,t62,sbottle:8 172 420 104 cream Soursip; art,t-14 pineapple 100 262 200 yellow=green mustard=bottle green=bottle; "
        "dot 258 764 58 lime; dot 258 764 50 cream; heavy 258 764 44 green 75¢; plain 176 850 20 cream THE SOURSOP SODA; box 354 14 466 882 bottle; keys,plain 364 40 1 6 0 62 92 50 cream SOURSIP SOURSIP MANGO LIME GRAPE? WATER; box,r4 370 440 450 500 black; "
        "box 384 466 436 470 silver; box,r4 392 530 428 580 silver; box 407 540 413 570 black; dot 410 620 15 silver; box,r8 364 690 456 800 black; box,o3,r8 364 690 456 800 grey; small 410 818 9 cream PUSH",
    "ice_chest": "704 560 1.5 plastic white; box 0 0 704 20 silver; slab,ewhite:6 352 170 150 royal ICE; poly white 190 92 262 88 264 116 250 104 240 126 226 108 208 118 196 106; poly white 280 92 384 86 388 118 368 104 352 128 334 106 314 122 296 104; "
        "poly white 410 90 512 86 512 116 498 104 484 130 466 106 446 120 424 104; box 349 20 355 560 grey; lobster 176 320 42 red Brrnard's; heavy 528 320 34 navy 10 LB 3.00; box,r6 300 380 334 500 silver; box,r6 370 380 404 500 silver; box,r4 308 390 326 490 #6a6c6c; "
        "box,r4 378 390 396 490 #6a6c6c; plain 150 430 18 royal KEEP DOOR SHUT | plain 150 458 18 royal CIERRE LA PUERTA; box 0 536 704 560 grey",
    "fuel_pump": "448 832 .62 metal white; box 0 0 448 130 oxblood; box 0 130 448 142 butter; motel,sblack:4 224 66 56 cream GASPARD; box,r10 36 170 412 430 charcoal; keys,plain,icream 62 196 7 1 47 0 44 56 #26282a $ 0 4 7 . 2 0; "
        "keys,plain,icream 62 276 7 1 47 0 44 56 #26282a 0 1 1 . 8 0 0; keys,plain,icream 203 356 4 1 47 0 44 46 #26282a 4 . 8 9; small,l 60 188 9 bone SALE | small,l 60 268 9 bone GALLONS | small,l 60 380 11 bone PRICE PER GAL; box 36 452 412 530 navy; "
        "heavy 224 491 36 white MARINE 89; box,r12 150 560 298 700 black; box,o4,r12 150 560 298 700 silver; plain 88 630 14 oxblood NO SMOKING | plain 364 630 14 oxblood ENGINE OFF; box 36 728 412 804 butter; plain 224 750 15 navy PAY AT THE BAIT WINDOW | "
        "small 224 780 12 navy pague en la ventanilla; bolts 14",
}
CUT = {
    "flag_dive": "320 208 1.5 cloth #c23a2c; poly white 0 0 62 0 320 146 320 208 258 208 0 62",
    "flag_white": "320 208 1.5 cloth white",
    "flag_aid": "320 208 1.5 cloth white; box 134 34 186 174 #2f7d4c; box 90 78 230 130 #2f7d4c",
    "flag_sol": "320 208 1.5 cloth coral; box 0 140 320 208 navy; swell 0 320 136 12 4 navy 30; swell 0 320 122 12 4 white 8; art sun 160 168 132",
    "flag_rosa": "320 208 1.5 cloth #d98aa0; box 0 72 320 136 white; poly #a4476a 0 0 120 104 0 208; art turtle 212 148 88",
    "flag_hueso": "320 208 1.5 cloth teal; box 100 0 220 208 cream; art pelican 156 186 160 brown=navy tan=slate white=sky",
    "flag_pig": "320 208 1.5 cloth green; box 0 40 320 168 yellow; dot 160 104 46 pink; poly pink 124 82 126 48 152 62; poly pink 196 82 194 48 168 62; box,r14 136 104 184 134 conch; dot 150 119 5 oxblood; dot 170 119 5 oxblood; dot 142 92 5 black; dot 178 92 5 black",
    "flag_alpha": "320 208 1.5 cloth -; box 0 0 150 208 white; poly royal 140 0 320 0 250 104 320 208 140 208",
    "signals": "960 80 1. cloth white; " +
        "; ".join(f"grid {k * 80} 0 80 80 {g}" for k, g in enumerate("b/w/r/w/b y/b/b/y b/r yb wr ky/yk bwbw/wbwb/bwbw/wbwb bbbb/bwwb/bwwb/bbbb wwww/wbbw/wbbw/wwww rwb rw/wr bbbbb/bwwwb/bwrwb/bwwwb/bbbbb".split())),
    "stick_skiff": "192 96 .2 sticker -; box,r12 2 2 190 94 white; box,r9 7 7 185 89 navy; heavy 96 34 20 butter MY OTHER CAR | heavy 96 64 20 white IS A SKIFF",
    "stick_iguana": "192 96 .2 sticker -; box,r46 2 2 190 94 white; box,r42 7 7 185 89 lime; heavy 96 34 20 bottle I BRAKE FOR | heavy 96 64 20 bottle IGUANAS",
    "stick_ola": "128 128 .12 sticker -; dot 64 64 62 white; dot 64 64 57 sky; art wave 64 112 72; heavy 64 24 11 navy MIND THE | heavy 64 42 11 navy SWELL",
    "stick_dive": "128 128 .12 sticker -; box,r10 4 20 124 108 white; box 8 24 120 84 red; poly white 8 24 30 24 120 74 120 84 98 84 8 34; plain,w112 64 97 11 black HUESO DIVERS",
    "stick_mile": "128 128 .12 sticker -; dot 64 64 62 black; dot 64 64 56 cream; heavy 64 44 22 black MILE | heavy 64 76 22 red END",
    "stick_pig": "128 128 .12 sticker -; dot 64 64 62 white; dot 64 64 57 royal; dot 64 70 30 pink; poly pink 40 56 42 32 58 44; poly pink 88 56 86 32 70 44; box,r8 48 70 80 88 conch; dot 58 79 3 oxblood; dot 70 79 3 oxblood; dot 52 62 3 black; dot 76 62 3 black; "
        "small 64 20 10 white PIG CAY; small 64 110 10 white SWIM TEAM",
    "stick_lionfish": "192 96 .2 sticker -; box,r12 2 2 190 94 white; box,r9 7 7 185 89 oxblood; art fish 46 80 66 butter=cream royal=red; heavy,l 84 34 17 cream EAT MORE | heavy,l 84 62 17 butter LIONFISH",
    "stick_manana": "192 96 .2 sticker -; box,r46 2 2 190 94 white; box,r42 7 7 185 89 coral; lobster 96 38 22 white Air Mañana; small 96 68 11 white EVENTUALLY",
    "stick_anchor": "128 128 .12 sticker -; dot 64 64 62 white; dot 64 64 57 teal; art anchor 64 106 84 navy=white straw=butter",
    "stick_lobster": "128 128 .12 sticker -; box,r20 6 6 122 122 white; box,r16 11 11 117 117 black; art lobster 64 112 96",
    "tag_a": "512 256 1.9 spray -; marker,t7,eblack:10,w430 256 128 120 magenta ZEKVO; swell 90 430 226 8 1 black 7; dot 462 60 12 black; dot 30 210 9 black",
    "tag_b": "512 256 2. spray -; retro,t-4,enavy:16,w440 256 130 130 sky FLOOB; poly white 60 70 70 96 96 98 76 114 82 140 60 124 38 140 44 114 24 98 50 96",
    "tag_c": "512 256 1.6 spray -; marker,t-9 236 120 96 black vrimp; swell 70 440 200 20 3 black 9; poly black 430 176 478 196 436 222",
    "tag_d": "512 256 1.2 spray -; hand,t12 250 120 110 red Ørk; swell 120 400 196 16 1 red 10; dot 420 70 10 red; dot 452 84 10 red; dot 436 110 10 red",
    "scraps": "384 384 .9 scrap -; poly #e6dcc4 20 30 190 22 184 150 150 210 96 196 40 220 26 130; poly #cf7a62 150 60 340 48 352 240 300 262 250 230 170 250 158 160; heavy 250 110 40 cream SATUR | plain 256 160 22 cream pier · 8 pm; "
        "poly #d8d0bc 60 200 230 190 236 330 180 352 130 330 66 346; print 80 220 216 300 8; poly #7fb0c4 240 230 352 226 348 350 290 340 250 356; art sun 300 336 90; poly #ece8dc 30 260 120 250 126 352 70 340 34 356",
}

# our own drawings, in a box of 100 by 100 with y up: paint, then points on a smooth line (a point given twice is a corner).
# /! straight lines, /o a dot (x y r sides), /* a star (x y points far near twist), x or y: also mirrored that way. - is a hole
DRAWN = {
    "fish": "orange 76 50 76 50 88 64 99 76 99 76 94 62 93 50 94 38 99 24 99 24 88 36; orange 30 72 30 72 40 90 54 94 70 88 76 78 76 78 70 68; orange 44 26 44 26 50 12 62 8 70 12 66 26 66 26; "
        "butter 5 49 5 49 12 62 26 74 44 79 62 75 75 62 81 53 81 47 75 38 62 25 44 21 26 26 12 38; royal 30 75 30 75 38 78 38 78 42 64 43 50 42 36 38 22 38 22 30 25 30 25 33 38 34 50 33 63; "
        "royal 56 77 56 77 63 74 63 74 65 62 66 50 65 38 63 26 63 26 56 23 56 23 58 38 59 50 58 63; white/o 19 56 5; black/o 18 56 2.6; oxblood 5 48 5 48 10 46 14 42 14 42 11 47 11 47; orange 46 50 52 57 61 55 61 55 57 50 61 45 61 45 52 43",
    "turtle": "olive/y 66 64 66 64 78 74 90 90 98 92 96 80 84 64 72 56 72 56; olive/y 26 64 26 64 20 74 11 78 12 70 20 60; olive 76 58 84 59 94 56 98 50 94 44 84 41 76 42; olive 22 53 22 53 8 50 8 50 22 47 22 47; "
        "bottle 16 50 22 66 38 76 56 76 72 66 80 50 72 34 56 24 38 24 22 34; lime/! 42 58 54 58 60 50 54 42 42 42 36 50; lime/! 63 50 69 60 76 51 76 49 69 40; lime/! 33 50 26 60 20 51 20 49 26 40; sage/!y 42 61 54 61 59 71 48 74 37 71; sage/!y 57 60 62 53 68 62 62 69; "
        "sage/!y 39 60 34 53 27 62 34 69; black/oy 91 54.5 1.7 7",
    "sun": "coral/* 50 50 16 49 30 .25; yellow/* 50 50 15 41 30 .25; orange/o 50 50 30 22; yellow/o 50 50 26 22; terracotta/x 34 56 34 56 40 60 46 56 46 56 40 57.5; coral/ox 34 46 4 9; terracotta 34 42 34 42 42 34 50 32 58 34 66 42 66 42 58 37 50 35.5 42 37; "
        "terracotta 49 54 49 54 46 45 50 43.5 54 45 54 45 50 46",
    "wave": "blue 1 8 1 8 1 40 1 40 12 62 30 78 50 82 64 74 68 62 62 54 54 56 54 56 58 64 52 68 44 62 42 50 50 38 66 30 84 28 99 32 99 32 99 8 99 8; sky 1 8 1 8 1 24 1 24 16 48 30 60 40 66 40 66 34 50 38 38 50 27 68 20 86 19 99 22 99 22 99 8 99 8; "
        "navy 1 8 1 8 1 14 1 14 22 20 46 16 70 11 99 14 99 14 99 8 99 8; white 4 51 4 51 14 68 30 82 50 88 66 82 75 70 74 60 74 60 69 64 69 64 70 55 64 47 64 47 62 55 62 55 54 50 54 50 55 57 60 60 61 66 56 73 46 75 32 70 18 60; "
        "white 44 34 44 34 54 30 66 26 66 26 56 26 46 29; white 72 25 72 25 82 24 92 26 92 26 82 21 74 22; white/o 80 76 2.2 7; white/o 85 66 1.6 7; white/o 74 84 1.6 7",
    "parrot": "brown/! 2 23 98 17 98 12 2 17; navy 44 30 44 30 36 12 34 1 34 1 42 4 50 2 50 2 54 16 58 32 58 32; red 46 30 46 30 42 14 41 4 41 4 47 8 52 20 54 32; red 52 97 64 95 72 86 71 74 68 62 68 46 62 30 52 20 42 26 36 42 36 60 40 74 40 88; "
        "royal 38 66 48 66 58 54 60 38 54 20 46 10 46 10 40 22 34 36 32 52; yellow 37 66 46 67 56 57 58 48 50 50 42 48 34 52; green 35 53 44 50 54 51 58 46 56 38 48 41 40 39 33 43; white 57 90 66 90 72 84 70 76 62 74 56 80; "
        "umber 70 88 70 88 80 84 84 74 80 64 80 64 77 71 71 74 71 74; umber 70 73 76 70 74 64 74 64 69 67; black/o 63 84 2.6 8; umber/! 50 24 54 24 54 15 50 15; umber/! 57 23 61 23 61 14 57 14",
    "lobster": "red/!x 44 74 30 84 12 98 10 96 28 81 42 70; red/!x 58 66 70 73 82 62 81 61 70 70 58 63; red/!x 58 59 72 68 84 57 83 56 72 65 58 56; red/!x 58 52 71 60 83 49 82 48 71 57 58 49; red/!x 58 46 68 51 79 42 78 41 68 48 58 43; "
        "red 42 76 50 84 58 76 61 64 60 52 50 46 40 52 39 64; oxblood/! 41 48 59 48 58 41 42 41; red/! 42 42 58 42 57 35 43 35; oxblood/! 43 35.5 57 35.5 56 29 44 29; red/! 44 29.5 56 29.5 55 23 45 23; oxblood/! 45 23.5 55 23.5 54 18 46 18; "
        "red/x 46 18 46 18 30 12 26 3 38 2 48 12; red 46 18 46 18 42 2 50 0 58 2 54 18 54 18; orange 45 74 50 78 55 74 56 64 50 60 44 64; black/ox 45 79 1.8 7",
    "palm": "sand 4 6 20 13 44 16 70 13 94 6 70 3 30 3; brown 44 13 44 13 48 34 46 52 40 66 40 66 46 68 46 68 53 52 55 34 53 13 53 13; bottle 43 68 43 68 28 78 12 74 2 58 2 58 14 64 28 66; green 43 68 43 68 34 88 18 94 6 88 6 88 20 84 34 74; "
        "bottle 43 68 43 68 50 90 64 98 78 94 78 94 64 88 52 76; green 43 68 43 68 62 82 80 80 92 66 92 66 78 70 60 70; bottle 43 68 43 68 60 68 76 58 80 42 80 42 70 52 56 60; green 43 68 43 68 28 64 18 52 16 38 16 38 26 48 36 58; umber/o 41 64 3.4 8; umber/o 47 65 3.4 8; "
        "umber/o 44 60.5 3.2 8",
    "anchor": "navy/o 50 91 8 14; -/o 50 91 4.4 12; navy/! 46.5 84 53.5 84 55 16 45 16; navy 27 78 27 78 27 72 27 72 50 73.5 73 72 73 72 73 78 73 78 50 76.5; navy/ox 26 75 3.6 8; "
        "navy 50 3 50 3 30 8 16 22 10 38 10 38 4 34 4 34 9 50 9 50 23 41 23 41 16.5 40 16.5 40 24 26 36 18 50 15 64 18 76 26 83.5 40 83.5 40 77 41 77 41 91 50 91 50 96 34 96 34 90 38 90 38 84 22 70 8; straw 43 64 43 64 58 58 62 52 62 52 58 54 43 59 43 59; "
        "straw 38 46 38 46 42 42 57 36 57 36 57 41 57 41 44 47; straw 43 30 43 30 58 24 66 14 66 14 69 16 69 16 60 29 43 35 43 35",
    "crab": "red/x 30 52 30 52 16 60 10 74 10 74 15 75 15 75 20 64 32 57 32 57; red/x 13 72 13 72 4 78 3 92 12 98 12 98 10 86 10 86 20 96 20 96 24 84 18 74; red/!x 30 44 14 48 4 36 6 35 15 44 30 40; red/!x 32 38 17 38 8 24 10 23 18 34 34 34; "
        "red/!x 36 33 24 28 18 12 20 12 27 25 39 29; red 50 64 68 62 80 52 80 46 70 34 50 29 30 34 20 46 20 52 32 62; coral 50 60 64 58 72 52 66 48 50 50 34 48 28 52 36 58; red/!x 41 60 44 60 43 72 40 72; white/ox 41.5 74 4 9; black/ox 42 74.5 2 7; "
        "oxblood 40 41 40 41 50 36 60 41 60 41 50 38.5",
    "marlin": "navy 2 62 2 62 30 57 50 62 70 58 86 46 86 46 84 42 84 42 66 42 46 44 28 50; white 16 58 16 58 30 51 48 45 68 43 84 43 84 43 66 46 46 50 30 55; navy 30 57 30 57 34 80 42 88 42 88 44 74 52 68 66 60 66 60 50 62; "
        "navy 84 46 84 46 92 62 99 70 99 70 94 48 94 48 96 30 92 20 92 20 86 32 84 42 84 42; navy 36 48 36 48 42 32 50 28 50 28 48 38 44 46 44 46; sky 30 55 30 55 48 58 68 54 84 45 84 45 68 51 48 54; white/o 25 56.5 2.2 8; black/o 25 56.5 1.2 6",
    "sail": "white 52 20 52 20 50 60 46 96 46 96 74 66 86 24 86 24 70 20; coral/! 51.3 52 74.5 60 79 48.5 51.7 40; white 43 22 43 22 43 60 41 86 41 86 24 56 14 26 14 26 28 21; brown/! 46 12 49.5 12 47.5 98 46 98; red 6 16 6 16 50 13 96 18 96 18 88 6 78 2 22 2 12 6; "
        "white/! 8 13.5 50 10.5 94 15 93 12.5 50 8 9.5 11",
    "glass": "sky/! 22 82 78 82 64 6 36 6; lime/! 26 66 74 66 64.5 9 35.5 9; white/! 34 62 48 64 50 50 37 48; white/! 52 56 65 52 62 40 50 43; white/! 40 44 52 40 48 28 38 32; red/! 56 98 60 97 50 20 46 20; green/o 74 84 14 16; lime/o 74 84 11.5 16; "
        "green/! 74 84 62 82 62 86; green/! 74 84 86 82 86 86; green/! 74 84 72 96 76 96; green/! 74 84 72 72 76 72",
    "dog": "black/x 30 72 30 72 20 92 24 98 24 98 36 92 44 80 44 80; black 50 84 66 80 74 64 70 44 62 26 50 20 38 26 30 44 26 64 34 80; brown/x 37 66 37 66 42 70 47 64 46 58 46 58 40 58; white/ox 42 62 2.4 7; brown 40 46 50 54 60 46 62 32 50 24 38 32; "
        "black 43 48 50 50 57 48 54 41 50 39 46 41; oxblood/! 38 34 62 34 56 24 44 24; white/!x 40 34.5 45 34.5 42.5 27; white/!x 46 34.5 49.5 34.5 48 30",
    "shrimp": "coral 24 66 24 66 40 76 60 74 76 60 80 40 72 24 58 18 58 18 56 26 64 34 64 46 54 54 40 54 28 58; oxblood/! 42 75.5 45 76 43 54 40.5 54; oxblood/! 57 74.5 60 74 53 54.5 50.5 54.5; oxblood/! 71 65 73 63 61 50 59 52; oxblood/! 79 47 79.5 44 64.5 42 64 44; "
        "oxblood/! 76.5 31 75 28.5 63 34 63.5 36; coral 58 24 58 24 44 24 34 14 34 14 46 12 58 18 58 18; coral 58 20 58 20 50 10 50 2 50 2 60 8 64 18 64 18; coral/! 26 64 8 62 26 60; coral/! 26 66 12 86 40 96 41 95 15 85 28 67; coral/! 40 55 32 40 34 40 44 55; "
        "coral/! 48 55 42 40 44 40 52 55; black/o 29 64 2 7",
    "pelican": "brown/! 6 8 94 8 94 2 6 2; brown/! 40 28 44 28 44 8 40 8; brown/! 50 28 54 28 54 8 50 8; tan 22 20 22 20 30 40 44 56 56 60 64 52 66 38 58 26 44 22; brown 22 20 22 20 20 32 32 50 46 54 56 46 54 34 40 30; "
        "white 50 52 50 52 58 64 54 78 56 90 64 96 72 92 72 84 66 78 68 64 66 48 66 48; yellow 60 95 66 97 72 92 72 84 64 86; orange 70 88 70 88 84 70 98 52 98 52 84 58 72 66 67 76 67 76; straw 70 88 70 88 84 72 98 52 98 52 82 66 68 80 68 80; black/o 67 89 1.6 7",
    "bolt": "black/! 62 99 22 46 46 46 34 1 78 58 52 58",
    "swimmer": "black/o 70 84 8 12; black/! 62 78 30 62 10 66 8 61 30 54 46 44 30 24 34 20 56 38 62 52 86 34 90 38 70 64",
    "manatee": "grey 4 46 4 46 10 60 26 68 48 70 66 64 80 54 80 54 92 64 98 62 98 62 96 48 98 34 98 34 90 34 80 46 64 40 44 34 24 34 10 38; slate 30 42 30 42 26 26 32 16 32 16 42 24 44 38; silver 4 46 4 46 9 55 17 54 17 44 10 39; black/o 21 58 1.8 7",
    "pineapple": "green 50 62 50 62 34 74 28 92 28 92 40 82 50 99 50 99 60 82 72 92 72 92 66 74 50 62; yellow 50 66 64 60 70 40 64 14 50 4 36 14 30 40 36 60; mustard/!x 36 58 34 52 68 20 70 26; mustard/!x 44 64 38 60 69.5 32 69.5 40; mustard/!x 31 44 31 37 58 8 64 12",
    "isles": "#d8c894 16.4 28 15.2 30.1 12 29.9 9.1 29.9 7 28 9.5 26.4 12 25.5 14.7 26.2; #d8c894 30.7 39 27.4 41.5 23 41.6 18.5 41.6 16.8 39 18.3 36.3 23 35.9 26.4 37.1; #d8c894 46 47 41.1 49.1 37 50 31.1 50.1 29.9 47 32.1 44.5 37 43.8 41.8 44.5; "
        "#d8c894 38.3 31 37.2 32.4 35 33.3 32 32.9 32.3 31 32.9 29.6 35 28.3 37.3 29.5; #d8c894 56.4 42 57.2 45.3 52 46.1 48.4 44.3 46 42 47.9 39.4 52 37.5 56 39.5; #d8c894 66 31 65.1 33.3 62 34.4 60 32.5 57.9 31 58.4 28.3 62 28.4 64.7 29; "
        "#d8c894 82.9 42 78.9 45.1 73 45.8 67.5 44.9 65.3 42 66 38.3 73 38.2 77.3 39.7; #d8c894 92.2 52 89.9 53.2 88 54.5 85.2 53.8 84.2 52 85.5 50.3 88 50.2 91 50",
}


def drawing(name, swap=None):
    """One of DRAWN as coloured layers, 1 wide and 1 high, standing on 0. swap={'red': 'blue'} changes its paints."""
    return shapes(DRAWN[name], swap)


# where things are ---------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def spots(sheet):
    """Every piece's corner in its picture, in dots from the top left: tall ones first, each as high up as it will go."""
    table, (wide, tall), out = CUT if sheet == "signs_cut" else PIECES, SIZE[sheet], {}
    sizes = {name: tuple(round(int(v) * FIT[sheet]) for v in what.split(None, 2)[:2]) for name, what in table.items()}
    low = np.zeros(wide // 8, int)                             # how far down each strip of 8 dots is filled
    for name, (w, h) in sorted(sizes.items(), key=lambda q: (-q[1][1], -q[1][0], q[0])):
        n = -(-(w + GAP) // 8)
        tops = np.lib.stride_tricks.sliding_window_view(low, n).max(1)
        k = int(tops.argmin())
        out[name] = (k * 8 + GAP // 2, int(tops[k]) + GAP // 2, w, h)
        low[k:k + n] = tops[k] + h + GAP
    if low.max() > tall:
        raise ValueError(f"{sheet} is {low.max() - tall} dots too tall")
    return out


def place(name):
    """A piece as left, bottom, right, top in its picture (0 to 1), its width and height in metres, and the stuff it is on."""
    sheet = "signs_cut" if name in CUT else "signs"
    (x, y, w, h), (wide, tall) = spots(sheet)[name], SIZE[sheet]
    metres, ends = float((CUT.get(name) or PIECES[name]).split(None, 3)[2]), ((x + .5) / wide, (x + w - .5) / wide)
    left, right = ends[::-1] if turned() else ends          # in a mirrored house it has to lie the wrong way round to read right
    return (left, 1 - (y + h - .5) / tall, right, 1 - (y + .5) / tall), metres, metres * h / w, "atlas_" + sheet


# drawing ------------------------------------------------------------------------------------------------------

class Card:
    """A piece while it is being drawn. Places are in dots from its top left.

    font,how x y cap paint words: writing about x, y, its capitals cap high. how: l or r begins or ends at x, t turned, w no wider than, a arched,
    e outlined and s with a shadow (paint:dots). rows is a price list, keys are buttons. In box r is how round and o how thick a line, in art x mirrors.
    """

    def __init__(self, w, h, ground):
        from PIL import Image, ImageDraw
        self.size, self.ground, self.bolted = (w * S, h * S), ground, []
        self.im = Image.new("RGB", self.size, ground)
        self.d = ImageDraw.Draw(self.im)

    def obey(self, orders):
        for order in filter(str.strip, orders.replace(" |", "|").split(";")):
            head, *rest = order.split()
            what, *how = head.split(",")
            n = next((k for k, v in enumerate(rest) if not v.lstrip("-").replace(".", "", 1).isdigit()), len(rest))
            how, rest = {"font": how[0] if how else "", **{k[0]: k[1:] for k in how}}, [float(v) for v in rest[:n]] + rest[n:]
            if hasattr(self, what):
                getattr(self, what)(how, *rest)
            elif "|" in order:
                self.obey(order.replace("|", ";"))
            else:
                self.words(what, how, *rest)

    def words(self, font, how, x, y, cap, paint, *words):
        letters = lay(" ".join(words), font, cap, arch=float(how.get("a") or 0), fine=max(.002, .25 / cap / S))
        wide = size_of(letters)[0]
        letters = moved(letters, wide / 2 * (("l" in how) - ("r" in how)), turn=float(how.get("t") or 0), size=min(1, float(how.get("w") or wide) / wide))
        (edge, fat), (far, off) = (((how.get(k) or ":0") + ":1").split(":")[:2] for k in "es")
        under = [(far, moved(letters, float(off), -float(off)))] * bool(far) + [(edge, grown(letters, float(fat) / 2))] * bool(edge)
        self.layers(under + [(paint, letters)], x, y)
        return wide

    def layers(self, layers, x, y, size=1.):
        """Coloured shapes with y up, standing on x, y. Holes show what is underneath."""
        from PIL import Image, ImageDraw
        for paint, loops in [(paint, word) for paint, letters in layers for word in letters]:
            loops = sorted([(q * (size, -size) + (x, y)) * S for q in loops], key=lambda q: -abs(area(q)))
            every = np.concatenate(loops).astype(int)
            low = every.min(0)
            mask = Image.new("L", tuple((np.ptp(every, 0) + 2).tolist()), 0)
            for q in loops:
                ImageDraw.Draw(mask).polygon((q - low).ravel().tolist(), fill=0 if area(q) > 0 else 255)
            self.im.paste(_hex(self.ground if paint == "-" else paint), tuple(low.tolist()), mask)

    def art(self, how, name, x, y, size, *swap):
        flip, size = -1 if "x" in how else 1, float(size)
        layers = [(p, moved([[((q - (0, .5)) * (flip, 1))[::flip] for q in w] for w in letters], turn=float(how.get("t") or 0)))
                  for p, letters in drawing(name, dict(s.split("=") for s in swap))]
        edge, _, fat = how.get("e", "").partition(":")
        layers = [(edge, grown(letters, float(fat) / size / 2)) for _, letters in layers if edge] + layers
        self.layers(layers, float(x), float(y) - size / 2, size)

    def box(self, how, x0, y0, x1, y1, paint):
        line = round(float(how.get("o") or 0) * S)
        self.d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], float(how.get("r") or 0) * S, **(dict(outline=_hex(paint), width=line) if line else dict(fill=_hex(paint))))

    def dot(self, how, x, y, r, paint):
        self.d.ellipse([v * S for v in (x - r, y - r, x + r, y + r)], fill=_hex(paint))

    def poly(self, how, paint, *v):
        self.d.polygon([float(a) * S for a in v], fill=_hex(paint))

    def rows(self, how, x0, x1, y, step, cap, paint, *words):
        for k, row in enumerate(" ".join(words).split("|")):
            (name, _, price), at = row.strip().partition(": "), y + k * step
            a, b = self.words(how["font"], dict(l=""), x0, at, cap, paint, name), self.words(how["font"], dict(r=""), x1, at, cap, paint, price)
            for x in np.arange(x0 + a + 7, x1 - b - 5, 6):
                self.dot({}, x, at + cap * .45, .9, paint)

    def keys(self, how, x0, y0, across, down, dx, dy, w, h, paint, *labels):
        for k, label in enumerate(labels):
            x, y = x0 + k % across * dx, y0 + k // across * dy
            self.box(dict(r=4), x + 2, y + 3, x + w + 2, y + h + 3, "black")
            self.box(dict(r=4), x, y, x + w, y + h, paint)
            self.words(how["font"], {}, x + w / 2, y + h / 2, h * .5 if len(label) < 3 else 12, how.get("i", "black"), label)

    def print(self, how, x0, y0, x1, y1, step):
        """Small print that nobody will read."""
        for k, y in enumerate(np.arange(y0, y1, step)):
            ends = x0 + np.cumsum(7 + 17 * np.abs(np.sin(np.arange(60) * 2.1 + k * 3.3)))
            for a, b in zip([x0, *ends], ends[ends < (x1 if k % 7 < 6 else (x0 + x1) / 2)]):
                self.box({}, a, y, b - 3, y + step * .34, "#55524c")

    def bolts(self, how, inset, n=4):
        """Screw heads: 4 in the corners, 2 in the middle above and below, or 1 on either side at the top."""
        a, w, h = inset, self.size[0] / S, self.size[1] / S
        self.bolted = {4: [(a, a), (w - a, a), (a, h - a), (w - a, h - a)], 2: [(w / 2, a), (w / 2, h - a)], 1: [(a * 2, a), (w - a * 2, a)]}[int(n)]
        for x, y in self.bolted:
            for off, r, paint in ((.8, 6, "#3a3a38"), (0, 5, "#8b8984"), (-.9, 2.6, "#b9b7b0")):
                self.dot({}, x + off, y + off, r, paint)

    def grid(self, how, x, y, w, h, rows):
        """A flag in squares: rows from the top, split by /, one letter for each paint."""
        for j, row in enumerate(rows.split("/")):
            a, b = w / len(row), h / (rows.count("/") + 1)
            for i, c in enumerate(row):
                self.box({}, x + i * a, y + j * b, x + (i + 1) * a, y + (j + 1) * b, dict(b="royal", w="white", r="#b9382c", y="yellow", k="black")[c])

    def swell(self, how, x0, x1, y, high, waves, paint, thick=3):
        x = np.linspace(x0, x1, 90)
        z = y + high * np.sin((x - x0) / (x1 - x0) * 2 * math.pi * waves) * (1 + .3 * np.sin(x * .03))
        self.d.line([(a * S, b * S) for a, b in zip(x, z)], fill=_hex(paint), width=round(float(thick) * S), joint="curve")


# wearing: every kind takes a piece's colours, chances and screws, and gives back colours, heights and roughness ------

def _lumps(h, w, size, r, wide=1.):
    """Blotches about so many dots across, spread evenly from 0 to 1."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    k = max(1, int(size / 8)) if h > 1 else 1
    a = gaussian_filter(r.random((h // k + 1, w // k + 1)).astype(np.float32), (size / k / 2.4, size * wide / k / 2.4), mode="wrap")
    return spread(np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC)))


def _scan(scan, what, h, w, r):
    a = np.roll(one(scan, what, 1024), r.integers(0, 1024, 2), (0, 1))
    return np.tile(a if a.ndim == 2 or what == "Color" else a[..., 0], (2, 2) + (1,) * (what == "Color"))[:h, :w]


def _rim(h, w):
    """Dots to the nearest edge."""
    y, x = np.ogrid[:h, :w]
    return np.minimum(np.minimum(y, h - 1 - y), np.minimum(x, w - 1 - x)).astype(np.float32)


def _ramp(a, low, high):
    return np.clip((a - low) / (high - low), 0, 1)


def _over(c, paint, how):
    return c + (paint - c) * how[..., None]


def _faded(c, how, pale=.4):
    """Bleached by the sun: paler and greyer."""
    return _over(c, (c @ EYE)[..., None] * (1 - pale) + pale * np.array((.95, .94, .88)), how)


def _paper(c, r, bolted):
    """Bleached, rained on, and some of it folded."""
    h, w = c.shape[:2]
    damp, fine = _lumps(h, w, 110, r), _lumps(h, w, 9, r)
    mark = .13 * _ramp(damp, .6, 1) + .2 * np.exp(-((damp - .62) / .008) ** 2) * fine + .17 * np.exp(-_rim(h, w) / 6) * damp
    y, x = np.ogrid[:h, :w]
    fold = np.maximum(np.exp(-((y - h * r.choice((.5, .34, -9))) / 1.3) ** 2), np.exp(-((x - w * r.choice((.5, -9))) / 1.3) ** 2)) * fine
    c = _over(_faded(c, .16 + .24 * _lumps(h, w, 200, r)) * (1 - mark[..., None] * (.5, .7, .95)), .93, fold * .4)
    return c, 1.6 * _lumps(h, w, 40, r) + .2 * _scan("Paper001", "Displacement", h, w, r) - 1.2 * fold, .8 + .1 * fine


def _metal(c, r, bolted):
    """Enamel on sheet, rusting from its edges and screws and running down."""
    h, w = c.shape[:2]
    y, x = np.ogrid[:h, :w]
    near = np.exp(-np.minimum.reduce([_rim(h, w)] + [np.hypot(x - a, y - b) - 3 for a, b in bolted]) / 8)
    fine = spread(.5 * _lumps(h, w, 16, r) + .3 * _lumps(h, w, 5, r) + .2 * _lumps(h, w, 2.5, r))
    gone = _ramp(fine, .98 - .42 * near, 1 - .42 * near)
    run, column, thin_ = np.empty((h, w), np.float32), np.zeros(w, np.float32), _lumps(1, w, 4, r)[0] ** 2
    for k in range(h):
        run[k] = column = np.maximum(column * .985, gone[k] * thin_)
    c = _faded(c, .12 + .26 * _lumps(h, w, 140, r)) * (1 - .6 * run[..., None] * (.2, .55, .85)) * (1 - .5 * soften(gone, 2.5)[..., None] * (.3, .6, .8))
    return _over(c, natural(_scan("Rust003", "Color", h, w, r), 1.5), gone), 1.5 * _lumps(h, w, 90, r) - 1.1 * gone, .38 + .5 * gone + .1 * fine


@functools.lru_cache(None)
def _stripped():
    """Where old paint leaves a board first, and the board under it."""
    a, b, c = (one(f"PaintedWood009{k}", "Color", 1024) for k in "ABC")
    gone = np.clip(((b - a) * (c - a)).sum(-1) / np.maximum(((c - a) ** 2).sum(-1), 1e-3), 0, 1)
    return spread(soften(gone, 1.2) + .3 * soften(gone, 9)), natural(c, .72, .55)


def _wood(c, r, bolted):
    """Paint on boards, lost along the grain and at the seams."""
    h, w = c.shape[:2]
    slide = r.integers(0, 1024, 2)
    gone, bare = (np.roll(a, slide, (0, 1))[:h, :w] for a in _stripped())
    step = h / max(2, round(h / 120))
    y = np.arange(h)[:, None] + 2.5 * _lumps(1, w, 200, r)
    seam = np.abs((y + step / 2) % step - step / 2)
    gone = _ramp(gone + .3 * np.exp(-seam / 6) + .3 * np.exp(-_rim(h, w) / 8), .94, .98)
    grain, line = (bare @ EYE) / float((bare @ EYE).mean()), np.exp(-(seam / 1.3) ** 2)
    tone = (.93 + .12 * r.random(9))[(y // step).astype(int) % 9] * (.75 + .25 * grain)
    return _over(_faded(c * tone[..., None], .3 * _lumps(h, w, 90, r)), bare, gone) * (1 - .8 * line[..., None]), 1.2 * grain - .8 * gone - 4 * line, .6 + .3 * gone


def _chalk(c, r, bolted):
    """Chalk with its grain, over what was written there last week."""
    h, w = c.shape[:2]
    ground = c[3, 3].copy()
    ink, tooth = c - ground, _ramp(_lumps(h, w, 2.2, r), .08, .5)[..., None]
    ghost = soften(np.roll(ink, (h // 3, -w // 6), (0, 1)), 2.5)
    return ground + ink * (.4 + .6 * tooth) + ghost * .13 + .28 * _scan("SurfaceImperfections003", "Opacity", h, w, r)[..., None], np.zeros((h, w)), np.full((h, w), .9)


def _plastic(c, r, bolted):
    """Yellowed, scuffed, black where hands and rain get to."""
    h, w = c.shape[:2]
    scuff, dirt = _scan("Scratches004", "Opacity", h, w, r), .65 * _lumps(h, w, 90, r) + .35 * _lumps(h, w, 9, r)
    mark = .4 * np.exp(-_rim(h, w) / 9) * (.4 + dirt) + .3 * _ramp(dirt * np.arange(h)[:, None] / h, .35, 1)
    return _over(_faded(c, .12 + .2 * _lumps(h, w, 150, r), .3) * (1 - mark[..., None] * (.75, .85, 1)), .9, scuff * .3), .8 * _lumps(h, w, 60, r), .3 + .5 * mark + .2 * scuff


def _cloth(c, r, bolted):
    """Bleached towards the flying end, a little stained."""
    h, w = c.shape[:2]
    weave, mark = _scan("Fabric081C", "Displacement", h, w, r), .14 * _ramp(_lumps(h, w, 110, r), .5, 1)
    c = _faded(c, .1 + .35 * np.linspace(0, 1, w)[None] * np.ones((h, 1)), .5) * (.9 + .2 * (weave - weave.mean()))[..., None]
    return c * (1 - mark[..., None] * (.5, .7, 1.)), .5 * weave + 1.4 * _lumps(h, w, 50, r), np.full((h, w), .88)


KINDS = dict(paper=_paper, metal=_metal, wood=_wood, chalk=_chalk, plastic=_plastic, cloth=_cloth, sticker=_plastic, scrap=_paper,
             spray=lambda c, r, bolted: (c * (.88 + .16 * _lumps(*c.shape[:2], 25, r))[..., None], np.zeros(c.shape[:2]), np.full(c.shape[:2], .75)))


def _ragged(kind, clear, r):
    """How a piece with clear parts has lost its edge."""
    h, w = clear.shape
    fine, rim = _lumps(h, w, 3, r), np.arange(w)[::-1][None]
    if kind == "cloth":
        return clear * _ramp(rim - 9 * _lumps(h, w, 14, r, 5.) - 3 * fine, 0, 1.5)
    if kind == "spray":
        return np.maximum(clear * _ramp(_lumps(h, w, 30, r) + fine * .5, .04, .2), np.clip(soften(clear, 3) * 1.6 * (fine > .8), 0, 1))
    return _ramp(soften(clear, 3) - .45 * (_lumps(h, w, 9, r) * .6 + fine * .4), .2, .3) * clear * _ramp(_lumps(h, w, 16, r) * .7 + .3 * fine, .05, .09)


def _piece(name, sheet):
    """One piece, drawn and worn: colours, heights, roughness, and how solid it is."""
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    head, _, orders = (CUT if sheet == "signs_cut" else PIECES)[name].partition(";")
    wide, high, _, kind, ground = head.split()
    size, r, views = spots(sheet)[name][2:], np.random.default_rng(zlib.crc32(name.encode())), []
    for paint in ("#000000", "#ffffff") if ground == "-" else (_hex(ground),):
        card = Card(int(wide), int(high), paint)
        card.obey(orders)
        views.append(np.asarray(card.im.resize(size, Image.LANCZOS), np.float32) / 255)
    clear = 1 - (views[-1] - views[0]).mean(-1)                # what looks the same on black and on white is paint
    c = views[0] / np.maximum(clear, .05)[..., None]
    if ground == "-":
        c = c[tuple(distance_transform_edt(clear < .6, return_distances=False, return_indices=True))]
    c, height, rough = KINDS[kind](np.clip(c, 0, 1), r, [(x * FIT[sheet], y * FIT[sheet]) for x, y in card.bolted])
    return c, height, rough, _ragged(kind, clear, r) if sheet == "signs_cut" else clear


def atlas(sheet):
    (wide, tall), g = SIZE[sheet], GAP // 2
    c, rest = np.full((tall, wide, 3), .5, np.float32), np.zeros((tall, wide, 3), np.float32)
    for name, (x, y, w, h) in spots(sheet).items():
        colour, *maps = _piece(name, sheet)
        where = slice(y - g, y + h + g), slice(x - g, x + w + g)
        c[where] = np.pad(colour, ((g, g), (g, g), (0, 0)), "edge")
        for k, a in enumerate(maps):
            rest[(*where, k)] = np.pad(a, g, "edge" if k < 2 else "constant")
    half = rest.reshape(tall // 2, 2, wide // 2, 2, 3).mean((1, 3))
    save(sheet, c, bumps(half[..., 0], .8), np.stack([half[..., 0] * 0 + 1, half[..., 1], half[..., 1] * 0], -1), rest[..., 2] if sheet == "signs_cut" else None)


def wallpaint(size=1024):
    """Paint on render. How solid it is says what goes first: patches, then the high spots."""
    r, high = np.random.default_rng(8), one("Plaster002", "Displacement", size)
    patch, fine = (spread(soften(r.random((size, size)).astype(np.float32), k)) for k in (34, 4))
    save("wallpaint", neutral(one("Plaster002", "Color", size), contrast=1.3), one("Plaster002", "NormalGL", size), packed("Plaster002", size, (.8, .96)),
         .5 + .5 * spread(.55 * patch + .25 * fine + .3 * (1 - spread(high if high.ndim == 2 else high[..., 0]))))


SETS = {"signs": lambda: atlas("signs"), "signs_cut": lambda: atlas("signs_cut"), "wallpaint": wallpaint}
