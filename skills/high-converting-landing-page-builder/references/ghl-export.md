# Funnel-Platform Export Reference (HighLevel / GoHighLevel and similar)

## Why bundled React apps fail
Custom-code blocks render HTML but do not run bundled JavaScript frameworks, so you get an empty root div and a blank page. Export pure static HTML + CSS + vanilla JS instead.

## Method 1: Custom HTML/JS element (recommended)
1. Open the funnel step in the page builder.
2. Add a **Custom HTML/JavaScript** element.
3. Open the code editor, delete the placeholder, paste your single static HTML file.
4. Save and preview in a new tab.
The editor may run in a cross-origin iframe, so code cannot be injected programmatically; paste manually.

## Method 2: Page-level custom code
Some versions allow header or body custom code in page settings. Paste the full HTML there, save and preview.

## Method 3: Redirect / embed
Host the built app on your own domain and point the funnel step at it. The funnel platform handles CRM, tagging and automations; your host serves the page. This keeps JavaScript features (calculator, popups, countdown) that the custom-code block may not support.

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| Blank page | Bundle pasted instead of static HTML | Rebuild as plain static HTML |
| Styles missing | CSS not inlined | Inline all style blocks |
| Fonts differ | Web font blocked | Use a font CDN link or system fallback |
| Form not capturing | Form not wired to the platform | Use the platform's native form element or its embed code |
