#!/usr/bin/env python3
"""The fan-drawn road map of Leonida: streets, coast, footprints and names, in the game's own metres.

From OpenGTAMap (https://opengtamap.org, © OpenGTAMap contributors, Open Database License 1.0), file
`latest/leonida.geojson.gz` in https://github.com/mKenfenheuer/opengtamap-db. The game's own lists
have no streets, because the game keeps those in the ground. The two line up: half the game's street
lights stand within nine metres of a street's middle line.
"""
import gzip
import json

import numpy as np
from PIL import Image, ImageDraw

METRES = 111320.0          # the map's degrees are the game's metres divided by this
WIDTH = {"motorway": 12.0, "motorway_link": 7.5, "trunk": 12.0, "primary": 13.0, "primary_link": 7.0, "secondary": 11.0, "secondary_link": 7.0, "tertiary": 9.0,
         "residential": 8.0, "unclassified": 7.0, "service": 5.0, "pedestrian": 3.5, "track": 4.0, "path": 2.0, "rail": 3.4, "light_rail": 4.4, "monorail": 3.4}


def rings(shape):
    """Every line or outline of a shape. Holes come as they are."""
    kind, points = shape["type"], shape["coordinates"]
    if kind == "Point":
        return []
    lists = [points] if kind == "LineString" else points if kind in ("Polygon", "MultiLineString") else [ring for part in points for ring in part]
    return [np.array(ring, float)[:, :2] * METRES for ring in lists]


class Chart:
    def __init__(self, path):
        with gzip.open(path) as file:
            self.features = json.load(file)["features"]

    def shapes(self, key, *values):
        """[(notes, [rings])] of everything with that key, and one of the values if any are given."""
        return [(f["properties"], rings(f["geometry"])) for f in self.features if key in f["properties"] and (not values or f["properties"][key] in values)]

    def streets(self):
        """[(kind, on a bridge, points)]"""
        return [(notes["highway"], notes.get("bridge") == "yes", ring) for notes, lines in self.shapes("highway") for ring in lines
                if notes["highway"] in WIDTH and notes.get("area") != "yes" and len(ring) > 1]

    def rails(self):
        """[(kind, on a bridge, points)] of the railways, the metro and the people mover."""
        return [(notes["railway"], notes.get("bridge") == "yes", ring) for notes, lines in self.shapes("railway", "rail", "light_rail", "monorail") for ring in lines if len(ring) > 1]

    def squares(self):
        """Paved places drawn as areas."""
        return [lines for notes, lines in self.shapes("highway") if notes.get("area") == "yes"]

    def footprints(self):
        return [lines for _, lines in self.shapes("building") if lines]

    def marks(self):
        """[(name, east, north)] of the hotels, shops, stations and sights marked as points."""
        found = []
        for feature in self.features:
            notes = feature["properties"]
            if feature["geometry"]["type"] == "Point" and notes.get("name") and not {"place", "natural"} & set(notes) and notes.get("highway") is None:
                east, north = np.array(feature["geometry"]["coordinates"][:2]) * METRES
                found.append((notes["name"], float(east), float(north)))
        return found

    def places(self):
        """[(kind, name, east, north)]"""
        found = []
        for feature in self.features:
            notes = feature["properties"]
            if "place" in notes and "name" in notes and feature["geometry"]["type"] == "Point":
                east, north = np.array(feature["geometry"]["coordinates"][:2]) * METRES
                found.append((notes["place"], notes["name"], float(east), float(north)))
        return found


class Canvas:
    """Paints shapes onto a grid whose first row is the south edge."""

    def __init__(self, west, east, south, north, step, start=0):
        self.west, self.south, self.step = west, south, step
        self.picture = Image.new("L", (round((east - west) / step), round((north - south) / step)), start)
        self.pen = ImageDraw.Draw(self.picture)

    def spots(self, ring):
        return [tuple(p) for p in ((np.asarray(ring) - (self.west, self.south)) / self.step).tolist()]

    def area(self, lines, value, hole=None):
        """An outline filled in, its holes put back."""
        self.pen.polygon(self.spots(lines[0]), fill=value)
        for ring in lines[1:]:
            if hole is not None and len(ring) > 2:
                self.pen.polygon(self.spots(ring), fill=hole)

    def line(self, ring, value, wide):
        self.pen.line(self.spots(ring), fill=value, width=max(1, round(wide / self.step)), joint="curve")

    def grid(self):
        return np.array(self.picture)
