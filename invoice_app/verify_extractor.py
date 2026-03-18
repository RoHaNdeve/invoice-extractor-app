import os
from extractor.parser import InvoiceParser
import json

def verify():
    pdf_dir = "data/input_pdfs"
    if not os.path.exists(pdf_dir):
        print("No input_pdfs directory found.")
        return

    for filename in os.listdir(pdf_dir):
        if filename.endswith(".pdf"):
            print(f"\n--- Extracting: {filename} ---")
            filepath = os.path.join(pdf_dir, filename)
            with open(filepath, "rb") as f:
                parser = InvoiceParser(f, filename)
                results = parser.parse()
                print(json.dumps(results, indent=2))

if __name__ == "__main__":
    verify()
