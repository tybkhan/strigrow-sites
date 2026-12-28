import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from client_math import plan


class ClientMathTests(unittest.TestCase):
    def test_clients_round_up_never_down(self):
        result = plan(target=70000, price=149, rate=62)
        self.assertEqual(result["per_client"], 9238)
        self.assertEqual(result["minimum_clients"], 8)
        self.assertEqual(result["clients"], 8)
        self.assertEqual(result["monthly"], 73904)
        self.assertEqual(result["surplus"], 3904)

    def test_exact_target_needs_no_extra_client(self):
        result = plan(target=10000, price=50, rate=100)
        self.assertEqual(result["clients"], 2)
        self.assertEqual(result["surplus"], 0)

    def test_buffer_adds_spare_clients(self):
        result = plan(target=70000, price=149, rate=62, buffer_clients=1)
        self.assertEqual(result["minimum_clients"], 8)
        self.assertEqual(result["clients"], 9)
        self.assertEqual(result["monthly"], 83142)

    def test_small_price_needs_many_clients(self):
        result = plan(target=70000, price=60, rate=62)
        self.assertEqual(result["clients"], 19)
        self.assertGreaterEqual(result["monthly"], 70000)

    def test_one_client_can_cover_a_small_target(self):
        result = plan(target=1000, price=149, rate=62)
        self.assertEqual(result["clients"], 1)

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            plan(target=0, price=149, rate=62)
        with self.assertRaises(ValueError):
            plan(target=70000, price=0, rate=62)
        with self.assertRaises(ValueError):
            plan(target=70000, price=149, rate=-1)
        with self.assertRaises(ValueError):
            plan(target=70000, price=149, rate=62, buffer_clients=-1)


if __name__ == "__main__":
    unittest.main()
