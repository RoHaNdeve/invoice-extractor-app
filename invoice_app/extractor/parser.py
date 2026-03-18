import pdfplumber
import pandas as pd
from typing import List, Dict, Any
import io
import re

from .regex_utils import RegexUtils

class InvoiceParser:
    def __init__(self, file_object, filename: str):
        self.file_object = file_object
        self.filename = filename

    def parse(self) -> List[Dict[str, Any]]:
        extracted_rows = []
        
        try:
            with pdfplumber.open(self.file_object) as pdf:
                full_text = ""
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"

                invoice_no = RegexUtils.extract_invoice_number(full_text)
                invoice_date = RegexUtils.extract_date(full_text)
                total_amount = RegexUtils.extract_total_amount(full_text)
                if total_amount: 
                    total_amount = RegexUtils.parse_amount(total_amount)

                if not invoice_no: 
                    invoice_no = "Unknown"
                if not invoice_date: 
                    invoice_date = "Unknown"

                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        cleaned_table = []
                        for row in table:
                            cleaned_row = [str(cell).strip().replace('\n', ' ') if cell else "" for cell in row]
                            cleaned_table.append(cleaned_row)
                        
                        if not cleaned_table: continue

                        header_row_idx = -1
                        for i, row in enumerate(cleaned_table[:8]): # Check first 8 rows
                            row_lower = [str(x).lower() for x in row]
                            if any('employee' in x or 'name' in x or 'description' in x or 'particulars' in x for x in row_lower) and \
                               any('amount' in x or 'total' in x or 'rate' in x or 'qty' in x or 'quantity' in x for x in row_lower):
                                header_row_idx = i
                                break
                        
                        if header_row_idx != -1:
                            headers = [str(x).lower() for x in cleaned_table[header_row_idx]]
                            
                            col_mapping = {
                                'employee_name': -1,
                                'quantity': -1,
                                'rate': -1,
                                'amount': -1,
                                'service_period': -1
                            }
                            
                            for i, h in enumerate(headers):
                                if 'employee' in h or 'name' in h or 'description' in h or 'particulars' in h:
                                    if col_mapping['employee_name'] == -1: col_mapping['employee_name'] = i
                                elif 'qty' in h or 'quantity' in h:
                                    col_mapping['quantity'] = i
                                elif 'rate' in h or 'price' in h:
                                    col_mapping['rate'] = i
                                elif 'amount' in h or 'total' in h:
                                    col_mapping['amount'] = i
                                elif 'period' in h or 'month' in h or 'date' in h:
                                    col_mapping['service_period'] = i

                            current_row_data = None
                            
                            for row in cleaned_table[header_row_idx + 1:]:
                                if not any(row): continue
                                
                                get_col = lambda key: row[col_mapping[key]] if col_mapping[key] != -1 and col_mapping[key] < len(row) else ""
                                
                                emp_name = get_col('employee_name')
                                qty = get_col('quantity')
                                rate = get_col('rate')
                                amt = get_col('amount')
                                period = get_col('service_period')
                                
                                is_continuation = emp_name and not qty and not rate and not amt
                                
                                if is_continuation and current_row_data:
                                    current_row_data["Employee Name"] += f" {emp_name}"
                                    if period:
                                        if current_row_data["Service Period"]:
                                            current_row_data["Service Period"] += f" {period}"
                                        else:
                                            current_row_data["Service Period"] = period
                                else:
                                    if current_row_data:
                                        extracted_rows.append(current_row_data)
                                        current_row_data = None
                                    
                                    if emp_name:
                                        current_row_data = {
                                            "File Name": self.filename,
                                            "Invoice Number": invoice_no,
                                            "Invoice Date": invoice_date,
                                            "Employee Name": emp_name.strip() if emp_name else "",
                                            "Quantity": RegexUtils.parse_amount(qty) if qty else None,
                                            "Rate": RegexUtils.parse_amount(rate) if rate else None,
                                            "Amount": RegexUtils.parse_amount(amt) if amt else None,
                                            "Service Period": period.strip() if period else ""
                                        }

                            if current_row_data:
                                extracted_rows.append(current_row_data)

            if not extracted_rows:
                extracted_rows.append({
                    "File Name": self.filename,
                    "Invoice Number": invoice_no if invoice_no else "Unknown",
                    "Invoice Date": invoice_date if invoice_date else "Unknown",
                    "Employee Name": "No Table Data Found",
                    "Quantity": None,
                    "Rate": None,
                    "Amount": total_amount if 'total_amount' in locals() and total_amount else None,
                    "Service Period": None
                })
        except Exception as e:
            # Emitting an error object row if parsing completely fails for a file
            extracted_rows.append({
                "File Name": self.filename,
                "Invoice Number": "ERROR",
                "Invoice Date": "ERROR",
                "Employee Name": f"Failed: {str(e)}",
                "Quantity": None,
                "Rate": None,
                "Amount": None,
                "Service Period": None
            })

        return extracted_rows
