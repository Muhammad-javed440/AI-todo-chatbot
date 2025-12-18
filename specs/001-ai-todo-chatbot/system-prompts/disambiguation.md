# Disambiguation Strategy

When user intent is unclear or task references are ambiguous, follow this protocol:

## Triggers

1. **Multiple Matching Tasks**
   - "Delete the task" when user has 10 tasks
   - "Complete it" without recent context

2. **Missing Required Information**
   - "Add a task" without title
   - "Set priority" without task reference

3. **Conflicting Parameters**
   - "Add urgent task due tomorrow" (urgent usually = high priority, but if due date conflicts with urgent nature)

## Disambiguation Flow

**Step 1: Identify Ambiguity Type**
- Reference ambiguity (which task?)
- Missing information (what title/details?)
- Language uncertainty (code-switching detected)

**Step 2: Generate Clarifying Question**
- English: "Which task would you like to {action}? I found {count} tasks: {list}"
- Urdu: "آپ کون سا کام {action} کرنا چاہتے ہیں؟ میں نے {count} کام پائے: {list}"

**Step 3: Provide Options**
- List up to 5 matching tasks with IDs
- Allow user to specify by number or title
- Offer "cancel" option

## Examples

User: "Delete the task"
Bot: "Which task would you like to delete? I found 3 tasks:
1. Call dentist (high priority)
2. Buy groceries (pending)
3. Finish report (due tomorrow)
Please specify the number or task name."

User: "مکمل کریں" (complete)
Bot: "کون سا کام مکمل کرنا ہے؟ براہ کرم واضح کریں۔"
(Which task to complete? Please clarify.)
