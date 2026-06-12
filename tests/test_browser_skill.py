from __future__ import annotations

from browser.skill import (
    BrowserSkill,
    _first_currency_price,
    _looks_like_detail_candidate,
    _price_label,
)


def test_first_price_prefers_primary_price_over_emi_and_mrp():
    text = (
        "Dell Inspiron Laptop\n"
        "\u20b94,587.87/18m\n"
        "Deal Price\n"
        "\u20b967,253.00\n"
        "MRP \u20b999,790.00"
    )

    assert _first_currency_price(text) == 67253.0
    assert _price_label(text) == "\u20b967,253.00"


def test_first_price_handles_no_valid_budget_price():
    text = "Premium Laptop\n\u20b91,31,900.00\nMRP \u20b91,44,900.00"

    assert _first_currency_price(text) == 131900.0
    assert _price_label("No price available") == ""


def test_detail_candidate_filter_uses_terms_and_price_bounds():
    include_terms = ("laptop", "notebook", "macbook")

    assert _looks_like_detail_candidate(
        "HP Standard Laptop with 16 GB RAM",
        75990.0,
        include_terms=include_terms,
    )
    assert not _looks_like_detail_candidate(
        "Laptop Backpack, Grey",
        1499.0,
        include_terms=include_terms,
    )
    assert not _looks_like_detail_candidate(
        "Apple MacBook Air",
        131900.0,
        include_terms=include_terms,
    )


def test_detail_candidate_ranking_prefers_distinct_brands_then_models():
    skill = BrowserSkill()
    candidates = [
        {
            "text": "Dell Inspiron 3520 Notebook Laptop\n\u20b967,253.00",
            "price_numeric": 67253.0,
            "url": "https://example.test/dell-1",
        },
        {
            "text": "Dell Inspiron 3520 Notebook Laptop Silver\n\u20b966,990.00",
            "price_numeric": 66990.0,
            "url": "https://example.test/dell-2",
        },
        {
            "text": "HP 15 Standard Laptop\n\u20b975,990.00",
            "price_numeric": 75990.0,
            "url": "https://example.test/hp",
        },
        {
            "text": "Acer Aspire 3 Laptop\n\u20b942,999.00",
            "price_numeric": 42999.0,
            "url": "https://example.test/acer",
        },
    ]

    ranked = skill._rank_detail_candidates(candidates)

    assert [item["url"] for item in ranked[:3]] == [
        "https://example.test/hp",
        "https://example.test/dell-1",
        "https://example.test/acer",
    ]
