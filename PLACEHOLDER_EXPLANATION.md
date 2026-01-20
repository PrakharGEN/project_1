# What Are Placeholders? - Simple Explanation

## Visual Example

### ❌ Your Current Word Document (Filled with Data):
```
| ID | Title      | Category | Status   |
|----|------------|----------|----------|
| 1  | Document A | Finance  | Approved |
| 2  | Document B | HR       | Pending  |
```

This is **DATA** - actual values filled in.

### ✅ What a Template with Placeholders Looks Like:

**Option 1: Using {{placeholders}}**
```
| ID | Title      | Category | Status   |
|----|------------|----------|----------|
| {{ID}} | {{Title}} | {{Category}} | {{Status}} |
```

**Option 2: Your template might already have filled text that needs to be replaced:**
```
| ID | Title      | Category | Status   |
|----|------------|----------|----------|
| 1  | Document A | Finance  | Approved |
```

In this case, you want to **replace** "1", "Document A", "Finance", "Approved" with NEW data extracted from another file.

## Two Scenarios:

### Scenario 1: Template with Placeholders ({{field}})
- Template has: `{{ID}}`, `{{Title}}`, `{{Category}}`
- System finds these placeholders
- Replaces them with extracted data

### Scenario 2: Template with Filled Text (Your Case)
- Template has: "1", "Document A", "Finance" (already filled)
- You want to REPLACE these with new data
- System should identify these as fields to replace

## The Solution

I'll enhance the system to:
1. **Detect placeholders** like `{{ID}}` (current)
2. **Detect filled text** that should be replaced (new feature)
3. Use AI to identify what text in your template should be replaced


