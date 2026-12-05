WEIGHTS = {"title_meta": 25, "broken_links": 20, "h1": 20, "image_alt": 15, "structured_data": 20}


def calculate_scores(metrics: dict, crawled_pages: int, requested_pages: int, crawl_errors: list[dict]) -> dict:
    title = metrics["title_meta"]
    n = title["pages_analyzed"]
    title_issues = len(title["missing_titles"]) + len(title["out_of_range_titles"]) + len(title["missing_descriptions"]) + len(title["out_of_range_descriptions"])
    title_score = 100 * max(0, 1 - title_issues / max(1, 2 * n))
    broken_score = 100 if metrics["broken_links"]["count"] == 0 else 0
    h1_bad = len(metrics["h1"]["no_h1"]) + len(metrics["h1"]["multiple_h1"])
    h1_score = 100 * max(0, 1 - h1_bad / max(1, n))
    image = metrics["image_alt"]
    image_score = image["alt_percentage"] if image["images"] else 100
    structured_pages = len(metrics["structured_data"]["pages_with_data"])
    structured_score = 100 * structured_pages / max(1, n)
    values = {"title_meta": title_score, "broken_links": broken_score, "h1": h1_score, "image_alt": image_score, "structured_data": structured_score}
    if not crawled_pages:
        values = {key: 0.0 for key in WEIGHTS}
    weighted = sum(values[key] * WEIGHTS[key] / 100 for key in WEIGHTS)
    # Incomplete crawls receive proportional coverage rather than treating unknown pages as passing.
    coverage = crawled_pages / max(1, crawled_pages + len(crawl_errors)) if crawl_errors else 1.0
    overall = weighted * coverage
    rounded = {key: round(value, 1) for key, value in values.items()}
    return {"overall": round(overall), "metrics": rounded, "weights": WEIGHTS, "coverage_factor": round(coverage, 3)}
