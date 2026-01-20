"""
Streamlit UI for Document Processing System
"""
import streamlit as st
import os
import tempfile
from pathlib import Path
import logging

from file_extractor import FileExtractor
from llm_service import LLMService
from template_processor import TemplateProcessor
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Document Processing System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'llm_service' not in st.session_state:
    st.session_state.llm_service = None

def get_llm_service():
    """Get or create LLM service instance"""
    if st.session_state.llm_service is None:
        try:
            st.session_state.llm_service = LLMService()
        except Exception as e:
            st.error(f"Failed to initialize LLM service: {str(e)}")
            st.info("Please check your Azure OpenAI configuration in the .env file")
            return None
    return st.session_state.llm_service

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">📄 Document Processing System</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Extract data from Excel/Word documents and fill Word templates using AI</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.info("Upload your files and let AI extract the data!")
        
        st.markdown("---")
        st.subheader("📋 Instructions")
        st.markdown("""
        1. **Upload Source File**: Excel (.xlsx, .xls) or Word (.docx, .doc)
        2. **Upload Template**: Word template with placeholders
        3. **Process**: Click the button to extract and fill
        4. **Download**: Get your filled template
        """)
        
        st.markdown("---")
        st.subheader("📝 Placeholder Formats")
        st.markdown("""
        Supported formats:
        - `{{field_name}}` ← **Recommended**
        - `{field_name}`
        - `[field_name]`
        - `<field_name>`
        - `__field_name__`
        """)
        
        st.markdown("---")
        st.subheader("💡 Example")
        st.markdown("""
        **Source File** (data):
        ```
        ID: 1, Title: Document A, Category: Finance
        ```
        
        **Template File** (with placeholders):
        ```
        Document ID: {{ID}}
        Title: {{Title}}
        Category: {{Category}}
        ```
        
        **Result** (filled):
        ```
        Document ID: 1
        Title: Document A
        Category: Finance
        ```
        """)
        
        st.markdown("---")
        st.subheader("📥 Example Template")
        if os.path.exists('example_template.docx'):
            with open('example_template.docx', 'rb') as f:
                st.download_button(
                    label="📥 Download Example Template",
                    data=f.read(),
                    file_name="example_template.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
            st.caption("This example shows how to use placeholders like {{ID}}, {{Title}}, etc.")
        
        st.markdown("---")
        st.subheader("ℹ️ About")
        st.markdown("""
        This system uses:
        - **OpenXML** for file extraction
        - **Azure OpenAI** for intelligent data extraction
        - **Streamlit** for the interface
        """)
    
    # Main content area
    tab1, tab2 = st.tabs(["🔄 Process Documents", "🔍 Extract Template Fields"])
    
    with tab1:
        st.header("Process Documents")
        
        # Important notice
        st.info("""
        **📋 How it works:**
        1. **Source File**: Your Excel/Word file with actual data (e.g., tables, text with information)
        2. **Template File**: A Word document with placeholders like `{{field_name}}` that will be filled with extracted data
        
        **Example:** If your source has a table with "ID, Title, Category", your template should have `{{ID}}`, `{{Title}}`, `{{Category}}` placeholders.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📤 Source File (Data to Extract)")
            st.markdown("""
            **This file contains your actual data:**
            - Excel files with tables/data
            - Word documents with text/tables
            - The system will extract information from this file
            """)
            source_file = st.file_uploader(
                "Choose source file",
                type=['xlsx', 'xls', 'docx', 'doc'],
                key="source_file",
                help="Upload the file containing data you want to extract"
            )
            
            if source_file is not None:
                st.success(f"✅ {source_file.name} uploaded")
                st.info(f"File size: {source_file.size / 1024:.2f} KB")
        
        with col2:
            st.subheader("📝 Template File (With Placeholders OR Filled Text)")
            st.markdown("""
            **This file can be:**
            
            **Option 1:** Template with placeholders like `{{name}}`, `{date}`, `[field]`
            
            **Option 2:** Template with already filled text (like "1", "Document A")
            - The system will identify and replace the filled text automatically
            - No need to add `{{}}` if your template already has data
            """)
            template_file = st.file_uploader(
                "Choose template file",
                type=['docx', 'doc'],
                key="template_file",
                help="Upload the Word template with placeholders like {{field_name}}"
            )
            
            if template_file is not None:
                st.success(f"✅ {template_file.name} uploaded")
                st.info(f"File size: {template_file.size / 1024:.2f} KB")
                
                # Quick check for placeholders
                try:
                    import tempfile
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
                        tmp.write(template_file.getbuffer())
                        tmp_path = tmp.name
                    
                    fields = TemplateProcessor.extract_template_fields(tmp_path)
                    if fields:
                        st.success(f"✅ Found {len(fields)} placeholder(s): {', '.join(fields)}")
                    else:
                        st.warning("⚠️ No placeholders like `{{field}}` found.")
                        st.info("💡 Don't worry! If your template has filled text (like '1', 'Document A'), the AI will identify and replace it automatically.")
                except:
                    pass
        
        # Process button
        if st.button("🚀 Process Documents", type="primary", use_container_width=True):
            if source_file is None or template_file is None:
                st.error("❌ Please upload both source file and template file")
            else:
                process_documents(source_file, template_file)
    
    with tab2:
        st.header("Extract Template Fields")
        st.markdown("Upload a template to see what placeholder fields it contains.")
        
        template_file_analyze = st.file_uploader(
            "Choose template file to analyze",
            type=['docx', 'doc'],
            key="analyze_template"
        )
        
        if template_file_analyze is not None:
            if st.button("🔍 Analyze Template", type="primary"):
                analyze_template(template_file_analyze)

def process_documents(source_file, template_file):
    """Process uploaded documents"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Create temporary files with proper cleanup
        temp_dir = tempfile.mkdtemp()
        try:
            source_path = os.path.join(temp_dir, source_file.name)
            template_path = os.path.join(temp_dir, template_file.name)
            
            # Save uploaded files - ensure they're fully written
            with open(source_path, "wb") as f:
                f.write(source_file.getbuffer())
                f.flush()
                os.fsync(f.fileno())  # Force write to disk
            
            with open(template_path, "wb") as f:
                f.write(template_file.getbuffer())
                f.flush()
                os.fsync(f.fileno())  # Force write to disk
            
            # Small delay to ensure file system has released the file
            import time
            time.sleep(0.1)
            
            # Step 1: Extract data and determine template row count
            status_text.text("Step 1/5: Analyzing files...")
            progress_bar.progress(20)
            
            # Count data rows in template (excluding header) - for info only
            template_doc = TemplateProcessor.load_template(template_path)
            template_data_row_count = 0
            for table in template_doc.tables:
                if len(table.rows) > 1:  # Has header + at least one data row
                    template_data_row_count = max(template_data_row_count, len(table.rows) - 1)
            
            # If no tables or only headers, assume 1 row
            if template_data_row_count == 0:
                template_data_row_count = 1
            
            st.info(f"📊 Template has {template_data_row_count} data row(s) as structure/format example")
            
            # Extract ALL rows from Excel (don't limit to template row count)
            extracted_rows = None
            extracted_text = None
            
            try:
                file_ext = os.path.splitext(source_path)[1].lower()
                if file_ext in ['.xlsx', '.xls']:
                    # Extract ALL structured rows from Excel (no max_rows limit)
                    extracted_rows = FileExtractor.extract_rows_from_excel(source_path, max_rows=None)
                    if extracted_rows:
                        st.success(f"✅ Extracted {len(extracted_rows)} row(s) from Excel file")
                        st.info(f"ℹ️ Template will be expanded to accommodate all {len(extracted_rows)} rows")
                        # Also extract text for LLM fallback
                        extracted_text = FileExtractor.extract(source_path)
                    else:
                        extracted_text = FileExtractor.extract(source_path)
                        st.success(f"✅ Extracted {len(extracted_text)} characters from source file")
                else:
                    extracted_text = FileExtractor.extract(source_path)
                    st.success(f"✅ Extracted {len(extracted_text)} characters from source file")
                
                # Show preview
                with st.expander("📄 Preview Extracted Data"):
                    if extracted_rows:
                        import pandas as pd
                        df = pd.DataFrame(extracted_rows)
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.text_area("Extracted Content", extracted_text[:1000] + "..." if len(extracted_text) > 1000 else extracted_text, height=200, disabled=True)
            
            except Exception as e:
                st.error(f"❌ Error extracting from source file: {str(e)}")
                return
            
            # Step 2: Identify template fields
            status_text.text("Step 2/5: Identifying template fields...")
            progress_bar.progress(40)
            
            llm = get_llm_service()
            try:
                # Try to extract fields, use LLM if no placeholders found
                template_fields = TemplateProcessor.extract_template_fields(template_path, use_llm=True, llm_service=llm)
                if template_fields:
                    st.success(f"✅ Found {len(template_fields)} field(s) in template")
                    st.info(f"Fields: {', '.join(template_fields)}")
                else:
                    st.info("ℹ️ No explicit placeholders found. AI will intelligently match data to your template structure.")
                    template_fields = []
            except Exception as e:
                st.warning(f"⚠️ Could not identify template fields: {str(e)}")
                template_fields = []
            
            # Step 3: LLM extraction
            status_text.text("Step 3/5: Extracting structured data using AI...")
            progress_bar.progress(60)
            
            if llm is None:
                llm = get_llm_service()
                if llm is None:
                    return
            
            try:
                # If we have structured rows from Excel, use them directly
                if extracted_rows:
                    structured_data = extracted_rows
                    st.success(f"✅ Using all {len(structured_data)} row(s) from Excel")
                    if len(structured_data) > template_data_row_count:
                        st.info(f"ℹ️ Template will be expanded: {template_data_row_count} rows → {len(structured_data)} rows")
                else:
                    # Use LLM to extract multiple rows
                    structured_data = llm.extract_structured_data(
                        extracted_text,
                        template_fields if template_fields else None,
                        extract_multiple_rows=True  # Extract all rows, not limited by template
                    )
                    
                    # Ensure it's a list
                    if isinstance(structured_data, dict):
                        structured_data = [structured_data]
                
                st.success(f"✅ Ready to fill {len(structured_data)} row(s) in template (expanding if needed)")
                
                # Display extracted data
                with st.expander("🤖 Extracted Data"):
                    if isinstance(structured_data, list):
                        import pandas as pd
                        df = pd.DataFrame(structured_data)
                        st.dataframe(df, use_container_width=True)
                        st.json(structured_data)
                    else:
                        st.json(structured_data)
                        if isinstance(structured_data, dict):
                            st.dataframe([structured_data], use_container_width=True)
            
            except Exception as e:
                st.error(f"❌ Error in data extraction: {str(e)}")
                st.info("Please check your Azure OpenAI configuration")
                return
            
            # Step 4: Fill template
            status_text.text("Step 4/5: Filling template...")
            progress_bar.progress(80)
            
            try:
                output_path = os.path.join(temp_dir, f"filled_{template_file.name}")
                
                # Show what we're about to do
                if isinstance(structured_data, list):
                    st.info(f"🔄 Filling {len(structured_data)} row(s) in template...")
                elif isinstance(structured_data, dict):
                    st.info(f"🔄 Filling template with {len(structured_data)} field(s)...")
                
                TemplateProcessor.fill_template(template_path, structured_data, output_path, replace_filled_text=True)
                
                st.success("✅ Template filled successfully")
                
                # Show summary
                if isinstance(structured_data, list):
                    final_row_count = len(structured_data)
                    if final_row_count > template_data_row_count:
                        st.info(f"**Expanded template:** {template_data_row_count} rows → {final_row_count} rows")
                        st.info(f"**Filled all {final_row_count} row(s) with different data from Excel**")
                    else:
                        st.info(f"**Filled {final_row_count} row(s) with different data**")
                    if structured_data and isinstance(structured_data[0], dict):
                        sample_fields = list(structured_data[0].keys())[:3]
                        st.info(f"**Fields per row:** {', '.join(sample_fields)}{'...' if len(structured_data[0]) > 3 else ''}")
                elif isinstance(structured_data, dict):
                    replaced_fields = [f"{k} → {v}" for k, v in structured_data.items() if v]
                    if replaced_fields:
                        st.info(f"**Replaced:** {', '.join(replaced_fields[:5])}{'...' if len(replaced_fields) > 5 else ''}")
            
            except Exception as e:
                st.error(f"❌ Error filling template: {str(e)}")
                return
            
            # Step 5: Download
            status_text.text("Step 5/5: Preparing download...")
            progress_bar.progress(100)
            
            # Read output file - ensure it's fully written first
            import time
            time.sleep(0.1)  # Small delay to ensure file is written
            
            with open(output_path, "rb") as f:
                output_data = f.read()
            
            status_text.empty()
            progress_bar.empty()
            
            # Success message
            st.markdown('<div class="success-box">', unsafe_allow_html=True)
            st.success("🎉 Processing Complete!")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Download button
            st.download_button(
                label="📥 Download Filled Template",
                data=output_data,
                file_name=f"filled_{template_file.name}",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                type="primary",
                use_container_width=True
            )
            
            # Summary
            st.markdown("---")
            st.subheader("📊 Processing Summary")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Source File", source_file.name)
            with col2:
                st.metric("Template Fields", len(template_fields) if template_fields else "Auto-detected")
            with col3:
                st.metric("Extracted Fields", len(structured_data) if isinstance(structured_data, dict) else 0)
        
        finally:
            # Clean up temporary directory
            import shutil
            import time
            try:
                # Wait a bit before cleanup to ensure all file handles are released
                time.sleep(0.2)
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception as cleanup_error:
                logger.warning(f"Could not clean up temp directory: {str(cleanup_error)}")
    
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        logger.error(f"Error processing documents: {str(e)}", exc_info=True)
        
        # Additional help for Windows file locking errors
        if "WinError 32" in str(e) or "being used by another process" in str(e):
            st.info("""
            **💡 Troubleshooting Tips:**
            1. Make sure the Excel file is not open in Microsoft Excel
            2. Close any programs that might be using the file
            3. Try uploading the file again
            4. If the issue persists, try saving the file with a different name first
            """)

def analyze_template(template_file):
    """Analyze template and show fields using AI if needed"""
    
    with tempfile.TemporaryDirectory() as temp_dir:
        template_path = os.path.join(temp_dir, template_file.name)
        
        with open(template_path, "wb") as f:
            f.write(template_file.getbuffer())
        
        try:
            # First try to find explicit placeholders
            fields = TemplateProcessor.extract_template_fields(template_path)
            
            if fields:
                st.success(f"✅ Found {len(fields)} placeholder field(s) using pattern matching")
                
                # Display fields
                st.subheader("📋 Identified Fields")
                
                # Show as list
                for i, field in enumerate(fields, 1):
                    st.markdown(f"{i}. `{field}`")
                
                # Show as JSON
                with st.expander("📄 Fields as JSON"):
                    import json
                    st.json(fields)
                
                # Show as table
                import pandas as pd
                df = pd.DataFrame({"Field Name": fields})
                st.dataframe(df, use_container_width=True, hide_index=True)
            
            else:
                # No explicit placeholders found, use AI to identify fields
                st.info("🔍 No explicit placeholders found. Using AI to identify fields from your template...")
                
                llm_service = get_llm_service()
                if llm_service is None:
                    st.error("❌ Could not initialize AI service. Please check your Azure OpenAI configuration.")
                    st.info("""
                    **Alternative:** You can add placeholders manually using these formats:
                    - `{{field_name}}`
                    - `{field_name}`
                    - `[field_name]`
                    - `<field_name>`
                    - `__field_name__`
                    """)
                    return
                
                # Use AI to identify fields
                try:
                    ai_fields = TemplateProcessor.extract_template_fields(
                        template_path, 
                        use_llm=True, 
                        llm_service=llm_service
                    )
                    
                    if ai_fields:
                        st.success(f"✅ AI identified {len(ai_fields)} field(s) from your template structure!")
                        st.info("💡 These fields were detected from the content and structure of your document.")
                        
                        # Display fields
                        st.subheader("📋 AI-Identified Fields")
                        
                        # Show as list
                        for i, field in enumerate(ai_fields, 1):
                            st.markdown(f"{i}. `{field}`")
                        
                        # Show as JSON
                        with st.expander("📄 Fields as JSON"):
                            import json
                            st.json(ai_fields)
                        
                        # Show as table
                        import pandas as pd
                        df = pd.DataFrame({"Field Name": ai_fields})
                        st.dataframe(df, use_container_width=True, hide_index=True)
                        
                        st.markdown("---")
                        st.success("✨ Your template is ready! These fields will be filled with data from your source file.")
                        
                    else:
                        st.warning("⚠️ AI could not identify fields from your template.")
                        st.info("""
                        **What to do:**
                        1. Make sure your template has a clear structure (tables, labels, etc.)
                        2. Or add explicit placeholders like `{{field_name}}`
                        3. The system will work best if your template has:
                           - Table headers (ID, Title, Category, etc.)
                           - Labeled fields (Name:, Date:, etc.)
                           - Clear data structure
                        """)
                
                except Exception as e:
                    st.error(f"❌ Error using AI to identify fields: {str(e)}")
                    st.info("""
                    **Alternative:** You can add placeholders manually using these formats:
                    - `{{field_name}}`
                    - `{field_name}`
                    - `[field_name]`
                    - `<field_name>`
                    - `__field_name__`
                    """)
        
        except Exception as e:
            st.error(f"❌ Error analyzing template: {str(e)}")

if __name__ == "__main__":
    main()

