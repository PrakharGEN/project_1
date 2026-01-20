"""
LLM Service for extracting structured data from text using Azure OpenAI
"""
import json
import logging
from openai import AzureOpenAI
from config import Config

logger = logging.getLogger(__name__)

class LLMService:
    """Service for interacting with Azure OpenAI"""
    
    def __init__(self):
        """Initialize Azure OpenAI client"""
        self.deployment_name = Config.OPENAI_DEPLOYMENT_NAME
        self.max_tokens = Config.MAX_TOKENS
        self.temperature = Config.TEMPERATURE
        self._client = None
    
    @property
    def client(self):
        """Lazy initialization of Azure OpenAI client"""
        if self._client is None:
            self._client = AzureOpenAI(
                api_key=Config.OPENAI_API_KEY,
                api_version=Config.OPENAI_API_VERSION,
                azure_endpoint=Config.OPENAI_API_BASE
            )
        return self._client
    
    def extract_structured_data(self, extracted_text, template_fields=None, extract_multiple_rows=False):
        """
        Use LLM to extract structured data from extracted text
        
        Args:
            extracted_text: Raw text extracted from the file
            template_fields: Optional list of field names to extract
            extract_multiple_rows: If True, extract all rows as a list of dictionaries
            
        Returns:
            dict or list: Structured data extracted from the text (dict for single row, list for multiple)
        """
        try:
            # Build prompt for extraction
            if template_fields:
                fields_str = ", ".join(template_fields)
                if extract_multiple_rows:
                    prompt = f"""Extract ALL rows of data from the text below. Return a JSON array where each element is an object with these exact keys: {fields_str}

Important: 
- Match the field names exactly (case-insensitive is okay, but use the provided field names as keys)
- Extract ALL data rows, not just the first one
- Return a JSON array of objects: [{{"field1": "value1", ...}}, {{"field1": "value2", ...}}, ...]

Text:
{extracted_text}

Return a JSON array of objects. Each object should have these exact keys: {fields_str}
If a field is not found in a row, use null or empty string for that field."""
                else:
                    prompt = f"""Extract the following information from the text below and return it as a JSON object with these exact keys: {fields_str}

Important: Match the field names exactly (case-insensitive is okay, but use the provided field names as keys).

Text:
{extracted_text}

Return only a valid JSON object with the extracted values. Use the exact field names provided: {fields_str}
If a field is not found, use null or empty string. For the first row of data if multiple rows exist."""
            else:
                prompt = f"""Analyze the following text and extract all important information as a structured JSON object.
Identify key fields like names, dates, addresses, amounts, descriptions, etc.

Text:
{extracted_text}

Return a JSON object with the extracted information. Use descriptive keys for the fields."""
            
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that extracts structured data from documents. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Extract JSON from response
            content = response.choices[0].message.content.strip()
            
            # Try to parse JSON (handle markdown code blocks if present)
            if content.startswith("```"):
                # Remove markdown code blocks
                lines = content.split("\n")
                content = "\n".join(lines[1:-1]) if len(lines) > 2 else content
            
            # Parse JSON
            try:
                structured_data = json.loads(content)
                
                # If extract_multiple_rows is True but we got a dict, wrap it in a list
                if extract_multiple_rows and isinstance(structured_data, dict):
                    structured_data = [structured_data]
                # If extract_multiple_rows is False but we got a list, take first element
                elif not extract_multiple_rows and isinstance(structured_data, list):
                    structured_data = structured_data[0] if structured_data else {}
                    
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON
                import re
                if extract_multiple_rows:
                    # Try to find JSON array
                    json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                    if json_match:
                        structured_data = json.loads(json_match.group())
                    else:
                        # Try to find JSON object and wrap it
                        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', content, re.DOTALL)
                        if json_match:
                            structured_data = [json.loads(json_match.group())]
                        else:
                            logger.warning("Could not parse JSON from LLM response")
                            structured_data = []
                else:
                    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', content, re.DOTALL)
                    if json_match:
                        structured_data = json.loads(json_match.group())
                    else:
                        logger.warning("Could not parse JSON from LLM response, returning raw content")
                        structured_data = {"raw_content": content}
            
            return structured_data
            
        except Exception as e:
            logger.error(f"Error in LLM extraction: {str(e)}")
            raise Exception(f"Failed to extract data using LLM: {str(e)}")
    
    def identify_template_fields(self, template_text):
        """
        Use LLM to identify placeholder fields in template
        
        Args:
            template_text: Text extracted from template
            
        Returns:
            list: List of identified field names
        """
        try:
            prompt = f"""Analyze the following document template and identify all data fields that should be filled or replaced.

The template may contain:
1. Explicit placeholders like {{field_name}}, [FIELD_NAME], etc.
2. Already filled data (like "1", "Document A", "Finance") that should be replaced with new values
3. Table headers that indicate field names (like "ID", "Title", "Category")
4. Labels followed by values (like "Name: John", "Date: 2024-01-01")

Template text:
{template_text}

Identify all fields that represent data that should be extracted and filled. This includes:
- Column headers in tables (ID, Title, Category, Status, etc.)
- Field labels (Name, Date, Address, etc.)
- Any data values that appear to be placeholders for information

Return a JSON array of field names. Use lowercase with underscores (e.g., "customer_name" not "Customer Name").
Example: ["id", "title", "category", "status", "name", "date"]

Return only the JSON array, no other text."""
            
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing document templates and identifying data fields. You can identify fields from table headers, labels, placeholders, or filled data that should be replaced. Always return a valid JSON array of field names in lowercase with underscores."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON array
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(lines[1:-1]) if len(lines) > 2 else content
            
            try:
                fields = json.loads(content)
                if isinstance(fields, list):
                    return fields
                else:
                    return list(fields.keys()) if isinstance(fields, dict) else []
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                return []
                
        except Exception as e:
            logger.error(f"Error identifying template fields: {str(e)}")
            return []

