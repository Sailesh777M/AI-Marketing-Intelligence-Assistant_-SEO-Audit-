
import json
import logging
import asyncio

import httpx

logger = logging.getLogger(__name__)


def fallback_recommendations(
    metrics: dict,
    scores: dict,
    errors: list[dict]
) -> dict:
    actions = []
    tm = metrics["title_meta"]

    if tm["missing_titles"] or tm["out_of_range_titles"]:
        urls = tm["missing_titles"] + [
            x["url"] for x in tm["out_of_range_titles"]
        ]
        actions.append({
            "priority": "High",
            "action": "Write a unique, descriptive 30–60 character title for each affected page.",
            "why": f"{len(tm['missing_titles'])} page(s) lack a title and {len(tm['out_of_range_titles'])} have titles outside the target range.",
            "affected_urls": urls
        })

    if tm["missing_descriptions"] or tm["out_of_range_descriptions"]:
        urls = tm["missing_descriptions"] + [
            x["url"] for x in tm["out_of_range_descriptions"]
        ]
        actions.append({
            "priority": "High",
            "action": "Add a concise 70–160 character meta description to affected pages.",
            "why": f"{len(tm['missing_descriptions'])} page(s) lack descriptions and {len(tm['out_of_range_descriptions'])} are outside the target range.",
            "affected_urls": urls
        })

    if metrics["broken_links"]["items"]:
        actions.append({
            "priority": "High",
            "action": "Repair or remove broken internal links.",
            "why": f"The audit found {metrics['broken_links']['count']} internal link destination(s) returning an error status.",
            "affected_urls": [
                x["destination_url"]
                for x in metrics["broken_links"]["items"]
            ]
        })

    if metrics["h1"]["no_h1"] or metrics["h1"]["multiple_h1"]:
        urls = metrics["h1"]["no_h1"] + [
            x["url"] for x in metrics["h1"]["multiple_h1"]
        ]
        actions.append({
            "priority": "Medium",
            "action": "Give each page exactly one descriptive H1 heading.",
            "why": f"{len(urls)} page(s) have no H1 or more than one H1.",
            "affected_urls": urls
        })

    if metrics["image_alt"]["missing_alt"]:
        actions.append({
            "priority": "Medium",
            "action": "Add appropriate alt text to informative images; use empty alt text for decorative images.",
            "why": f"{metrics['image_alt']['missing_alt']} of {metrics['image_alt']['images']} image(s) lack non-empty alt text.",
            "affected_urls": [
                x["url"]
                for x in metrics["image_alt"]["pages"]
                if x["missing_alt"]
            ]
        })

    if metrics["structured_data"]["pages_without_data"]:
        actions.append({
            "priority": "Low",
            "action": "Review eligible pages for accurate schema.org JSON-LD markup.",
            "why": f"{len(metrics['structured_data']['pages_without_data'])} crawled page(s) have no detectable JSON-LD schema.org data.",
            "affected_urls": metrics["structured_data"]["pages_without_data"]
        })

    if errors:
        actions.append({
            "priority": "Medium",
            "action": "Review crawl errors and confirm affected pages are accessible.",
            "why": f"{len(errors)} page request(s) could not be fully analyzed.",
            "affected_urls": [e["url"] for e in errors]
        })

    if not actions:
        actions.append({
            "priority": "Low",
            "action": "Maintain current technical SEO health and monitor search performance.",
            "why": "No measured issues were found in the five technical checks.",
            "affected_urls": []
        })

    return {
        "source": "fallback",
        "available": False,
        "assessment": (
            f"The deterministic audit score is {scores['overall']}/100 "
            f"across {metrics['title_meta']['pages_analyzed']} analyzed page(s)."
        ),
        "actions": actions,
        "message": "Gemini unavailable. Deterministic fallback recommendations were generated."
    }


