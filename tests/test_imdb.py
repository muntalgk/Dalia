"""Checks torrents.db against the public IMDb dataset."""
import gzip
import re
import sqlite3
import unittest
import urllib.request
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "torrents.db"
DATASET = "https://datasets.imdbws.com/title.basics.tsv.gz"
MOVIES = {"movie", "tvMovie", "video"}
TITLES = MOVIES | {"tvSeries", "tvMiniSeries", "tvSpecial", "short", "tvShort"}
SINGLE_WORKS = MOVIES | {"tvSpecial", "short", "tvShort", "tvEpisode"}
YEAR = re.compile(r"\(((?:19|20)\d\d)\)")

# IMDb merges, removes and reclassifies titles over time, so a few mismatches are tolerated.
MAX_MISMATCH = 0.001


class ImdbTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        con = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
        cls.rows = con.execute("SELECT imdb_id, name, season, episode FROM torrents").fetchall()
        con.close()
        ids = {r[0] for r in cls.rows}
        cls.titles = {}
        with urllib.request.urlopen(DATASET, timeout=60) as response, \
                gzip.open(response, "rt", encoding="utf-8") as lines:
            for line in lines:
                imdb_id, kind, _, _, _, year, _ = line.split("\t", 6)
                if imdb_id in ids:
                    cls.titles[imdb_id] = kind, int(year) if year.isdigit() else None

    def assertFew(self, bad, total):
        self.assertGreater(total, 0)
        self.assertLessEqual(len(bad), total * MAX_MISMATCH, f"{len(bad)} of {total}, first: {bad[:10]}")

    def test_ids_exist(self):
        self.assertFew([r for r in self.rows if r[0] not in self.titles], len(self.rows))

    def test_ids_are_movies_or_series(self):
        """Only specials without a number on IMDb may be under the id of an episode."""
        known = [r for r in self.rows if r[0] in self.titles]
        self.assertFew([r for r in known if self.titles[r[0]][0] not in TITLES], len(known))

    def test_single_works_have_no_season_or_episode(self):
        works = [r for r in self.rows if self.titles.get(r[0], (None,))[0] in SINGLE_WORKS]
        self.assertEqual([r for r in works if r[2] is not None or r[3] is not None], [])

    def test_movie_years_match(self):
        """The only year in brackets in a movie's name is within one year of its IMDb year."""
        checked, bad = 0, []
        for imdb_id, name, _, _ in self.rows:
            kind, year = self.titles.get(imdb_id, (None, None))
            found = set(YEAR.findall(name))
            if kind not in MOVIES or year is None or len(found) != 1:
                continue
            checked += 1
            if abs(int(found.pop()) - year) > 1:
                bad.append((imdb_id, year, name))
        self.assertFew(bad, checked)


if __name__ == "__main__":
    unittest.main()
