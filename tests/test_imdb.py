"""Checks that the ids in torrents.db exist on IMDb."""
import gzip
import sqlite3
import unittest
import urllib.request
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "torrents.db"
DATASET = "https://datasets.imdbws.com/title.basics.tsv.gz"
# IMDb merges and removes titles over time, so a few unknown ids are tolerated.
MAX_UNKNOWN = 0.001


class ImdbTest(unittest.TestCase):
    def test_ids_exist(self):
        con = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
        ids = {i for i, in con.execute("SELECT DISTINCT imdb_id FROM torrents")}
        con.close()
        unknown = set(ids)
        with urllib.request.urlopen(DATASET, timeout=60) as response, \
                gzip.open(response, "rt", encoding="utf-8") as lines:
            for line in lines:
                unknown.discard(line.split("\t", 1)[0])
        self.assertLessEqual(len(unknown), len(ids) * MAX_UNKNOWN, f"unknown ids: {sorted(unknown)[:20]}")


if __name__ == "__main__":
    unittest.main()
