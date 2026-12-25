"""Tests for delete_shp."""

import os
import tempfile
import unittest

import geopandas as gpd
from shapely.geometry import Point

from leafmap import common


class TestDeleteShp(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def path(self, *parts):
        return os.path.join(self.folder, *parts)

    def create(self, *names):
        for name in names:
            os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
            with open(self.path(name), "w") as f:
                f.write("x")

    def files(self):
        return sorted(
            os.path.relpath(os.path.join(root, name), self.folder).replace(os.sep, "/")
            for root, _, names in os.walk(self.folder)
            for name in names
        )

    def test_deletes_all_files_of_the_shapefile(self):
        gdf = gpd.GeoDataFrame({"id": [1]}, geometry=[Point(0, 0)], crs="EPSG:4326")
        gdf.to_file(self.path("roads.shp"))
        self.create("roads.shp.xml", "roads.sbn", "roads.qix", "roads.NAME.atx")
        self.assertIn("roads.dbf", self.files())
        common.delete_shp(self.path("roads.shp"))
        self.assertEqual(self.files(), [])

    def test_keeps_other_files_with_the_same_name(self):
        others = ["roads.csv", "roads.geojson", "roads.v2.dbf", "roads.v2.shp"]
        self.create("roads.shp", "roads.shx", "roads.dbf", *others)
        common.delete_shp(self.path("roads.shp"))
        self.assertEqual(self.files(), others)

    def test_keeps_files_in_subfolders(self):
        self.create("roads.shp", "roads.dbf", "backup/roads.shp", "backup/roads.dbf")
        common.delete_shp(self.path("roads.shp"))
        self.assertEqual(self.files(), ["backup/roads.dbf", "backup/roads.shp"])

    def test_brackets_in_the_name(self):
        self.create("roads[1].shp", "roads[1].dbf", "roads1.shp")
        common.delete_shp(self.path("roads[1].shp"))
        self.assertEqual(self.files(), ["roads1.shp"])

    def test_uppercase_extension(self):
        self.create("ROADS.SHP", "ROADS.DBF")
        common.delete_shp(self.path("ROADS.SHP"))
        self.assertEqual(self.files(), [])


if __name__ == "__main__":
    unittest.main()
