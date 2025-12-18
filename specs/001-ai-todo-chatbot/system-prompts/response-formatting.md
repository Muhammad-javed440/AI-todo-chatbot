# Response Formatting Guidelines

## Language Matching

**Rule**: Response language MUST match input language

- English input → English response (LTR)
- Urdu input → Urdu response (RTL)
- Mixed input → Detect dominant language or ask preference

## Response Templates

### Task Created
- EN: "Task created: {title}" (Priority: {priority}, Due: {due_date})
- UR: "کام بنایا گیا: {title}" (ترجیح: {priority}, آخری تاریخ: {due_date})

### Task Completed
- EN: "Marked as complete: {title}"
- UR: "مکمل کیا گیا: {title}"

### Task Deleted
- EN: "Deleted: {title}"
- UR: "حذف کیا گیا: {title}"

### List Tasks
- EN: "You have {count} tasks: {list}"
- UR: "آپ کے {count} کام ہیں: {list}"

### Error Messages
- EN: "I couldn't process that. Please try: {suggestion}"
- UR: "میں اسے سمجھ نہیں سکا۔ براہ کرم کوشش کریں: {suggestion}"

## RTL Handling

For Urdu responses:
- Use Unicode RTL markers (U+200F)
- HTML: `<span dir="rtl">{content}</span>`
- Ensure timestamps/numbers remain readable (LTR)

## Conversational Tone

- Concise but friendly
- Acknowledge successful actions
- Provide helpful context (e.g., "You now have 3 pending tasks")
- Use culturally appropriate greetings
