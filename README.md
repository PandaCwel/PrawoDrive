# PrawoDrive 🚗

**Open-source platform for preparing for the Polish driving theory exam.**

PrawoDrive brings together a question bank, guided learning, realistic mock exams, explanations, progress analytics and community features in one responsive application.

> **Data notice:** The repository contains application code and an importer, not a copied dump of official exam questions or media. Official question-bank assets are subject to their own rights and redistribution terms. The importer is designed to fetch and validate the currently published source before importing it.

## Planned features

- Responsive dashboard for phones, tablets and desktops
- Account registration, login and password recovery (Supabase Auth)
- Practice mode with explanations and review of mistakes
- Exam simulation: 20 basic + 12 specialist questions, 25 minutes, pass threshold 68/74
- Progress statistics, topic breakdown and learning streaks
- Question-bank version tracking and automatic update workflow
- Community leaderboard with privacy-conscious public profiles
- Polish-first interface and accessible keyboard navigation

## Stack

- Next.js App Router + React + TypeScript
- CSS design system (no heavy UI framework)
- Supabase Auth + PostgreSQL (optional; local demo works without credentials)
- GitHub Actions for scheduled source checks and import validation

## Run locally

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000. Without Supabase credentials the app runs in demo mode and stores practice progress locally in the browser. Demo mode is not a production authentication system.

## Supabase setup

1. Create a Supabase project.
2. Run [supabase/schema.sql](supabase/schema.sql) in the SQL editor.
3. Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
4. Enable email authentication in Supabase.

Never put a service-role key in browser code.

## Official question bank

The source of truth must be the current publication from the Polish Ministry of Infrastructure. The scheduled workflow checks the configured source page, records source/version metadata and runs importer validation. It must not silently overwrite a known-good dataset when the source format changes or validation fails.

Question explanations authored by PrawoDrive are editorial learning aids and are kept separate from official question wording and answers. Each explanation should cite a legal basis and its verification date.

## Project status

The first application scaffold is being built. The demo experience is usable without external services; production accounts, a verified official-data adapter and deployment configuration require environment setup.

## License

Application code: MIT. This license does not grant rights to third-party question text, photographs, videos, logos or other official media. See [NOTICE.md](NOTICE.md).
