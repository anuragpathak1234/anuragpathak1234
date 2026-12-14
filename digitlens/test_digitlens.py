"""Run with python -m unittest -v from the digitlens directory."""
import json
import unittest
from pathlib import Path

import numpy as np
from sklearn.neighbors import KNeighborsClassifier

from build_demo import build
from digitlens import K, classify, load_split, shift, squared_distances
from evaluate import experiment

ROOT = Path(__file__).parent


class DigitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images, cls.labels, cls.train, cls.test = load_split()

    def test_split_is_complete_and_disjoint(self):
        self.assertEqual((len(self.train), len(self.test)), (1437, 360))
        ids = np.concatenate((self.train, self.test))
        np.testing.assert_array_equal(np.sort(ids), np.arange(len(self.images)))
        seen = {x.tobytes() for x in self.images[self.train]}
        self.assertFalse(any(x.tobytes() in seen for x in self.images[self.test]))

    def test_shift_drops_ink_at_edges(self):
        a = np.zeros((8, 8), dtype=int)
        a[0, 0], a[0, 7] = 3, 7
        left, right = shift(a, -1), shift(a, 1)
        self.assertEqual((left.sum(), left[0, 6]), (7, 7))
        self.assertEqual((right.sum(), right[0, 1]), (3, 3))
        with self.assertRaises(ValueError):
            shift(a, 2)

    def test_distance_avoids_unsigned_overflow(self):
        a = np.zeros((1, 8, 8), dtype=np.uint8)
        b = np.full_like(a, 16)
        self.assertEqual(squared_distances(a, b)[0, 0], 64 * 16**2)

    def test_tie_rules_and_unique_neighbors(self):
        a = np.zeros((4, 8, 8), dtype=int)
        pred, ids, _ = classify(a[:1], a, np.array([9, 1, 6, 0]), align=True, k=3)
        np.testing.assert_array_equal(ids, [[0, 1, 2]])
        self.assertEqual(pred[0], 1)

    def test_invalid_k(self):
        for k in (0, 3):
            with self.assertRaises(ValueError):
                classify(self.images[:1], self.images[:2], self.labels[:2], k=k)

    def test_plain_model_matches_sklearn_on_clean_holdout(self):
        x = self.images.reshape(-1, 64)
        model = KNeighborsClassifier(n_neighbors=K, algorithm="brute")
        model.fit(x[self.train], self.labels[self.train])
        predicted, _, _ = classify(x[self.test], x[self.train], self.labels[self.train])
        np.testing.assert_array_equal(predicted, model.predict(x[self.test]))

    def test_one_pixel_example(self):
        x, y = self.images[self.train], self.labels[self.train]
        first = self.images[self.test[:1]]
        self.assertEqual(self.labels[self.test[0]], 5)
        for dx, aligned, expected in [(0, False, 5), (1, False, 9), (1, True, 5)]:
            pred, _, _ = classify(shift(first, dx), x, y, align=aligned)
            self.assertEqual(pred[0], expected)

    def test_saved_results_and_offline_page_are_current(self):
        report = experiment()
        self.assertEqual(report, json.loads((ROOT / "results.json").read_text()))
        self.assertEqual(build(report), (ROOT / "DigitLens.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
