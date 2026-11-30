from legal_compliance_mcp.text import extract_annex, extract_article, html_to_text, list_articles, page_text

EU = """Article 1
Subject matter
1. This Regulation lays down rules.
Article 2
Scope
6. This Regulation does not apply to research.
Article 4a
Bias detection
ANNEX III
High-risk AI systems
1. Biometrics
ANNEX IV
Technical documentation"""

SI = """57. člen
(prosto reproduciranje)
Besedilo 57.
57.a člen
(besedilno in podatkovno rudarjenje)
(1) Za namene ...
57.b člen
(za namene znanstvenega raziskovanja)
(1) Raziskovalne organizacije ..."""


def test_html_to_text_blocks_and_skips_scripts():
    html = "<html><head><title>x</title></head><body><p>A&nbsp;b</p><script>bad()</script><div>C</div></body></html>"
    assert html_to_text(html) == "A b\n\nC"


def test_extract_eu_article():
    art = extract_article(EU, "Article 2")
    assert art.startswith("Article 2") and "research" in art and "Article 4a" not in art


def test_extract_article_with_letter_suffix():
    assert "Bias detection" in extract_article(EU, "4a")


def test_extract_si_article_variants():
    a = extract_article(SI, "57.a")
    assert a.startswith("57.a člen") and "57.b" not in a
    assert extract_article(SI, "57.b člen").startswith("57.b člen")
    assert extract_article(SI, "57").startswith("57. člen")


def test_missing_article_returns_none():
    assert extract_article(EU, "99") is None


def test_extract_annex_stops_at_next_annex():
    annex = extract_annex(EU, "Annex III")
    assert "Biometrics" in annex and "Technical documentation" not in annex


def test_list_articles_order():
    assert list_articles(EU) == ["1", "2", "4a"]
    assert list_articles(SI) == ["57", "57a", "57b"]


def test_page_text():
    p = page_text("abcdef", offset=2, max_chars=3)
    assert p["text"] == "cde" and p["next_offset"] == 5 and p["total_chars"] == 6
    assert page_text("abc", 0, 10)["next_offset"] is None
