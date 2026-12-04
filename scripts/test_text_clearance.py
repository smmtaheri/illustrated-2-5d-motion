"""Focused geometric checks for text/card clearance."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine" / "scripts"))
from text_clearance import check_text_clearance
from guide_arrow import guide_arrow


class TextClearanceTests(unittest.TestCase):
    def test_guide_arrow_head_reveals_only_after_shaft_reaches_tip(self):
        shaft, head = guide_arrow('direction', (0, 0), (25, 0), (28, 18), (62, 20), start_s=.5, duration=.6)
        self.assertEqual(shaft['points'][-1], head['points'][1])
        self.assertEqual(shaft['reveal']['keys'][-1][0], head['alpha']['keys'][1][0])
        self.assertEqual(head['alpha']['keys'][1][1], 0)
        self.assertEqual(head['alpha']['keys'][-1], [1.1, 1])

    def test_label_inside_card_needs_padding_on_all_four_sides(self):
        self.assertTrue(check_text_clearance((15, 15, 70, 20), (0, 0, 100, 50), mode="inside", min_gap=10)["ok"])
        self.assertFalse(check_text_clearance((15, 15, 84, 20), (0, 0, 100, 50), mode="inside", min_gap=10)["ok"])

    def test_label_under_card_must_also_clear_visible_shadow(self):
        # Clear of the face but touching the shadow: the original failure case.
        self.assertFalse(check_text_clearance((20, 55, 60, 10), (0, 0, 100, 50), mode="outside", min_gap=3, obstacles=[(4, 5, 100, 50)])["ok"])
        self.assertTrue(check_text_clearance((20, 65, 60, 10), (0, 0, 100, 50), mode="outside", min_gap=3, obstacles=[(4, 5, 100, 50)])["ok"])

    def test_touching_or_clipped_text_fails_even_with_zero_minimum(self):
        self.assertFalse(check_text_clearance((0, 5, 20, 10), (0, 0, 100, 50), mode="inside", min_gap=0)["ok"])
        self.assertFalse(check_text_clearance((20, 50, 20, 10), (0, 0, 100, 50), mode="outside", min_gap=0)["ok"])

    def test_unknown_or_invalid_geometry_is_rejected(self):
        with self.assertRaises(ValueError):
            check_text_clearance((1, 1, -1, 3), (0, 0, 10, 10), mode="inside", min_gap=1)
        with self.assertRaises(ValueError):
            check_text_clearance((1, 1, 2, 3), (0, 0, 10, 10), mode="unknown", min_gap=1)


if __name__ == "__main__":
    unittest.main()
