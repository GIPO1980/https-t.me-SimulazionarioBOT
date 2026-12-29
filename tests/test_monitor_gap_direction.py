import unittest

import pandas as pd

from crypto_shadow.monitor import analyze


class SessionGapDirectionTests(unittest.TestCase):
    def test_session_gap_does_not_overwrite_ema_majority_direction(self):
        day_one = pd.date_range("2026-12-18T10:00:00Z", periods=20, freq="15min")
        day_two = pd.date_range("2026-12-19T10:00:00Z", periods=30, freq="15min")
        index = day_one.append(day_two)
        closes = [100.0 + i for i in range(20)] + [115.0 + i for i in range(30)]
        frame = pd.DataFrame(
            {
                "open": closes,
                "high": [x + 0.5 for x in closes],
                "low": [x - 0.5 for x in closes],
                "close": closes,
                "volume": [1000.0] * len(closes),
            },
            index=index,
        )

        report = analyze("TEST", frame)

        self.assertEqual(report["direction"], "LONG")
        self.assertEqual(report["votes"]["long"], 3)
        self.assertEqual(report["session_gap"]["direction"], "DOWN")


if __name__ == "__main__":
    unittest.main()
