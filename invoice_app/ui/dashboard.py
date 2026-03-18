import streamlit as st
import pandas as pd
import io
import time
from extractor.parser import InvoiceParser

def render_dashboard():
    st.title("📄 Invoice Data Extractor")
    st.markdown("Upload multiple PDF invoices to automatically extract structured data including employee records, amounts, and dates.")
    
    # File Uploader Column layout
    st.markdown("### Upload Invoices")
    uploaded_files = st.file_uploader(
        "Drag and drop your PDF invoices here", 
        type="pdf", 
        accept_multiple_files=True,
        help="Upload one or more standard Indian invoice formats"
    )

    if uploaded_files:
        if st.button("🚀 Process PDFs", type="primary"):
            process_files(uploaded_files)

def process_files(uploaded_files):
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    all_extracted_data = []
    error_logs = []
    
    total_files = len(uploaded_files)
    
    for i, file in enumerate(uploaded_files):
        status_text.text(f"Processing: {file.name} ({i+1}/{total_files})")
        
        try:
            parser = InvoiceParser(file, file.name)
            rows = parser.parse()
            
            # Check if parsing was completely failed, we catch "ERROR" in Invoice Number
            for row in rows:
                if row.get("Invoice Number") == "ERROR":
                    error_logs.append({
                        "File Name": row["File Name"],
                        "Error Details": row["Employee Name"]
                    })
                else:
                    all_extracted_data.append(row)
                    
        except Exception as e:
            error_logs.append({
                "File Name": file.name,
                "Error Details": str(e)
            })

        progress_bar.progress((i + 1) / total_files)
        time.sleep(0.1)  # tiny sleep for visual UX
        
    status_text.empty()
    progress_bar.empty()
    
    if all_extracted_data or error_logs:
        display_results(all_extracted_data, error_logs, total_files)

def display_results(data, error_logs, total_files):
    st.markdown("---")
    
    if data:
        df = pd.DataFrame(data)
        
        # Calculate summaries properly ignoring string error notes where numbers should be
        valid_amounts = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
        total_amount = valid_amounts.sum()
        total_employees = len(df[df['Employee Name'] != "No Table Data Found"])
        
        # Summary Cards
        st.markdown("### Process Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(label="Total Files Processed", value=total_files)
        with col2:
            st.metric(label="Successful Extracts", value=total_files - len(error_logs))
        with col3:
            st.metric(label="Total Employees", value=total_employees)
        with col4:
            st.metric(label="Total Amount (est)", value=f"₹{total_amount:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
            
        # Data Preview Table
        st.markdown("### Extracted Data")
        
        # Interactive dataframe
        st.dataframe(
            df, 
            use_container_width=True,
            column_config={
                "File Name": st.column_config.TextColumn("File Name", width="medium"),
                "Invoice Number": st.column_config.TextColumn("Invoice No.", width="small"),
                "Employee Name": st.column_config.TextColumn("Employee Name", width="large"),
                "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
                "Rate": st.column_config.NumberColumn("Rate", format="₹%.2f"),
                "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
            },
            hide_index=True
        )
        
        # Download Button
        st.markdown("<br>", unsafe_allow_html=True)
        col_down, _ = st.columns([1, 4])
        with col_down:
            excel_data = convert_df_to_excel(df)
            st.download_button(
                label="📥 Download as Excel",
                data=excel_data,
                file_name="extracted_invoices.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True
            )
            
    if error_logs:
        st.markdown("---")
        st.markdown("### ⚠️ Error Logs")
        error_df = pd.DataFrame(error_logs)
        st.dataframe(error_df, use_container_width=True, hide_index=True)

def convert_df_to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Extracted Data')
    processed_data = output.getvalue()
    return processed_data
