from datetime import datetime, timezone
from email.utils import format_datetime

from market_news_context import (
    _PublicPreviewParser,
    collect_news_sources_context,
    format_news_sources_context,
)


def test_parser_reads_public_telegram_posts_and_links():
    html = """
    <div class="tgme_widget_message" data-post="economiciscenari/77">
      <div class="tgme_widget_message_text">
        Energia e inflazione: petrolio e gas
        <br><a href="https://example.org/story">Leggi l'articolo</a>
      </div>
    </div>
    """
    parser = _PublicPreviewParser()
    parser.feed(html)
    assert len(parser.posts) == 1
    assert parser.posts[0]["id"] == "77"
    assert "petrolio" in parser.posts[0]["text"].lower()
    assert "https://example.org/story" in parser.posts[0]["links"]


def test_report_shows_relevant_news_and_source_link_without_empty_feed_boilerplate():
    data = [{
        "name": "Scenari Economici",
        "handle": "economiciscenari",
        "url": "https://t.me/s/economiciscenari",
        "available": True,
        "posts": [{
            "headline": "Petrolio e inflazione: tensioni sull'offerta",
            "text": "Il prezzo del petrolio e del gas reagisce alle tensioni sull'offerta.",
            "url": "https://t.me/economiciscenari/77",
        }],
        "themes": [{"title": "Energia e inflazione",
                    "note": "Possibili effetti, da verificare."}],
    }, {
        "name": "Reuters",
        "handle": "reuters0bot",
        "url": "https://t.me/s/reuters0bot",
        "available": False,
        "posts": [],
        "themes": [],
        "reason": "Preview senza messaggi pubblici",
    }]
    report = format_news_sources_context(data)
    assert "https://t.me/economiciscenari/77" in report
    assert "Petrolio e inflazione" in report
    assert "Energia e inflazione" in report
    assert "Preview senza messaggi pubblici" not in report
    assert "Reuters" not in report


def test_unavailable_sources_produce_no_user_facing_block(monkeypatch):
    import market_news_context as module

    def fail(*args, **kwargs):
        raise RuntimeError("offline")

    monkeypatch.setattr(module.requests, "get", fail)
    result = collect_news_sources_context(timeout=0.01)
    assert len(result) == 3
    assert all(not item["available"] for item in result)
    assert all(item["posts"] == [] for item in result)
    assert format_news_sources_context(result) == ""


def test_rss_news_are_attributed_and_linked(monkeypatch):
    import market_news_context as module

    published = format_datetime(datetime.now(timezone.utc))
    xml = f"""<?xml version="1.0"?><rss><channel><item>
    <title>Reuters: energy company secures major contract</title>
    <link>https://www.reuters.com/markets/example</link>
    <description>Brief report on a new contract and market impact</description>
    <pubDate>{published}</pubDate><guid>story-1</guid>
    </item></channel></rss>""".encode()

    class Response:
        content = xml
        def raise_for_status(self):
            pass

    monkeypatch.setattr(module.requests, "get", lambda *a, **k: Response())
    feed = {
        "name": "Reuters via Google News",
        "url": "https://news.google.com/rss",
        "format": "rss",
        "aggregator": "Google News",
    }
    result = module._collect_rss(feed, 5)
    assert result["available"]
    assert result["posts"][0]["headline"] == "Reuters: energy company secures major contract"
    assert result["posts"][0]["url"] == "https://www.reuters.com/markets/example"
    report = module.format_news_sources_context([{**result, "themes": []}])
    assert "Google News" in report
    assert "attribuzione Reuters tramite aggregatore" in report
    assert "https://www.reuters.com/markets/example" in report
