import unittest
from motor_sim.model import MotorPair


class TestMotorPair(unittest.TestCase):
    def setUp(self):
        self.m = MotorPair()

    def test_idle(self):
        self.assertEqual(self.m.step(0.05, 0.05), (0, 0))

    def test_forward_ramp(self):
        self.m.command(0.5, 0, 0)
        self.assertEqual(self.m.step(0.05, 0.05), (50, 50))
        self.assertEqual(self.m.step(0.6, 0.55), (500, 500))

    def test_left(self):
        self.m.command(0.5, 0.4, 0)
        self.assertEqual(self.m.step(0.8, 0.8), (300, 700))

    def test_right(self):
        self.m.command(0.5, -0.4, 0)
        self.assertEqual(self.m.target, (700, 300))

    def test_reverse(self):
        self.m.command(-0.5, 0, 0)
        self.assertEqual(self.m.step(0.6, 0.6), (-500, -500))

    def test_limit(self):
        self.m.command(0, 3, 0)
        self.assertEqual(self.m.target, (-1000, 1000))

    def test_timeout(self):
        self.m.command(0.5, 0, 0)
        self.m.step(0.95, 0.95)
        self.assertEqual(self.m.step(1, 0.05), (450, 450))
        self.assertEqual(self.m.step(1.5, 0.5), (0, 0))

    def test_refresh(self):
        self.m.command(0.2, 0, 0)
        self.m.command(0.2, 0, 0.8)
        self.assertEqual(self.m.step(1.1, 0.3), (200, 200))

    def test_stop(self):
        self.m.command(0.1, 0, 0)
        self.m.step(0.2, 0.2)
        self.m.command(0, 0, 0.2)
        self.assertEqual(self.m.step(0.25, 0.05), (50, 50))

    def test_invalid(self):
        self.m.command(float('nan'), 1, 0)
        self.assertEqual(self.m.target, (0, 0))
        with self.assertRaises(ValueError):
            MotorPair(timeout=-1)
