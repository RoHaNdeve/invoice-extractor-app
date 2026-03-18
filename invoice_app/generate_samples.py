from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import os

def create_invoice(filename, invoice_no, date, items, total_amount):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    
    # Header
    elements.append(Paragraph("<b>Tax Invoice</b>", title_style))
    elements.append(Spacer(1, 12))
    
    # Invoice Details
    details = f"<b>Invoice No:</b> {invoice_no}<br/><b>Date:</b> {date}<br/><b>Customer:</b> Acme Corp"
    elements.append(Paragraph(details, styles['Normal']))
    elements.append(Spacer(1, 24))
    
    # Table Data
    data = [["No.", "Employee Name/Particulars", "Service Period", "Qty", "Rate", "Amount"]]
    
    for i, item in enumerate(items):
        row = [
            str(i+1), 
            Paragraph(item['name'], styles['Normal']), 
            item['period'],
            str(item['qty']), 
            f"Rs. {item['rate']}", 
            f"Rs. {item['amount']}"
        ]
        data.append(row)
        
    data.append(["", "", "", "", "Total Amount:", f"Rs. {total_amount}"])
    
    # Create Table
    t = Table(data, colWidths=[30, 180, 100, 40, 80, 80])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f2f2f2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'), # Name left align
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (-2, -1), (-1, -1), 'Helvetica-Bold'), # Total bold
    ]))
    
    elements.append(t)
    doc.build(elements)

print("Generating dummy invoices...")
os.makedirs("data", exist_ok=True)
import sys
# Generate Invoice 1 (Standard)
create_invoice(
    "data/input_pdfs/invoice_001.pdf",
    "INV-23-001",
    "12-Mar-2023",
    [
        {"name": "John Doe", "period": "March 2023", "qty": 1, "rate": "50000.00", "amount": "50000.00"},
        {"name": "Jane Smith", "period": "March 2023", "qty": 1, "rate": "60000.00", "amount": "60000.00"}
    ],
    "110000.00"
)

# Generate Invoice 2 (Multi-line employee names)
create_invoice(
    "data/input_pdfs/invoice_002.pdf",
    "GSTIN-ABC-882",
    "05/04/2023",
    [
        {"name": "Rahul Sharma<br/>(Senior Developer)", "period": "April 2023", "qty": 1, "rate": "75000.00", "amount": "75000.00"},
        {"name": "Priya Patel<br/>(UI/UX Designer)", "period": "April 2023", "qty": 1, "rate": "65000.00", "amount": "65000.00"}
    ],
    "140000.00"
)

# Generate Invoice 3 (Missing Period/Qty fields slightly shifted)
create_invoice(
    "data/input_pdfs/invoice_003.pdf",
    "Bill No. 994",
    "2023-05-18",
    [
        {"name": "Amit Kumar Consulting Services", "period": "", "qty": "", "rate": "", "amount": "120000.00"},
    ],
    "120000.00"
)

print("Invoices created in data/input_pdfs/")