async def generate_recommendations(
    metrics: dict,
    scores: dict,
    errors: list[dict],
    api_key: str,
    model: str,
    timeout: float = 60
) -> dict:

    fallback = fallback_recommendations(metrics, scores, errors)

    if not api_key:
        logger.error("Gemini API key is missing or not loaded.")
        return fallback

    logger.info("Gemini API key loaded: %s", bool(api_key))
    logger.info("Gemini model: %s", model)

    prompt = f"""
You are an experienced technical SEO specialist.

Analyze the following website SEO audit findings.

RULES:
1. Only use the supplied audit findings.
2. Never invent URLs, scores, counts, or problems.
3. Generate practical and specific recommendations.
4. Prioritize issues as High, Medium, or Low.
5. Provide up to 5 recommendations.
6. Explain why each recommendation matters.
7. Provide affected URLs only when they are present in the findings.
8. Do not guarantee search ranking improvements.
9. Return valid JSON only.

EXPECTED JSON FORMAT:
{{
    "assessment": "Short SEO assessment",
    "actions": [
        {{
            "priority": "High",
            "action": "Specific action to perform",
            "why": "Reason for this recommendation",
            "affected_urls": ["https://example.com"]
        }}
    ]
}}

AUDIT FINDINGS:
{json.dumps({
    "metrics": metrics,
    "scores": scores,
    "crawl_errors": errors
}, ensure_ascii=False)}
"""

    endpoint = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{model}:generateContent"
    )

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:

            response = await client.post(
                endpoint,
                params={"key": api_key},
                json={
                    "contents": [
                        {
                            "parts": [
                                {"text": prompt}
                            ]
                        }
                    ],
                    "generationConfig": {
                        "responseMimeType": "application/json",
                        "temperature": 0.2
                    }
                }
            )

            response.raise_for_status()
            payload = response.json()

        candidates = payload.get("candidates", [])

        if not candidates:
            logger.error("Gemini returned no candidates: %s", payload)
            return fallback

        parts = candidates[0].get("content", {}).get("parts", [])

        if not parts or not isinstance(parts[0].get("text"), str):
            logger.error("Gemini returned an empty response.")
            return fallback

        content = parts[0]["text"]
        parsed = json.loads(content)

        assessment = parsed.get("assessment")
        actions = parsed.get("actions")

        if not isinstance(assessment, str) or not isinstance(actions, list):
            logger.error("Gemini response has an invalid JSON structure.")
            return fallback

        # Collect URLs actually present in audit findings.
        known_urls = set()

        tm = metrics.get("title_meta", {})

        known_urls.update(tm.get("missing_titles", []))
        known_urls.update(tm.get("missing_descriptions", []))

        for key in ("out_of_range_titles", "out_of_range_descriptions"):
            known_urls.update(
                item["url"] for item in tm.get(key, [])
            )

        h1 = metrics.get("h1", {})
        known_urls.update(h1.get("no_h1", []))

        known_urls.update(
            item["url"] for item in h1.get("multiple_h1", [])
        )

        known_urls.update(
            metrics.get("structured_data", {}).get(
                "pages_without_data", []
            )
        )

        known_urls.update(
            item["url"]
            for item in metrics.get("image_alt", {}).get("pages", [])
            if item.get("missing_alt")
        )

        for item in metrics.get("broken_links", {}).get("items", []):
            known_urls.add(item["destination_url"])
            known_urls.add(item["source_url"])

        known_urls.update(error["url"] for error in errors)

        # Validate and clean AI recommendations.
        clean_actions = []

        for item in actions[:5]:

            if not isinstance(item, dict):
                continue

            action = item.get("action")
            why = item.get("why")

            if not isinstance(action, str) or not isinstance(why, str):
                continue

            if not action.strip() or not why.strip():
                continue

            priority = item.get("priority", "Medium")

            if priority not in {"High", "Medium", "Low"}:
                priority = "Medium"

            affected_urls = item.get("affected_urls", [])

            if not isinstance(affected_urls, list):
                affected_urls = []

            valid_urls = [
                url for url in affected_urls
                if isinstance(url, str) and url in known_urls
            ]

            clean_actions.append({
                "priority": priority,
                "action": action[:300],
                "why": why[:400],
                "affected_urls": valid_urls
            })

        if not clean_actions:
            logger.error("Gemini generated no valid recommendations.")
            return fallback

        logger.info(
            "Gemini successfully generated %d recommendations.",
            len(clean_actions)
        )

        return {
            "source": "gemini",
            "available": True,
            "assessment": assessment[:500],
            "actions": clean_actions,
            "message": "Recommendations successfully generated by Gemini AI using the audit findings."
        }

    except httpx.HTTPStatusError as exc:
        logger.error(
            "Gemini HTTP Error: %s",
            exc.response.status_code
        )
        logger.error(
            "Gemini Response: %s",
            exc.response.text
        )
        return fallback

    except httpx.RequestError as exc:
        logger.error("Gemini Network Error: %s", repr(exc))
        return fallback

    except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        logger.exception("Gemini response parsing error: %s", exc)
        return fallback

    except Exception as exc:
        logger.exception("Unexpected Gemini error: %s", exc)
        return fallback
