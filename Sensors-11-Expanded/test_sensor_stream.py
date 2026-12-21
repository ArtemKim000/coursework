import random
import unittest
from statistics import linear_regression
from data import generate_readings
from forecast import fit_linear, samples
from structures import ALGORITHMS, FenwickTree


class WindowTests(unittest.TestCase):
    def check_sequence(self, values, capacity):
        for name, cls in ALGORITHMS.items():
            window = cls(capacity)
            for i, value in enumerate(values):
                window.add(value)
                current = values[max(0, i-capacity+1):i+1]
                self.assertEqual(window.query(), (sum(current), max(current)),
                                 (name, capacity, i))

    def test_control(self):
        self.check_sequence([5, -2, 7, 7, 0, 12, -9], 3)

    def test_empty(self):
        for cls in ALGORITHMS.values():
            self.assertEqual(cls(3).query(), (0, None))

    def test_capacity_one(self):
        self.check_sequence([-10, 4, 0, -3], 1)

    def test_negative_values(self):
        self.check_sequence([-8, -3, -9, -5, -7], 4)

    def test_equal_values(self):
        self.check_sequence([7]*30, 5)

    def test_outgoing_maximum(self):
        self.check_sequence([99, 2, 3, 1, -2, 0], 3)

    def test_partial_window(self):
        self.check_sequence([3, -2, 8], 13)

    def test_many_wraps(self):
        self.check_sequence(list(range(-50, 100)), 7)

    def test_random_non_power_of_two(self):
        rng = random.Random(11)
        values = [rng.randrange(-1000, 1001) for _ in range(400)]
        for capacity in (2, 3, 13, 31, 32, 65):
            self.check_sequence(values, capacity)

    def test_invalid_capacity(self):
        for cls in ALGORITHMS.values():
            for capacity in (0, -1, 2.5, True):
                with self.assertRaises(ValueError):
                    cls(capacity)

    def test_fenwick_prefix_after_overwrite(self):
        tree = FenwickTree(5)
        for value in (8, -2, 4, 1, 5, -3, 7):
            tree.add(value)
            for end in range(6):
                self.assertEqual(tree.prefix_sum(end), sum(tree.values[:end]))
        for end in (-1, 6):
            with self.assertRaises(ValueError):
                tree.prefix_sum(end)

    def test_generator(self):
        self.assertEqual(generate_readings(30), generate_readings(30))
        self.assertNotEqual(generate_readings(30, 11), generate_readings(30, 12))
        with self.assertRaises(ValueError):
            generate_readings(0)

    def test_forecast_does_not_use_target(self):
        rows = samples([100, 200, 300, 900], 3)
        self.assertEqual(rows, [(3, 2.0, 9.0, 3.0)])

    def test_regression_against_library(self):
        rows = samples(generate_readings(100))
        own = fit_linear(rows)
        expected = linear_regression([r[1] for r in rows], [r[2] for r in rows])
        for a, b in zip(own, expected):
            self.assertAlmostEqual(a, b, places=10)

    def test_regression_invalid(self):
        for rows in ([], [(0, 2, 3, 0)], [(0, 2, 3, 0), (1, 2, 4, 0)]):
            with self.assertRaises(ValueError):
                fit_linear(rows)


if __name__ == "__main__":
    unittest.main()
