\# Datheon Python + Generative AI \& LangChain Internship



A collection of production-ready Generative AI engineering tasks built using \*\*Python\*\*, the \*\*Google Gemini API (`google-genai`)\*\*, and \*\*Pydantic\*\*. This repository demonstrates structured data extraction, prompt engineering, and quantitative LLM evaluation workflows.



\---



\## Repository Structure



```text

Datheon\_Python\_-\_Generative\_AI\_-\_LangChain\_Internship/

├── README.md                              # Main internship portfolio \& project overview

│

├── Task-1-JSON-Extractor/                 # Structured LLM Prompt Pipeline \& JSON Extractor

│   ├── extractor.py                       # Parameterized prompt pipeline + Pydantic schema validation

│   ├── output.json                        # Validated structured JSON extracted from sample invoices

│   ├── requirements.txt                   # Project dependencies (google-genai, pydantic)

│   ├── .gitignore                         # Ignores local environment variables and cache files

│   └── README.md                          # Task 1 architecture, schema breakdown, and usage guide

│

└── Task-5-Prompt-Testing-Lab/             # Prompt Testing Lab (AI Evaluation)

&#x20;   ├── prompts/

&#x20;   │   ├── prompt\_v1.txt                  # Baseline zero-shot classification prompt

&#x20;   │   ├── prompt\_v2.txt                  # Role-based prompt with strict category boundaries

&#x20;   │   ├── prompt\_v3.txt                  # Edge-case rules + few-shot classification examples

&#x20;   │   └── prompt\_v4\_improved.txt         # Priority-ordered rules validated on unseen test cases

&#x20;   ├── test\_cases.json                    # 30 labeled test cases (20 development + 10 hidden)

&#x20;   ├── evaluate.py                        # Automated benchmark runner, latency tracker, and diff logger

&#x20;   ├── evaluation\_results.json            # Complete prediction logs, accuracy scores, and timing metrics

&#x20;   └── README.md                          # Task 5 score tables, regression analysis, and conclusions


Completed Tasks Summary


1. Task 1: Structured LLM Prompt Pipeline & JSON Extractor

• Objective: Convert messy, unstructured billing emails and invoice texts into strictly validated, type-safe JSON objects.
• Key Techniques:
	• Parameterized Few-Shot Prompting: Dynamically injects raw documents into a structured prompt template with standardized date-formatting rules (YYYY-MM-DD).
	• Native Schema Enforcement: Constrains Gemini's output using Pydantic's response_schema (Invoice and nested LineItem models) and validates responses via model_validate_json().
	• Batch Export: Processes multiple unstructured documents and writes clean JSON output to output.json.

2. Task 5: Prompt Testing Lab (AI Evaluation)

• Objective: Quantitatively benchmark and iteratively improve prompt accuracy across 30 labeled customer support messages (20 normal, 5 unclear, 5 difficult) across 4 categories (BILLING, TECH_SUPPORT, ACCOUNT, GENERAL).
• Key Results:
	• Development Set (20 Cases): Improved accuracy from 95.0% (19/20) on the baseline prompt (v1) to 100.0% (20/20) using edge-case rules and few-shot examples (v3), resolving difficult login error classifications with 0 regressions.
	• Unseen Hidden Set (10 Cases): Validated prompt_v4_improved.txt on 10 held-out test cases, boosting accuracy from 80.0% (8/10) to 90.0% (9/10) while reducing total API response time from 22.00s to 16.28s.

Tech Stack


Category	Tools & Libraries
Language
	Python 3.11
LLM & SDK
	Google Gemini API (gemini-3.5-flash-lite), google-genai
Data Validation
	Pydantic (BaseModel, Field, JSON Schema enforcement)
Evaluation & Testing
	Custom automated benchmark runner (evaluate.py), JSON diff tracking



