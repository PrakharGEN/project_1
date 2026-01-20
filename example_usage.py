"""
Example usage script for testing the document processing system
"""
import requests
import os

# Base URL
BASE_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health check: {response.json()}")

def test_extract_fields(template_path):
    """Test field extraction from template"""
    with open(template_path, 'rb') as f:
        files = {'template': f}
        response = requests.post(f"{BASE_URL}/extract-fields", files=files)
        print(f"Extracted fields: {response.json()}")

def test_process(file_path, template_path):
    """Test full document processing"""
    with open(file_path, 'rb') as f1, open(template_path, 'rb') as f2:
        files = {
            'file': f1,
            'template': f2
        }
        response = requests.post(f"{BASE_URL}/process", files=files)
        
        if response.status_code == 200:
            output_path = 'test_output.docx'
            with open(output_path, 'wb') as out:
                out.write(response.content)
            print(f"Success! Filled template saved to: {output_path}")
        else:
            print(f"Error: {response.json()}")

if __name__ == "__main__":
    # Example usage
    print("Document Processing System - Example Usage")
    print("=" * 50)
    
    # Test health
    test_health()
    
    # Example: Extract fields from template
    # test_extract_fields('path/to/template.docx')
    
    # Example: Process document
    # test_process('path/to/data.xlsx', 'path/to/template.docx')


