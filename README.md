

1\. Task 1: Structured LLM Prompt Pipeline \& JSON Extractor



• Objective: Convert messy, unstructured billing emails and invoice texts into strictly validated, type-safe JSON objects.

• Key Techniques:

&#x09;• Parameterized Few-Shot Prompting: Dynamically injects raw documents into a structured prompt template with standardized date-formatting rules (YYYY-MM-DD).

&#x09;• Native Schema Enforcement: Constrains Gemini's output using Pydantic's response\_schema (Invoice and nested LineItem models) and validates responses via model\_validate\_json().

&#x09;• Batch Export: Processes multiple unstructured documents and writes clean JSON output to output.json.



2\. Task 5: Prompt Testing Lab (AI Evaluation)



• Objective: Quantitatively benchmark and iteratively improve prompt accuracy across 30 labeled customer support messages (20 normal, 5 unclear, 5 difficult) across 4 categories (BILLING, TECH\_SUPPORT, ACCOUNT, GENERAL).

• Key Results:

&#x09;• Development Set (20 Cases): Improved accuracy from 95.0% (19/20) on the baseline prompt (v1) to 100.0% (20/20) using edge-case rules and few-shot examples (v3), resolving difficult login error classifications with 0 regressions.

&#x09;• Unseen Hidden Set (10 Cases): Validated prompt\_v4\_improved.txt on 10 held-out test cases, boosting accuracy from 80.0% (8/10) to 90.0% (9/10) while reducing total API response time from 22.00s to 16.28s.



Tech Stack





Category	Tools \& Libraries

Language

&#x09;Python 3.11

LLM \& SDK

&#x09;Google Gemini API (gemini-3.5-flash-lite), google-genai

Data Validation

&#x09;Pydantic (BaseModel, Field, JSON Schema enforcement)

Evaluation \& Testing

&#x09;Custom automated benchmark runner (evaluate.py), JSON diff tracking



