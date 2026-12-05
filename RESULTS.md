# Audit Results

## Selected Website

**Website:** https://www.python.org/

**Reason for selection:** Python.org is the official Python website. It has multiple sections and pages, making it a useful choice to test website crawling, page analysis, internal link checking, and technical SEO metrics.

## Audit Summary

- **Audit date:** 2026-12-05
- **Pages crawled:** 25 / 25
- **Internal links checked:** 50
- **Crawl errors:** 1
- **Overall SEO score:** 70 / 100
- **Recommendations source:** Google Gemini

## SEO Metric Results

| Metric | Score | Findings |
|---|---:|---|
| Titles and descriptions | 32/100 | 10 titles and 24 descriptions outside recommended ranges |
| Internal links | 100/100 | No broken internal links found |
| H1 structure | 48/100 | 12 pages had exactly one H1; 13 had multiple H1s |
| Image alt text | 100/100 | 49 of 49 images had non-empty alt attributes |
| Structured data | 100/100 | JSON-LD detected on all 25 pages |

## Crawl Errors

One crawl error was recorded:

- **URL:** https://www.python.org/psf/conduct/
- **Reason:** Redirected outside the submitted website origin.

The crawler rejected the redirect because it was outside the configured same-origin boundary.

## Key Findings

**Positive results:**
- No broken internal links were detected.
- All analyzed images had non-empty alt attributes.
- All 25 analyzed pages contained detectable JSON-LD structured data.

**Areas for improvement:**
- 10 page titles were outside the recommended character range.
- 24 meta descriptions were outside the recommended character range.
- 13 pages contained multiple H1 headings.

## Recommendations

Gemini generated the following recommendations based on the audit findings:

1. **High priority:** Review pages containing multiple H1 headings.
2. **Medium priority:** Improve titles that fall outside the recommended length.
3. **Medium priority:** Update meta descriptions that fall outside the recommended length.

## Conclusion

The audit produced an overall score of 70/100. Python.org showed good results for internal links, image alt attribute presence, and structured data detection. The main improvement areas were title and meta description lengths and H1 heading structure.

The audit covered 25 pages, which is the application's configured crawl limit. Therefore, these findings represent the analyzed pages rather than the entire website.