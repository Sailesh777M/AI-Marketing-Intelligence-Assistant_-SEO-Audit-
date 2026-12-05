
import asyncio
from collections import deque
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlsplit, urlunsplit

import httpx

from .metrics import analyze_page
from .validation import validate_public_host

USER_AGENT = "SEOScopeAuditBot/1.0 (+https://example.org/crawler; educational SEO audit)"
MAX_LINK_CHECKS = 50
MAX_REDIRECTS = 5


def canonical(url: str) -> str:
    parts = urlsplit(url)
    path = parts.path or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


def same_origin(a: str, b: str) -> bool:
    x, y = urlsplit(a), urlsplit(b)
    return (
        x.scheme, x.hostname, x.port or (443 if x.scheme == "https" else 80)
    ) == (
        y.scheme, y.hostname, y.port or (443 if y.scheme == "https" else 80)
    )


async def crawl(
    start_url: str,
    max_pages: int = 25,
    timeout: float = 8.0,
    client: httpx.AsyncClient | None = None,
) -> dict:
    owns_client = client is None
    client = client or httpx.AsyncClient(
        timeout=httpx.Timeout(timeout, connect=min(timeout, 5.0)),
        follow_redirects=False,
        headers={"User-Agent": USER_AGENT},
    )

    start_url = canonical(start_url)
    queue = deque([start_url])
    queued = {start_url}
    pages, errors, broken = [], [], []
    checked_links = set()
    origin = start_url

    async def get_response(url):
        current = url

        for _ in range(MAX_REDIRECTS + 1):
            validate_public_host(current)
            response = await client.get(current)

            if not response.is_redirect:
                return response

            location = response.headers.get("location")
            if not location:
                return response

            current = canonical(urljoin(str(response.url), location))

            if not same_origin(origin, current):
                raise ValueError("Redirected outside the submitted website origin.")

        raise ValueError("Too many redirects.")

    try:
        robots = None

        try:
            parts = urlsplit(origin)
            robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
            response = await get_response(robots_url)

            if response.status_code < 400:
                robots = RobotFileParser()
                robots.set_url(robots_url)
                robots.parse(response.text.splitlines())
        except Exception:
            robots = None

        while queue and len(pages) < max_pages:
            url = queue.popleft()

            if robots and not robots.can_fetch(USER_AGENT, url):
                errors.append({
                    "url": url,
                    "status_code": None,
                    "message": "Disallowed by robots.txt."
                })
                continue

            try:
                response = await get_response(url)

                if response.status_code >= 400:
                    errors.append({
                        "url": url,
                        "status_code": response.status_code,
                        "message": "Page returned an unsuccessful HTTP status."
                    })
                    continue

                content_type = response.headers.get("content-type", "")

                if content_type and "html" not in content_type.lower():
                    continue

                final_url = canonical(str(response.url))

                if not same_origin(origin, final_url):
                    raise ValueError("Redirected outside the submitted website origin.")

                if final_url in {page["url"] for page in pages}:
                    continue

                page = analyze_page(final_url, response.text)
                pages.append(page)

                for href in page["internal_links"]:
                    target = canonical(href)

                    if same_origin(origin, target) and target not in queued:
                        queued.add(target)
                        queue.append(target)

            except Exception as exc:
                errors.append({
                    "url": url,
                    "status_code": None,
                    "message": str(exc)[:240]
                })

        # Check a maximum of 50 unique discovered links.
        for page in pages:
            for target in page["internal_links"]:
                target = canonical(target)

                if (
                    not same_origin(origin, target)
                    or target in checked_links
                    or len(checked_links) >= MAX_LINK_CHECKS
                ):
                    continue

                checked_links.add(target)

                if robots and not robots.can_fetch(USER_AGENT, target):
                    continue

                try:
                    response = await get_response(target)

                    if response.status_code >= 400:
                        broken.append({
                            "source_url": page["url"],
                            "destination_url": target,
                            "status_code": response.status_code
                        })

                except Exception as exc:
                    errors.append({
                        "url": target,
                        "status_code": None,
                        "message": str(exc)[:240]
                    })

        return {
            "pages": pages,
            "errors": errors,
            "broken_links": broken,
            "discovered_links_checked": len(checked_links),
            "queued_remaining": len(queue)
        }

    finally:
        if owns_client:
            await client.aclose()
