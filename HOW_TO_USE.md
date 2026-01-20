# How to Use the Document Processing System

## Understanding the Two Files You Need

### 1. **Source File** (Data to Extract)
This is the file that contains your actual data:
- Excel files (.xlsx, .xls) with tables
- Word documents (.docx, .doc) with text/tables
- **Example**: A Word document with a table showing:
  - ID: 1, Title: Document A, Category: Finance, Status: Approved
  - ID: 2, Title: Document B, Category: HR, Status: Pending

### 2. **Template File** (With Placeholders)
This is a Word document that has placeholders that will be filled:
- Must be a Word document (.docx or .doc)
- Contains placeholders like `{{ID}}`, `{{Title}}`, `{{Category}}`
- **Example Template Content**:
  ```
  Document Report
  
  ID: {{ID}}
  Title: {{Title}}
  Category: {{Category}}
  Status: {{Status}}
  ```

## Step-by-Step Process

1. **Create Your Template**
   - Open Microsoft Word
   - Create a document with the structure you want
   - Replace actual values with placeholders:
     - Instead of "1", write `{{ID}}`
     - Instead of "Document A", write `{{Title}}`
     - Instead of "Finance", write `{{Category}}`
   - Save as .docx file

2. **Upload Files in Streamlit**
   - **Source File**: Upload your Excel/Word file with data
   - **Template File**: Upload your Word template with placeholders

3. **Process**
   - Click "Process Documents"
   - The system will:
     - Extract data from source file
     - Use AI to match data to template fields
     - Fill the template with extracted data
   - Download the filled template

## Placeholder Formats Supported

You can use any of these formats in your template:
- `{{field_name}}` ← **Recommended (easiest to see)**
- `{field_name}`
- `[field_name]`
- `<field_name>`
- `__field_name__`

## Example Workflow

### Your Source File (Word document with table):
```
ID    | Title      | Category  | Status
------|------------|-----------|----------
1     | Document A | Finance   | Approved
2     | Document B | HR        | Pending
```

### Your Template File:
```
Document Information

ID: {{ID}}
Title: {{Title}}
Category: {{Category}}
Status: {{Status}}

Generated on: {{date}}
```

### Result (Filled Template):
```
Document Information

ID: 1
Title: Document A
Category: Finance
Status: Approved

Generated on: 2024-01-15
```

## Tips

1. **Use descriptive placeholder names**: `{{customer_name}}` is better than `{{name1}}`
2. **Match field names to your data**: If your source has "Customer Name", use `{{customer_name}}` or `{{Customer_Name}}`
3. **Test with the "Extract Template Fields" tab**: Upload your template first to see what fields it detects
4. **The AI is smart**: Even if field names don't match exactly, the AI will try to map them correctly

## Troubleshooting

**"No placeholder fields found"**
- Make sure your template uses one of the supported formats
- Check that placeholders are spelled correctly (e.g., `{{ID}}` not `{ID}` if you want double braces)
- Try the "Extract Template Fields" tab to see what the system detects

**"Data not filling correctly"**
- Check that your source file actually contains the data you expect
- Use descriptive field names in your template
- The AI will do its best to match fields, but exact matches work best


