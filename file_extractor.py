"""
File extraction module using OpenXML libraries
Extracts text from Excel and Word documents
"""
import os
from openpyxl import load_workbook
from docx import Document
import logging

logger = logging.getLogger(__name__)

class FileExtractor:
    """Extracts text content from Excel and Word documents"""
    
    @staticmethod
    def extract_from_excel(file_path):
        """
        Extract all text from Excel file
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            str: Extracted text content
        """
        workbook = None
        try:
            # Use read_only mode for better performance and to avoid locking issues
            workbook = load_workbook(file_path, data_only=True, read_only=True)
            extracted_text = []
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                extracted_text.append(f"=== Sheet: {sheet_name} ===\n")
                
                for row in sheet.iter_rows(values_only=True):
                    row_data = []
                    for cell in row:
                        if cell is not None:
                            row_data.append(str(cell))
                    if row_data:
                        extracted_text.append(" | ".join(row_data))
                    extracted_text.append("\n")
                extracted_text.append("\n")
            
            return "\n".join(extracted_text)
        except Exception as e:
            logger.error(f"Error extracting from Excel: {str(e)}")
            raise Exception(f"Failed to extract from Excel file: {str(e)}")
        finally:
            # Ensure workbook is closed
            if workbook is not None:
                try:
                    workbook.close()
                except:
                    pass
    
    @staticmethod
    def extract_from_word(file_path):
        """
        Extract all text from Word document
        
        Args:
            file_path: Path to the Word file
            
        Returns:
            str: Extracted text content
        """
        try:
            doc = Document(file_path)
            extracted_text = []
            
            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    extracted_text.append(paragraph.text)
            
            # Extract tables
            for table in doc.tables:
                extracted_text.append("\n--- Table ---\n")
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_data.append(cell.text.strip())
                    if row_data:
                        extracted_text.append(" | ".join(row_data))
                extracted_text.append("\n")
            
            return "\n".join(extracted_text)
        except Exception as e:
            logger.error(f"Error extracting from Word: {str(e)}")
            raise Exception(f"Failed to extract from Word file: {str(e)}")
    
    @staticmethod
    def extract_rows_from_excel(file_path, max_rows=None):
        """
        Extract rows as structured data from Excel file
        
        Args:
            file_path: Path to the Excel file
            max_rows: Maximum number of rows to extract (None for all)
            
        Returns:
            list: List of dictionaries, each representing a row
        """
        workbook = None
        try:
            workbook = load_workbook(file_path, data_only=True, read_only=True)
            rows_data = []
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                
                # Get header row (first row)
                header_row = next(sheet.iter_rows(values_only=True), None)
                if not header_row:
                    continue
                
                # Normalize headers
                headers = []
                for cell in header_row:
                    if cell is not None:
                        headers.append(str(cell).strip())
                    else:
                        headers.append("")
                
                # Extract data rows
                row_count = 0
                for row in sheet.iter_rows(values_only=True, min_row=2):  # Skip header
                    if max_rows and row_count >= max_rows:
                        break
                    
                    row_dict = {}
                    for idx, cell in enumerate(row):
                        if idx < len(headers) and headers[idx]:
                            value = str(cell) if cell is not None else ""
                            row_dict[headers[idx]] = value
                    
                    if row_dict:  # Only add non-empty rows
                        rows_data.append(row_dict)
                        row_count += 1
                
                # If we found data in first sheet, use it
                if rows_data:
                    break
            
            return rows_data
        except Exception as e:
            logger.error(f"Error extracting rows from Excel: {str(e)}")
            raise Exception(f"Failed to extract rows from Excel file: {str(e)}")
        finally:
            if workbook is not None:
                try:
                    workbook.close()
                except:
                    pass
    
    @staticmethod
    def extract(file_path):
        """
        Extract text from file based on extension
        
        Args:
            file_path: Path to the file
            
        Returns:
            str: Extracted text content
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext in ['.xlsx', '.xls']:
            return FileExtractor.extract_from_excel(file_path)
        elif file_ext in ['.docx', '.doc']:
            return FileExtractor.extract_from_word(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")

