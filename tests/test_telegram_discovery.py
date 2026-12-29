import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from telegram_discovery import _candidate_text, _keyboard, discovery_command


class TelegramDiscoveryPresentationTests(unittest.TestCase):
    def make_items(self, count):
        return [
            {
                "symbol": f"SYM{i}.MI",
                "display_name": f"Company {i}",
                "category": "EQUITY",
                "subtype": "Equity",
                "exchange": "MIL",
                "exchange_display": "Milan",
                "country": "Italy",
                "currency": "EUR",
                "metadata_status": "PROVIDER_METADATA_AVAILABLE",
                "classification_reason": "Yahoo quoteType",
            }
            for i in range(count)
        ]

    def test_all_provider_candidates_are_reachable_in_pages(self):
        items = self.make_items(19)
        first = _keyboard(items, 0).inline_keyboard
        second = _keyboard(items, 1).inline_keyboard
        third = _keyboard(items, 2).inline_keyboard
        self.assertEqual(len([r for r in first if r[0].callback_data.startswith("yd:s:")]), 8)
        self.assertEqual(len([r for r in second if r[0].callback_data.startswith("yd:s:")]), 8)
        self.assertEqual(len([r for r in third if r[0].callback_data.startswith("yd:s:")]), 3)
        selected = [
            int(button.callback_data.rsplit(":", 1)[1])
            for keyboard in (first, second, third)
            for row in keyboard
            for button in row
            if button.callback_data.startswith("yd:s:")
        ]
        self.assertEqual(selected, list(range(19)))

    def test_candidate_details_show_exact_symbol_venue_and_currency(self):
        text = _candidate_text(self.make_items(1)[0], 1)
        self.assertIn("SYM0.MI", text)
        self.assertIn("Milan", text)
        self.assertIn("Italy", text)
        self.assertIn("EUR", text)
        self.assertIn("PROVIDER_METADATA_AVAILABLE", text)


class TelegramDiscoverySideEffectTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_does_not_download_m5_bars(self):
        class Status:
            async def edit_text(self, *args, **kwargs):
                return None

            async def delete(self):
                return None

        class Message:
            async def reply_text(self, *args, **kwargs):
                return Status()

        update = SimpleNamespace(
            effective_chat=SimpleNamespace(type="private"),
            effective_user=SimpleNamespace(id=987654321),
            effective_message=Message(),
        )
        context = SimpleNamespace(
            args=["Stellantis"],
            user_data={},
        )
        yahoo_result = {
            "results": [{
                "symbol": "STLAM.MI",
                "display_name": "Stellantis",
                "category": "EQUITY",
                "exchange": "MIL",
                "exchange_display": "Milan",
                "currency": "EUR",
            }],
            "may_be_truncated": False,
            "retrieved_at_utc": "2026-12-21T00:00:00+00:00",
        }
        with patch("telegram_discovery.YahooDiscovery") as discovery, \
             patch("telegram_discovery.YahooFinanceClient") as m5_client, \
             patch("telegram_discovery._show_page", new_callable=AsyncMock) as show_page:
            discovery.return_value.search.return_value = yahoo_result
            await discovery_command(update, context)
            discovery.return_value.search.assert_called_once_with("Stellantis")
            m5_client.assert_not_called()
            show_page.assert_awaited_once()


    async def test_explicit_selection_fetches_m5_once_and_duplicate_click_does_not_refetch(self):
        from telegram_discovery import discovery_callback

        item = {"symbol": "ENI.MI", "display_name": "Eni S.p.A.",
                "exchange_display": "Milan", "category": "EQUITY", "currency": "EUR"}
        report = {
            "label": "Eni S.p.A.", "symbol": "ENI.MI", "status": "LONG", "direction": "LONG",
            "votes": {"long": 2, "short": 0, "pairs": {
                "2/4": {"vote": "LONG", "cross": "NONE"},
                "3/6": {"vote": "LONG", "cross": "CROSS_UP"},
                "4/8": {"vote": "NEUTRAL", "cross": "NONE"}}},
            "candle_open_utc": "2026-12-21T09:00:00+00:00", "price": 15.2,
            "rsi14": 61.0, "macd": 0.2, "atr14": 0.1, "volume_ratio": 1.4,
            "breakout": {"support": 15.0, "resistance": 15.4}, "warnings": []}
        fetch_calls = []
        def fetch_once(symbol):
            fetch_calls.append(symbol)
            return object()
        fake_client = SimpleNamespace(fetch=fetch_once)
        callback_query = SimpleNamespace(
            data="yd:s:0", answer=AsyncMock(), edit_message_text=AsyncMock(),
            message=SimpleNamespace(reply_text=AsyncMock()))
        update = SimpleNamespace(callback_query=callback_query,
                                 effective_chat=SimpleNamespace(type="private"))
        context = SimpleNamespace(user_data={
            "yahoo_discovery_candidates": [item],
            "yahoo_discovery_retrieved_at": "2026-12-21T09:05:00+00:00"})
        with patch("telegram_discovery.YahooFinanceClient", return_value=fake_client):
            with patch("telegram_discovery.analyze", return_value=report) as analyze_mock:
                await discovery_callback(update, context)
                await discovery_callback(update, context)

        self.assertEqual(fetch_calls, ["ENI.MI"])
        analyze_mock.assert_called_once()
        replies = callback_query.message.reply_text.await_args_list
        self.assertIn("Timeframe: M5", replies[0].args[0])
        self.assertIn("nessun secondo download M5", replies[1].args[0])


if __name__ == "__main__":
    unittest.main()
