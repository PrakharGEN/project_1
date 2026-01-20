# Simple Guide: What Are Placeholders?

## Your Situation

You have a Word document with a **table that's already filled** with data:

```
| ID | Title      | Category | Status   |
|----|------------|----------|----------|
| 1  | Document A | Finance  | Approved |
| 2  | Document B | HR       | Pending  |
```

## What You Need to Understand

### Scenario 1: Template with Placeholders ({{field}})

If you want to create a NEW template, you would write:

```
| ID | Title      | Category | Status   |
|----|------------|----------|----------|
| {{ID}} | {{Title}} | {{Category}} | {{Status}} |
```

The `{{ID}}`, `{{Title}}` etc. are **placeholders** - they're like empty boxes waiting to be filled.

### Scenario 2: Your Case - Template Already Filled

Your template already has data filled in:
- "1" in the ID column
- "Document A" in the Title column
- "Finance" in the Category column

**Good News:** The system can now handle this! It will:
1. Look at your filled template
2. Identify what data is there (ID, Title, Category, Status)
3. Extract NEW data from your source file
4. Replace the old values with new ones

## How to Use It

1. **Source File**: Upload your Excel/Word file with NEW data you want to use
2. **Template File**: Upload your Word document (even if it's already filled)
3. **Process**: The system will replace the filled values with new extracted data

## Example

**Your Template (already filled):**
```
ID: 1
Title: Document A
Category: Finance
```

**Your Source File (has new data):**
```
ID: 5
Title: New Document
Category: IT
```

**Result (after processing):**
```
ID: 5
Title: New Document
Category: IT
```

The old values (1, Document A, Finance) are replaced with new values (5, New Document, IT).

## No Need to Add {{}} Anymore!

If your template already has filled text, you **don't need to** change it to `{{ID}}`. Just upload it as-is, and the system will:
- Detect the structure
- Identify what needs to be replaced
- Fill it with new data


