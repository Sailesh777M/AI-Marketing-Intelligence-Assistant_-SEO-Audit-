# AI Usage

## 1. Tools Used

ChatGPT was used occasionally during development for debugging assistance, exploring implementation approaches, reviewing code, and improving documentation.

Google Gemini was integrated as an optional application feature to generate recommendations from the SEO findings.

## 2. Examples of Incorrect AI Suggestions

**Example 1: Incorrect Environment Path**

During setup, an AI-generated suggestion used `backend/.venv` as the virtual environment location. However, the actual project environment was located in the root directory as `venv/`.

This was identified by checking the Python package path in the terminal. The setup and execution commands were corrected to match the actual project structure.

**Example 2: Incorrect Gemini Model Information**

During documentation review, the README contained a Gemini model name that did not match the model configured in the working application.

By comparing the README with the actual `.env` configuration, the mismatch was identified and corrected to `gemini-3.5-flash-lite`.

These examples reinforced the importance of checking AI-generated suggestions against the actual implementation.

## 3. Work Reviewed Independently

The SEO scoring logic and URL security validation received particular attention during manual review.

These components directly affect the accuracy of audit results and the network destinations the crawler can access. Their calculations, validation behavior, and test results were checked rather than relying solely on generated suggestions.

## 4. Improvements With One More Day

With one additional day, I would:

- Add more tests for SSRF protection and redirect edge cases.
- Perform additional authorized live website audits.
- Improve keyboard navigation and screen-reader accessibility.
