\# Structured LLM Prompt Pipeline \& JSON Extractor



A Python-based data extraction pipeline that transforms unstructured, messy text documents (such as invoice emails and billing summaries) into strictly validated JSON schemas using the \*\*Google Gemini API\*\* (`google-genai`) and \*\*Pydantic\*\*.



\---



\## Overview



Unstructured text is difficult to use directly in databases, analytics pipelines, or downstream applications. This project solves that problem by combining:

1\. \*\*Parameterized Prompt Engineering:\*\* Dynamic prompt templates enriched with few-shot examples to standardize formats (such as converting natural-language dates into `YYYY-MM-DD`).

2\. \*\*Native Schema Enforcement:\*\* Passing Pydantic JSON schemas directly to Gemini's `response\_schema` configuration so the model is constrained to return valid JSON.

3\. \*\*Runtime Validation:\*\* Re-validating API responses through Pydantic (`model\_validate\_json`) to guarantee type safety (`str`, `int`, `float`, `bool`, and nested `List` objects) before exporting.



\---



\## Architecture \& Pipeline Flow



```text

┌──────────────────────────┐

│ Unstructured Text Inputs │  (Emails, raw billing text, notes)

└────────────┬─────────────┘

&#x20;            │

&#x20;            ▼

┌──────────────────────────┐

│ Parameterized Prompt     │  (System rules + Few-shot example)

│ Template (build\_prompt)  │

└────────────┬─────────────┘

&#x20;            │

&#x20;            ▼

┌──────────────────────────┐

│ Google Gemini API        │  (gemini-3.5-flash-lite + response\_schema)

└────────────┬─────────────┘

&#x20;            │

&#x20;            ▼

┌──────────────────────────┐

│ Pydantic Validation      │  (Invoice \& LineItem type checking)

└────────────┬─────────────┘

&#x20;            │

&#x20;            ▼

┌──────────────────────────┐

│ output.json              │  (Clean, structured JSON array)

└──────────────────────────┘



