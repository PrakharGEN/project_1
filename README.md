# Document Processing System

A system that extracts data from Excel/Word documents and fills Word templates using Azure OpenAI.

## Features

- **File Extraction**: Extract text from Excel (.xlsx, .xls) and Word (.docx, .doc) files using OpenXML libraries
- **LLM Processing**: Use Azure OpenAI to intelligently extract structured data from documents
- **Template Filling**: Automatically identify placeholders in Word templates and fill them with extracted data
- **Multiple Placeholder Formats**: Supports `{{field}}`, `{field}`, `[field]`, `<field>`, `__field__`

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the root directory with your Azure OpenAI credentials:

```env
OPENAI_API_KEY=your_api_key
OPENAI_API_VERSION=2023-12-01-preview
OPENAI_API_BASE=https://your-endpoint.openai.azure.com/
OPENAI_DEPLOYMENT_NAME=your-deployment-name
MAX_TOKENS=1000
TEMPERATURE=0.7
```

### 3. Run the Application

#### Option 1: Streamlit UI (Recommended)

```bash
python -m streamlit run streamlit_app.py
```

Or if `streamlit` is in your PATH:
```bash
streamlit run streamlit_app.py
```

The Streamlit UI will open automatically in your browser at `http://localhost:8501`

#### Option 2: Flask API

```bash
python app.py
```

The server will start on `http://localhost:5000`

## Usage

### Streamlit UI

1. Run `streamlit run streamlit_app.py`
2. Upload your source file (Excel or Word)
3. Upload your template file (Word with placeholders)
4. Click "Process Documents"
5. Download the filled template

### Flask API Endpoints

#### POST `/process`

Main endpoint to process documents and fill templates.

**Request:**
- `file`: Excel or Word file to extract data from
- `template`: Word template file to fill

**Response:**
- Returns the filled Word document as a download

**Example using curl:**
```bash
curl -X POST http://localhost:5000/process \
  -F "file=@data.xlsx" \
  -F "template=@template.docx" \
  --output filled_template.docx
```

#### POST `/extract-fields`

Extract placeholder fields from a template without processing.

**Request:**
- `template`: Word template file

**Response:**
```json
{
  "fields": ["name", "date", "address"],
  "count": 3
}
```

#### GET `/health`

Health check endpoint.

## How It Works

1. **Upload**: User uploads a source file (Excel/Word) and a template (Word)
2. **Extraction**: System extracts all text from the source file using OpenXML libraries
3. **Field Identification**: System identifies placeholder fields in the template
4. **LLM Processing**: Azure OpenAI extracts structured data matching the template fields
5. **Template Filling**: System replaces placeholders in template with extracted data
6. **Download**: User receives the filled template

## Template Format

Your Word template can use any of these placeholder formats:

- `{{field_name}}`
- `{field_name}`
- `[field_name]`
- `<field_name>`
- `__field_name__`

Example template:
```
Dear {{name}},

Your appointment is scheduled for {date} at [location].

Thank you!
```

## Project Structure

```
helpng/
├── streamlit_app.py       # Streamlit UI (Recommended)
├── app.py                 # Flask API application
├── config.py              # Configuration management
├── file_extractor.py      # File extraction module
├── llm_service.py         # Azure OpenAI integration
├── template_processor.py  # Template processing
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── uploads/              # Uploaded files (auto-created)
└── outputs/              # Filled templates (auto-created)
```

## Notes

- Maximum file size: 16MB
- Supported input formats: .xlsx, .xls, .docx, .doc
- Template must be .docx or .doc format
- The system automatically removes placeholder text and replaces it with extracted data

