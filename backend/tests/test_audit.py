import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import asyncio

import httpx
import pytest
from fastapi.testclient import TestClient

from app.crawler import crawl
from app.main import app
from app.metrics import analyze_page, summarize_metrics
from app.scoring import calculate_scores
from app.validation import normalize_url

client = TestClient(app)


def test_valid_url_input():
    assert normalize_url("example.com") == "https://example.com/"
    assert normalize_url("http://example.com/path") == "http://example.com/path"


def test_invalid_url_input():
    with pytest.raises(ValueError):
        normalize_url("")
    with pytest.raises(ValueError):
        normalize_url("https://user:pass@example.com")


def test_unsupported_url_scheme():
    with pytest.raises(ValueError, match="Only HTTP and HTTPS"):
        normalize_url("ftp://example.com")


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_audit_endpoint_returns_structured_response(monkeypatch):
    monkeypatch.setattr("app.main.validate_public_host", lambda url: None)
    async def fake_crawl(url, **kwargs):
        page = analyze_page(url, '<html><head><title>A sufficiently useful page title here</title><meta name="description" content="' + 'd' * 85 + '"></head><body><h1>Heading</h1></body></html>')
        return {"pages": [page], "errors": [], "broken_links": [], "discovered_links_checked": 0, "queued_remaining": 0}
    monkeypatch.setattr("app.main.crawl", fake_crawl)
    monkeypatch.setattr("app.main.generate_recommendations", lambda *args, **kwargs: asyncio.sleep(0, result={"source": "fallback", "available": False, "assessment": "Test", "actions": [], "message": "fallback"}))
    response = client.post("/api/audit", json={"url": "https://example.com"})
    assert response.status_code == 200
    body = response.json()
    assert set(body["metrics"]) == {"title_meta", "broken_links", "h1", "image_alt", "structured_data"}
    assert body["score"]["overall"] >= 0
    assert body["pages"][0]["h1"]["count"] == 1


def test_audit_endpoint_invalid_url():
    response = client.post("/api/audit", json={"url": "javascript:alert(1)"})
    assert response.status_code == 400


def test_missing_title_and_meta_description():
    page = analyze_page("https://example.com", "<html><body><p>Hello</p></body></html>")
    metrics = summarize_metrics([page], [])
    assert metrics["title_meta"]["missing_titles"] == [page["url"]]
    assert metrics["title_meta"]["missing_descriptions"] == [page["url"]]


def test_h1_heading_issues():
    no_h1 = analyze_page("https://example.com/a", "<p>None</p>")
    multiple = analyze_page("https://example.com/b", "<h1>A</h1><h1>B</h1>")
    result = summarize_metrics([no_h1, multiple], [])
    assert result["h1"]["no_h1"] == [no_h1["url"]]
    assert result["h1"]["multiple_h1"] == [{"url": multiple["url"], "count": 2}]


def test_missing_image_alt_attributes():
    page = analyze_page("https://example.com", '<img src="one.png"><img src="two.png" alt=" "><img src="three.png" alt="A tree">')
    assert page["images"]["count"] == 3
    assert page["images"]["with_alt"] == 1
    assert page["images"]["missing_alt"] == 2
    assert page["images"]["alt_percentage"] == pytest.approx(33.3)


def test_broken_internal_links_are_reported():
    page = analyze_page("https://example.com", '<a href="/missing">broken</a>')
    metrics = summarize_metrics([page], [{"source_url": page["url"], "destination_url": "https://example.com/missing", "status_code": 404}])
    assert metrics["broken_links"]["count"] == 1
    assert metrics["broken_links"]["items"][0]["source_url"] == page["url"]


def test_structured_data_detection():
    page = analyze_page("https://example.com", '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization"}</script>')
    assert page["structured_data"] == {"detected": True, "types": ["Organization"]}


def test_scoring_calculation_and_weights():
    page = analyze_page("https://example.com", "<h1>One</h1>")
    metrics = summarize_metrics([page], [])
    scores = calculate_scores(metrics, 1, 25, [])
    assert sum(scores["weights"].values()) == 100
    assert scores["metrics"]["broken_links"] == 100
    assert scores["overall"] == 55


def test_crawler_handles_failed_requests_without_crashing(monkeypatch):
    monkeypatch.setattr("app.crawler.validate_public_host", lambda url: None)
    class BrokenClient:
        async def get(self, url):
            raise httpx.ConnectError("offline")
    result = asyncio.run(crawl("https://example.com", client=BrokenClient()))
    assert result["pages"] == []
    assert len(result["errors"]) == 1
    assert "offline" in result["errors"][0]["message"]
