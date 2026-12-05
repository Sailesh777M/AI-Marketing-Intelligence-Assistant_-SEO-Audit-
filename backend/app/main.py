
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .crawler import crawl
from .metrics import summarize_metrics
from .models import AuditRequest
from .recommendations import generate_recommendations
from .scoring import calculate_scores
from .validation import normalize_url, validate_public_host

app = FastAPI(title="SEO Audit API", version="1.0.0")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings["frontend_origin"],
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "seo-audit-api"}


@app.post("/api/audit")
async def audit(request: AuditRequest):
    try:
        url = normalize_url(request.url)
        validate_public_host(url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        result = await crawl(
            url,
            max_pages=settings["max_pages"],
            timeout=settings["timeout"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    metrics = summarize_metrics(result["pages"], result["broken_links"])
    scores = calculate_scores(
        metrics,
        len(result["pages"]),
        settings["max_pages"],
        result["errors"],
    )

    recommendations = await generate_recommendations(
        metrics,
        scores,
        result["errors"],
        settings["gemini_api_key"],
        settings["gemini_model"],
    )

    return {
        "submitted_url": url,
        "crawl_summary": {
            "pages_crawled": len(result["pages"]),
            "max_pages": settings["max_pages"],
            "discovered_links_checked": result["discovered_links_checked"],
            "queued_remaining": result["queued_remaining"],
            "error_count": len(result["errors"]),
        },
        "pages": [
            {k: v for k, v in page.items() if k != "internal_links"}
            for page in result["pages"]
        ],
        "crawl_errors": result["errors"],
        "metrics": metrics,
        "score": scores,
        "recommendations": recommendations,
    }
