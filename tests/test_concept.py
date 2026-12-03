"""Comparison, payment estimate and the business-concept page."""

import pytest

from app import mortgage


def test_estimate_without_interest_is_straight_division():
    result = mortgage.estimate(300_000, {"down": "20", "years": "20", "rate": "0"})
    assert result["monthly"] == 1000
    assert result["interest"] == 0


def test_estimate_uses_semi_annual_compounding():
    # 100,000 borrowed at 5% over 25 years: 581.60 a month with Canadian compounding.
    result = mortgage.estimate(125_000, {"down": "20", "years": "25", "rate": "5"})
    assert result["monthly"] == 582


@pytest.mark.parametrize("bad", ["nan", "inf", "-1", "21", "abc", "9" * 50, "<script>"])
def test_bad_input_falls_back_to_defaults(bad):
    result = mortgage.estimate(500_000, {"down": bad, "years": bad, "rate": bad})
    assert (result["down_percent"], result["years"], result["rate"]) == (20, 25, 5.0)


def test_estimate_only_on_homes_for_sale(client):
    assert "Monthly payment estimate" in client.get("/listings/pavilion-house").get_data(as_text=True)
    assert "Monthly payment estimate" not in client.get("/listings/cedar-townhouse").get_data(as_text=True)


def test_compare_ignores_unknown_duplicates_and_extras(client):
    query = "&".join(
        f"home={h}"
        for h in ["pavilion-house", "pavilion-house", "%3Cscript%3E", "gallery-loft", "skyline-tower", "garden-studio"]
    )
    html = client.get(f"/compare?{query}").get_data(as_text=True)
    assert "<script>" not in html
    assert html.count('<th scope="col"><a href="/listings/') == 3


def test_agents_page_collects_nothing(client):
    html = client.get("/for-agents").get_data(as_text=True)
    assert "Business concept" in html
    main = html.split("<main", 1)[1].split("</main>", 1)[0]
    assert "<form" not in main and "<input" not in main
