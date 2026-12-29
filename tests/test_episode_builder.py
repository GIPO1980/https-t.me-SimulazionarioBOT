import unittest



class EpisodeBuilderTests(unittest.TestCase):
    def setUp(self):
        self.report = {
            "ticker": "ENI.MI",
            "status": "CONFIRMED",
            "direction": "LONG",
            "as_of": "2026-11-28 09:30 Europe/Rome",
            "confirmations": ["chiusura sopra resistenza", "volume relativo 1.6x"],
            "missing_confirmations": [],
            "levels": {"entry": 16.25, "invalidation": 15.98, "target_1": 16.7},
            "evidence": {"volume": "1,6x la media", "timeframes": "Daily e 1H concordi"},
        }

    def test_confirmed_report_produces_grounded_script(self):
        result = build_scanner_voiceover(self.report, "GIPO")
        self.assertEqual(result["certainty"], "CONFERMATO")
        self.assertIn("16,250", result["text"])
        self.assertIn("chiusura sopra resistenza", result["text"])
        self.assertNotIn("probabilità", result["text"].lower())

    def test_developing_signal_is_not_spoken_as_confirmed(self):
        report = dict(self.report, status="DEVELOPING", missing_confirmations=["close above breakout level"])
        result = build_scanner_voiceover(report)
        self.assertEqual(result["certainty"], "NON_CONFERMATO")
        self.assertIn("non c'è un segnale direzionale sufficientemente confermato", result["text"])
        self.assertIn("close above breakout level", result["text"])

    def test_no_trade_does_not_invent_direction(self):
        report = dict(self.report, status="INSUFFICIENT", direction="NO_TRADE", confirmations=[], missing_confirmations=["volume"])
        result = build_scanner_voiceover(report)
        self.assertEqual(result["certainty"], "NON_CONFERMATO")
        self.assertNotIn("quadro è rialzista", result["text"])

    def test_invalid_direction_rejected(self):
        report = dict(self.report, direction="BUY NOW")
        self.assertTrue(validate_scanner_report(report))
        with self.assertRaises(ValueError):
            build_scanner_voiceover(report)

    def test_missing_prices_are_not_fabricated(self):
        report = dict(self.report, levels={})
        result = build_scanner_voiceover(report)
        self.assertNotIn("Ingresso indicativo", result["text"])
        self.assertNotIn("Primo obiettivo", result["text"])

    def test_zero_tituli_is_reserved_for_ermao_no_trade(self):
        report = dict(self.report, status="INSUFFICIENT", direction="NO_TRADE", confirmations=[])
        ermao = build_scanner_voiceover(report, character="ERMAO_VONTRY")
        self.assertIn('ErMao: "Zero tituli!"', ermao["text"])
        gipo = build_scanner_voiceover(report, character="GIPO")
        self.assertNotIn("Zero tituli", gipo["text"])

    def test_zero_tituli_not_used_for_directional_reports(self):
        result = build_scanner_voiceover(self.report, character="ERMAO_VONTRY")
        self.assertNotIn("Zero tituli", result["text"])
