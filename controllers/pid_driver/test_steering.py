import unittest

from steering import LapCounter, Steering


class DrivingTests(unittest.TestCase):
    def test_bend(self):
        self.assertEqual(Steering(.05, 0, 0).drive(-8, .032, 6.28), (2.6, 3.4))

    def test_approach(self):
        driver = Steering(.05, 0, .002)
        driver.drive(20, .032, 6.28)
        left, right = driver.drive(10, .032, 6.28)
        self.assertLess(left, 3.5)
        self.assertGreater(right, 2.5)

    def test_limits_and_loss(self):
        driver = Steering(.05, .001, .002)
        for _ in range(500):
            self.assertEqual(driver.drive(80, .032, 6), (6, -1))
        self.assertEqual(driver.area, 0)
        self.assertEqual(driver.drive(None, .032, 6), (0, 0))
        self.assertEqual(driver.drive(0, .032, 6), (3, 3))

    def test_laps(self):
        counter = LapCounter()
        for _ in range(5):
            for point in [(.22, -.01), (.22, 0), (0, .36), (-.22, 0), (0, -.36)]:
                self.assertFalse(counter.crossed(*point))
            self.assertTrue(counter.crossed(.22, .001))


if __name__ == '__main__':
    unittest.main()
