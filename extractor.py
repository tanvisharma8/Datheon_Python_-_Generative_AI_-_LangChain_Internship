import json
from typing import List, Optional
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# 1. DEFINE PYDANTIC SCHEMAS
class LineItem(BaseModel):
    description: str = Field(description="Name or description of the item or service.")
    quantity: int = Field(description="Quantity purchased.")
    unit_price: float = Field(description="Price per single unit.")

class Invoice(BaseModel):
    invoice_number: str = Field(description="Unique invoice ID or reference number.")
    vendor_name: str = Field(description="Company or vendor issuing the invoice.")
    invoice_date: str = Field(description="Date of the invoice in YYYY-MM-DD format.")
    items: List[LineItem] = Field(description="List of line items in the invoice.")
    total_amount: float = Field(description="Final total amount due.")
    currency: str = Field(description="Currency code such as USD, INR, or EUR.")
    tax_included: Optional[bool] = Field(description="Whether tax/GST is included.")

# 2. PARAMETERIZED PROMPT TEMPLATE WITH FEW-SHOT EXAMPLE
def build_prompt(document_text: str) -> str:
    return f"""
Extract structured invoice data from the unstructured text below.
Convert dates written in words into YYYY-MM-DD format.

--- EXAMPLE ---
Input:
"Bill #INV-902 from TechSupply Co. dated March 5, 2026. Bought 2 Wireless Mice at $25.00 each. Total due: $50.00 USD (no tax)."

Output:
{{
  "invoice_number": "INV-902",
  "vendor_name": "TechSupply Co.",
  "invoice_date": "2026-03-05",
  "items": [{{"description": "Wireless Mice", "quantity": 2, "unit_price": 25.0}}],
  "total_amount": 50.0,
  "currency": "USD",
  "tax_included": false
}}
--- END EXAMPLE ---

Document to extract:
{document_text}
"""

# 3. EXTRACTION PIPELINE
def extract_invoice(client: genai.Client, raw_text: str) -> Invoice:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=build_prompt(raw_text),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Invoice,
            temperature=0.0,
        ),
    )
    return Invoice.model_validate_json(response.text)

# 4. RUN ON MULTIPLE DOCUMENTS & SAVE OUTPUT
if __name__ == "__main__":
    sample_documents = [
        """
        Hey team, here is our cloud hosting bill (Ref: CLOUD-2026-884) sent by 
        Apex Cloud Services on December 28, 2026. We were billed for 3 Dedicated GPU Nodes 
        at 120.50 USD each, plus 1 Static IP Add-on for 15.00 USD. With GST included, 
        the grand total comes out to 414.18 USD.
        """,
        """
        Invoice No: BLR-4410 | Date: 15 Nov 2026
        Vendor: Metro Office Supplies Pvt Ltd
        Items: 10 Ergonomic Chairs @ 4500.00 INR each, 5 Whiteboards @ 1200.00 INR each.
        Total Payable: 51000.00 INR (exclusive of tax).
        """
    ]

    client = genai.Client()
    extracted_results = []

    for index, doc in enumerate(sample_documents, start=1):
        print(f"Processing document {index}...")
        invoice_data = extract_invoice(client, doc)
        extracted_results.append(invoice_data.model_dump())

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(extracted_results, f, indent=2)

    print("Done! Validated results saved to output.json")
