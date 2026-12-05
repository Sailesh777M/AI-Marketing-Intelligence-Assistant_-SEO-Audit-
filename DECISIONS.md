# Project Decisions

## 1. Assumptions and Rationale

- Bare hostnames are treated as HTTPS; only HTTP and HTTPS are supported.
- The same website is defined by the same scheme, hostname, and port. Subdomains are treated separately.
- The crawler analyzes up to 25 HTML pages using breadth-first search and checks up to 50 unique internal links.
- The application focuses on five technical SEO metrics rather than overall website quality or search rankings.
- Python handles all metric calculations and scoring. Gemini is optional and only generates recommendations.
- Inaccessible pages are excluded from metric calculations and affect the overall score through a coverage adjustment.

## 2. Unclear Requirements and Resolutions

- The brief did not specify a crawl limit, so I selected 25 pages to keep execution time manageable.
- Exact scoring weights were not provided, so I defined fixed weights totaling 100% and documented the formulas.
- The brief did not define AI responsibilities, so I limited Gemini to recommendations while keeping analysis and scoring in Python.

## 3. Three Decisions to Revisit

1. Improve robots.txt handling and enforcement.
2. Review how crawl errors and inaccessible pages affect the overall score.
3. Explore sitemap discovery and concurrent crawling while maintaining security protections.