import unittest
from shipping import shipping_fee
class Existing(unittest.TestCase):
    def test_existing(self):
        for amount in (0, 1, 5999):
            for member in (False, True):
                self.assertEqual(shipping_fee(amount, member), 800)
if __name__ == "__main__":
    unittest.main()
