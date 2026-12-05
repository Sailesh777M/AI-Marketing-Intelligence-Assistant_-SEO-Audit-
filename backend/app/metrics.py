import json
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup


def analyze_page(url: str, html: str) -> dict:
    soup = BeautifulSoup(html or "", "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": lambda value: value and value.lower() == "description"})
    description = str(meta.get("content", "")).strip() if meta else ""
    h1s = [heading.get_text(" ", strip=True) for heading in soup.find_all("h1")]
    images = soup.find_all("img")
    images_with_alt = sum(1 for image in images if str(image.get("alt", "")).strip())
    links = []
    for anchor in soup.find_all("a", href=True):
        href = str(anchor.get("href", "")).strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        absolute = urljoin(url, href).split("#", 1)[0]
        if urlsplit(absolute).scheme in {"http", "https"}:
            links.append(absolute)
    schemas = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            data = json.loads(script.string or script.get_text())
            stack = data if isinstance(data, list) else [data]
            while stack:
                item = stack.pop()
                if isinstance(item, dict):
                    typ = item.get("@type")
                    types = typ if isinstance(typ, list) else [typ]
                    for schema_type in types:
                        if isinstance(schema_type, str) and ("schema.org" in str(item.get("@context", "")) or "@context" not in item):
                            schemas.append(schema_type)
                    graph = item.get("@graph")
                    if isinstance(graph, list):
                        stack.extend(graph)
                elif isinstance(item, list):
                    stack.extend(item)
        except (json.JSONDecodeError, TypeError, AttributeError):
            continue
    return {
        "url": url,
        "title": {"text": title, "length": len(title), "exists": bool(title), "in_range": 30 <= len(title) <= 60},
        "meta_description": {"text": description, "length": len(description), "exists": bool(description), "in_range": 70 <= len(description) <= 160},
        "h1": {"count": len(h1s), "headings": h1s, "passes": len(h1s) == 1},
        "images": {"count": len(images), "with_alt": images_with_alt, "missing_alt": len(images) - images_with_alt, "alt_percentage": round(images_with_alt / len(images) * 100, 1) if images else 100.0},
        "structured_data": {"detected": bool(schemas), "types": sorted(set(schemas))},
        "internal_links": links,
    }


def summarize_metrics(pages: list[dict], broken_links: list[dict]) -> dict:
    total = len(pages)
    if not total:
        return {"title_meta": {"pages_analyzed": 0, "missing_titles": [], "out_of_range_titles": [], "missing_descriptions": [], "out_of_range_descriptions": []}, "broken_links": {"count": len(broken_links), "items": broken_links}, "h1": {"pages_analyzed": 0, "no_h1": [], "multiple_h1": []}, "image_alt": {"images": 0, "with_alt": 0, "missing_alt": 0, "alt_percentage": 100.0, "pages": []}, "structured_data": {"pages_with_data": [], "pages_without_data": []}}
    return {
        "title_meta": {"pages_analyzed": total, "missing_titles": [p["url"] for p in pages if not p["title"]["exists"]], "out_of_range_titles": [{"url": p["url"], "length": p["title"]["length"]} for p in pages if p["title"]["exists"] and not p["title"]["in_range"]], "missing_descriptions": [p["url"] for p in pages if not p["meta_description"]["exists"]], "out_of_range_descriptions": [{"url": p["url"], "length": p["meta_description"]["length"]} for p in pages if p["meta_description"]["exists"] and not p["meta_description"]["in_range"]]},
        "broken_links": {"count": len(broken_links), "items": broken_links},
        "h1": {"pages_analyzed": total, "no_h1": [p["url"] for p in pages if p["h1"]["count"] == 0], "multiple_h1": [{"url": p["url"], "count": p["h1"]["count"]} for p in pages if p["h1"]["count"] > 1]},
        "image_alt": {"images": sum(p["images"]["count"] for p in pages), "with_alt": sum(p["images"]["with_alt"] for p in pages), "missing_alt": sum(p["images"]["missing_alt"] for p in pages), "alt_percentage": round(sum(p["images"]["with_alt"] for p in pages) / max(1, sum(p["images"]["count"] for p in pages)) * 100, 1), "pages": [{"url": p["url"], **p["images"]} for p in pages]},
        "structured_data": {"pages_with_data": [{"url": p["url"], "types": p["structured_data"]["types"]} for p in pages if p["structured_data"]["detected"]], "pages_without_data": [p["url"] for p in pages if not p["structured_data"]["detected"]]},
    }
