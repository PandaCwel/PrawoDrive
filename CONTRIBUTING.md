# Contributing to PrawoDrive

Thanks for helping build an open learning tool.

## Guidelines

- Keep the interface responsive and accessible (keyboard, focus states, readable contrast).
- Do not label original/demo content as official exam content.
- When adding explanations, include a legal basis and the date the law was checked.
- Keep source metadata and question-set versions attached to imported data.
- Never commit Supabase secrets, personal data or credentials.
- Do not commit government photographs/videos unless the individual asset's licence permits the intended use.
- Importer changes must fail closed on unknown workbook layouts or missing required fields.

## Development

```bash
npm install
npm run typecheck
npm run build
```

Use small pull requests with a clear description and screenshots for UI changes.
