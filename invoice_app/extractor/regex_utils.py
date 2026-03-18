import re
from typing import Optional, Dict

class RegexUtils:
    # Common variants for Invoice Number: INV-123, Invoice No: 123, Invoice Number: 123
    INVOICE_NO_PATTERN = re.compile(
        r'(?i)(?:Invoice\s*No\.?|Invoice\s*Number|Inv\s*No\.?|Bill\s*No\.?)[\s\:\#\-]*([a-zA-Z0-9\-\/\_]+)'
    )
    
    # Common Indian date formats: 12/03/2023, 12-03-2023, 12th Mar 2023, 12-Mar-2023
    DATE_PATTERN = re.compile(
        r'(?i)(?:Date|Invoice\s+Date)[\s\:]*(\d{1,2}[\/\-\s]+[A-Za-z]{3,}[\/\-\s]+\d{2,4}|\d{1,2}[\/\-\s]+\d{1,2}[\/\-\s]+\d{2,4})'
    )
    
    # Amount formats: Total Amount: 1,00,000.00
    TOTAL_AMOUNT_PATTERN = re.compile(
        r'(?i)(?:Total\s+Amount|Grand\s+Total|Total)[\s\:\₹Rs\.]*([\d\,]+\.\d{2})'
    )

    @classmethod
    def extract_invoice_number(cls, text: str) -> Optional[str]:
        match = cls.INVOICE_NO_PATTERN.search(text)
        return match.group(1).strip() if match else None

    @classmethod
    def extract_date(cls, text: str) -> Optional[str]:
        match = cls.DATE_PATTERN.search(text)
        return match.group(1).strip() if match else None

    @classmethod
    def extract_total_amount(cls, text: str) -> Optional[str]:
        match = cls.TOTAL_AMOUNT_PATTERN.search(text)
        return match.group(1).strip() if match else None

    @classmethod
    def parse_amount(cls, amount_str: str) -> float:
        if not amount_str:
            return 0.0
        # Clean currency symbols and commas
        cleaned = re.sub(r'[^\d\.]', '', str(amount_str))
        try:
            return float(cleaned)
        except ValueError:
            return 0.0
