# PrawoDrive 🚗

**Open-source platform for preparing for the Polish driving theory exam.**

PrawoDrive is a responsive learning app with practice questions, answer explanations, exam-style sessions, progress tracking and optional cloud accounts.

## Current implementation status

- [x] Responsive dashboard for mobile, tablet and desktop
- [x] Practice flow with immediate answer feedback and an explanation panel
- [x] Practice results, local history and optional cloud synchronisation
- [x] Supabase Auth integration (email registration/login) when credentials are configured
- [x] PostgreSQL schema with row-level security for profiles, questions and attempts
- [x] Daily official-source discovery, validation and question-bank publishing
- [x] Verified mapping and daily import of the Ministry's official text question catalogue
- [x] Official question wording, answers, points, categories and translations imported
- [ ] Browser playback of the separately licensed official multimedia archive
- [ ] Editorial explanations and legal citations for every official question
- [x] 32-question / 25-minute category B exam flow with official point distribution and 68/74 pass threshold (when the official dataset is available)
- [x] Cross-device attempt synchronisation and opt-in community leaderboard
- [ ] Production deployment and end-to-end testing

**Important:** The application now loads the official text catalogue from `public/data/questions.json` (version and counts are in `data/source-manifest.json`). If the dataset is unavailable, the UI falls back to five clearly labelled original demonstration questions. Official media files and authored legal explanations are not yet embedded. Do not treat demo-mode scores as a prediction of your WORD result.

## Stack

- Next.js App Router, React 19 and TypeScript
- Responsive custom CSS + Lucide icons
- Supabase Auth + PostgreSQL with RLS (optional)
- GitHub Actions scheduled source checks
- Python openpyxl for importing and validating the official workbook

## Run locally

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000. Without Supabase credentials the app runs in demo mode and stores progress in this browser only.

## Enable real accounts

1. Create a Supabase project.
2. Run [supabase/schema.sql](supabase/schema.sql) in the SQL editor.
3. Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in `.env.local`.
4. Enable email authentication in Supabase.
5. Configure the allowed redirect URLs in Supabase Auth.

The service-role key must never be exposed in client code. Account authentication is implemented; syncing learning attempts to the cloud and public leaderboard are still on the roadmap.

## Official question catalogue and automatic checks

The Ministry's public page links to the candidate question catalogue and separate multimedia archives:

https://www.gov.pl/web/infrastruktura/prawo-jazdy

The daily GitHub Action reads the Ministry page, discovers the currently linked XLSX catalogue (rather than relying on a fixed attachment URL), downloads it, fingerprints it and inspects sheet names/rows. It validates the approved `katalog` worksheet, excludes the separate `W trakcie weryfikacji` sheet, and publishes `public/data/questions.json` with source attribution and a checksum. The importer fails closed on unknown columns, duplicate IDs, invalid answer keys or invalid point values. Media filenames are preserved as references; the separate audiovisual archives are not copied. The public dataset contains official questions and answers, but not official explanations.

### Media and licensing

The Ministry page distinguishes text from audiovisual materials: it states CC BY-SA 4.0 for text materials (excluding audiovisual materials) and CC BY-NC-ND 4.0 for audiovisual materials unless otherwise indicated. For that reason this repository does not mirror the photo/video archives. Read [NOTICE.md](NOTICE.md) and verify asset-specific terms before reuse.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please do not add invented questions labelled as official or upload Ministry media without checking its licence.

## License

PrawoDrive application code: MIT. Third-party question text and media are subject to their own terms; see [NOTICE.md](NOTICE.md).
