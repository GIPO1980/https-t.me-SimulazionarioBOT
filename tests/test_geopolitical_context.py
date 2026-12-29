from geopolitical_context import _ISPIParser, _classify, _headline, format_geopolitical_context


def test_parser_extracts_telegram_public_preview_message():
    html = """
    <div class="tgme_widget_message" data-post="ispionline/123">
      <div class="tgme_widget_message_text">
        🇪🇺 Budget UE, crescita e vincoli
        <br>Il bilancio europeo e la crescita restano sotto pressione.
      </div>
    </div>
    """
    parser = _ISPIParser()
    parser.feed(html)
    assert len(parser.posts) == 1
    assert parser.posts[0]["id"] == "123"
    assert "bilancio europeo" in parser.posts[0]["text"].lower()


def test_geopolitical_implications_are_conditional_and_traceable():
    posts = [{"text": "Tensioni a Hormuz e prezzo del petrolio. Dazi e commercio internazionale."}]
    result = _classify(posts)
    titles = [row[0] for row in result]
    assert "Energia e trasporti" in titles
    assert "Commercio e supply chain" in titles
    assert all(len(row[1]) > 20 for row in result)


def test_report_includes_source_post_and_inference_disclaimer():
    data = {"posts": [{"headline": "Crisi energetica", "text": "Petrolio e rotte marittime", "url": "https://t.me/s/ispionline/123"}],
            "implications": [("Energia", "Possibile impatto sui costi.", "petrolio")]}
    report = format_geopolitical_context(data)
    assert "https://t.me/s/ispionline/123" in report
    assert "né segnali di trading" in report
