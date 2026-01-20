"""
Template processing module
Handles reading templates, identifying placeholders, and filling them with data
"""
import re
import logging
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

logger = logging.getLogger(__name__)

class TemplateProcessor:
    """Processes Word document templates"""
    
    # Common placeholder patterns
    PLACEHOLDER_PATTERNS = [
        r'\{\{(\w+)\}\}',  # {{field_name}}
        r'\{(\w+)\}',      # {field_name}
        r'\[(\w+)\]',      # [field_name]
        r'<(\w+)>',        # <field_name>
        r'__(\w+)__',      # __field_name__
    ]
    
    @staticmethod
    def load_template(template_path):
        """
        Load Word document template
        
        Args:
            template_path: Path to template file
            
        Returns:
            Document: python-docx Document object
        """
        try:
            return Document(template_path)
        except Exception as e:
            logger.error(f"Error loading template: {str(e)}")
            raise Exception(f"Failed to load template: {str(e)}")
    
    @staticmethod
    def find_placeholders(text):
        """
        Find all placeholders in text using regex patterns
        
        Args:
            text: Text to search for placeholders
            
        Returns:
            list: List of found placeholder field names
        """
        placeholders = set()
        
        for pattern in TemplateProcessor.PLACEHOLDER_PATTERNS:
            matches = re.findall(pattern, text)
            placeholders.update(matches)
        
        return list(placeholders)
    
    @staticmethod
    def extract_template_fields(template_path, use_llm=False, llm_service=None):
        """
        Extract all placeholder fields from template
        
        Args:
            template_path: Path to template file
            use_llm: If True, use LLM to identify fields even if no placeholders found
            llm_service: LLM service instance (required if use_llm=True)
            
        Returns:
            list: List of field names found in template
        """
        doc = TemplateProcessor.load_template(template_path)
        all_fields = set()
        
        # Check paragraphs
        for paragraph in doc.paragraphs:
            fields = TemplateProcessor.find_placeholders(paragraph.text)
            all_fields.update(fields)
        
        # Check tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    fields = TemplateProcessor.find_placeholders(cell.text)
                    all_fields.update(fields)
        
        # If no placeholders found and LLM is enabled, try to identify fields from filled text
        if not all_fields and use_llm and llm_service:
            try:
                # Extract text from template
                template_text = []
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        template_text.append(paragraph.text)
                for table in doc.tables:
                    for row in table.rows:
                        row_data = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_data.append(cell.text.strip())
                        if row_data:
                            template_text.append(" | ".join(row_data))
                
                template_text_str = "\n".join(template_text)
                # Use LLM to identify fields
                llm_fields = llm_service.identify_template_fields(template_text_str)
                all_fields.update(llm_fields)
            except Exception as e:
                logger.warning(f"Could not use LLM to identify fields: {str(e)}")
        
        return list(all_fields)
    
    @staticmethod
    def replace_text_in_paragraph(paragraph, old_text, new_text):
        """
        Replace text in a paragraph while preserving formatting
        
        Args:
            paragraph: Paragraph object
            old_text: Text to replace
            new_text: Replacement text
        """
        if old_text in paragraph.text:
            # Store original runs
            runs = paragraph.runs
            full_text = paragraph.text
            
            # Clear paragraph
            paragraph.clear()
            
            # Split by old_text and rebuild
            parts = full_text.split(old_text, 1)
            if len(parts) == 2:
                # Add first part
                if parts[0]:
                    paragraph.add_run(parts[0])
                # Add new text with original formatting if available
                if runs:
                    new_run = paragraph.add_run(new_text)
                    # Copy formatting from first run
                    if runs[0].font.size:
                        new_run.font.size = runs[0].font.size
                    if runs[0].font.name:
                        new_run.font.name = runs[0].font.name
                    if runs[0].font.bold is not None:
                        new_run.font.bold = runs[0].font.bold
                    if runs[0].font.italic is not None:
                        new_run.font.italic = runs[0].font.italic
                else:
                    paragraph.add_run(new_text)
                # Add remaining part
                if parts[1]:
                    paragraph.add_run(parts[1])
            else:
                # No match, restore original
                paragraph.text = full_text
    
    @staticmethod
    def fill_template(template_path, data, output_path, replace_filled_text=True):
        """
        Fill template with extracted data
        
        Args:
            template_path: Path to template file
            data: Dictionary with field names and values, OR list of dictionaries for multiple rows
            output_path: Path to save filled template
            replace_filled_text: If True, replace filled text in tables based on column headers
            
        Returns:
            str: Path to filled template
        """
        # Handle both single dict and list of dicts
        if isinstance(data, list):
            data_rows = data
        else:
            data_rows = [data]
        try:
            doc = TemplateProcessor.load_template(template_path)
            
            # First, replace placeholders ({{field}} format) in paragraphs (use first row for paragraphs)
            first_data = data_rows[0] if data_rows else {}
            for paragraph in doc.paragraphs:
                for pattern in TemplateProcessor.PLACEHOLDER_PATTERNS:
                    matches = re.finditer(pattern, paragraph.text)
                    for match in reversed(list(matches)):  # Reverse to maintain indices
                        field_name = match.group(1).lower()  # Normalize to lowercase
                        placeholder = match.group(0)
                        
                        # Try exact match first, then case-insensitive
                        if field_name in first_data:
                            value = str(first_data[field_name]) if first_data[field_name] is not None else ""
                            TemplateProcessor.replace_text_in_paragraph(
                                paragraph, placeholder, value
                            )
                        else:
                            # Try case-insensitive match
                            for key, value in first_data.items():
                                if key.lower() == field_name:
                                    value_str = str(value) if value is not None else ""
                                    TemplateProcessor.replace_text_in_paragraph(
                                        paragraph, placeholder, value_str
                                    )
                                    break
            
            # Process tables - handle both placeholders and filled text with multiple rows
            for table in doc.tables:
                if len(table.rows) == 0:
                    continue
                
                # Get header row (first row)
                header_row = table.rows[0]
                header_cells = [cell.text.strip().lower() for cell in header_row.cells]
                
                # Determine how many data rows we have in template (excluding header)
                template_data_rows = len(table.rows) - 1
                
                # If we have more data rows than template rows, add more rows to template
                if len(data_rows) > template_data_rows:
                    # Get the structure of the first data row in template (for copying)
                    if template_data_rows > 0:
                        sample_row = table.rows[1]  # First data row
                        # Add more rows to match data_rows count
                        rows_needed = len(data_rows) - template_data_rows
                        for i in range(rows_needed):
                            # Create a new row by copying the sample row structure
                            new_row = table.add_row()
                            # Copy cell formatting and structure from sample row
                            for col_idx, new_cell in enumerate(new_row.cells):
                                if col_idx < len(sample_row.cells):
                                    # Copy basic structure (but leave text empty or as is)
                                    pass
                
                # Now fill all rows (we now have enough rows to match data_rows)
                rows_to_fill = len(data_rows)
                
                # For each data row, create column mapping
                for data_row_idx in range(rows_to_fill):
                    current_data = data_rows[data_row_idx]
                    
                    # Create mapping from column index to field name for this data row
                    column_to_field = {}
                    for idx, header_text in enumerate(header_cells):
                        # Normalize header text (remove special chars, convert to lowercase)
                        normalized_header = re.sub(r'[^a-z0-9]', '', header_text.lower())
                        
                        # Find matching field in current data row
                        for field_name, field_value in current_data.items():
                            normalized_field = re.sub(r'[^a-z0-9]', '', field_name.lower())
                            # Check if header matches field name (flexible matching)
                            if (normalized_header == normalized_field or 
                                normalized_header in normalized_field or 
                                normalized_field in normalized_header or
                                header_text.lower() == field_name.lower()):
                                column_to_field[idx] = field_name
                                break
                    
                    # Get the corresponding template row (skip header, so row_idx = data_row_idx + 1)
                    template_row_idx = data_row_idx + 1
                    if template_row_idx >= len(table.rows):
                        break
                    
                    row = table.rows[template_row_idx]
                    
                    # Fill each cell in this row
                    for col_idx, cell in enumerate(row.cells):
                        # First try placeholders
                        cell_text = cell.text
                        replaced = False
                        
                        for pattern in TemplateProcessor.PLACEHOLDER_PATTERNS:
                            matches = list(re.finditer(pattern, cell_text))
                            for match in reversed(matches):
                                field_name = match.group(1).lower()
                                placeholder = match.group(0)
                                
                                if field_name in current_data:
                                    value = str(current_data[field_name]) if current_data[field_name] is not None else ""
                                    cell_text = cell_text.replace(placeholder, value)
                                    replaced = True
                                else:
                                    # Try case-insensitive match
                                    for key, value in current_data.items():
                                        if key.lower() == field_name:
                                            value_str = str(value) if value is not None else ""
                                            cell_text = cell_text.replace(placeholder, value_str)
                                            replaced = True
                                            break
                        
                        # If no placeholder found and replace_filled_text is True, replace based on column mapping
                        if not replaced and replace_filled_text and col_idx in column_to_field:
                            field_name = column_to_field[col_idx]
                            if field_name in current_data:
                                new_value = str(current_data[field_name]) if current_data[field_name] is not None else ""
                                cell.text = new_value
                        elif replaced:
                            cell.text = cell_text
            
            # Replace placeholders in table cells (for cells not in data rows) - use first row
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        cell_text = cell.text
                        for pattern in TemplateProcessor.PLACEHOLDER_PATTERNS:
                            matches = list(re.finditer(pattern, cell_text))
                            for match in reversed(matches):
                                field_name = match.group(1).lower()
                                placeholder = match.group(0)
                                
                                if field_name in first_data:
                                    value = str(first_data[field_name]) if first_data[field_name] is not None else ""
                                    cell_text = cell_text.replace(placeholder, value)
                                else:
                                    for key, value in first_data.items():
                                        if key.lower() == field_name:
                                            value_str = str(value) if value is not None else ""
                                            cell_text = cell_text.replace(placeholder, value_str)
                                            break
                        if cell_text != cell.text:
                            cell.text = cell_text
            
            # Save filled template
            doc.save(output_path)
            logger.info(f"Template filled and saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error filling template: {str(e)}")
            raise Exception(f"Failed to fill template: {str(e)}")

