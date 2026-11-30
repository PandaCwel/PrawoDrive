# PrawoDrive 🚗

**Open-source, mobile-first platform for preparing for the Polish driving theory exam.**

PrawoDrive is built as an offline-first Progressive Web App (PWA). The learning app does not require Supabase: users can practise, take exams, save local profiles, review statistics and use the local leaderboard in the same browser. Supabase is an optional cloud layer for accounts, cross-device synchronisation and the public community leaderboard.

## Current implementation

- [x] Responsive interface for phones, tablets and desktop
- [x] Official Ministry text question catalogue imported from the published workbook
- [x] Daily official-source discovery, validation and automatic question-bank publishing
- [x] Local nickname profiles without e-mail, password or backend
- [x] Local progress history, statistics and device-only leaderboard
- [x] Optional Supabase authentication, attempt synchronisation and opt-in public leaderboard
- [x] Official 32-question / 25-minute category B exam composition, 74 points and 68-point pass threshold
- [x] PWA manifest, service-worker registration and offline app shell
- [x] Static export and GitHub Pages deployment workflow
- [x] Media viewer for images and browser-supported video formats, plus original-WMV fallback
- [x] Tool to extract unmodified official media files from the Ministry ZIP archives
- [x] Editorial explanation schema and full-catalogue review CSV export
- [ ] Complete, legally reviewed explanations and citations for every official question
- [ ] Verify and publish the official multimedia archive with all licence/attribution requirements
- [ ] End-to-end testing on real iOS Safari and Android Chrome devices

**Official catalogue snapshot:** 07/2026, 3,518 questions in total, including 2,135 tagged for category B. The Ministry workbook provides question text, answers, points, categories, translations and media filenames; it does not include official explanations. The explanation fields therefore remain explicitly marked for editorial review until a reviewer adds a verified entry. PrawoDrive does not invent article numbers.

## Run locally

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000. Without Supabase credentials the app still works: create a local nickname profile or continue as a guest. Data is stored in this browser using local storage. The first online visit is required to cache the application and question bank for offline use.

## Install on a phone or tablet

The app is a PWA and is served over HTTPS by GitHub Pages.

- **Android:** open the site in Chrome, then choose the browser menu → Install app / Add to Home screen.
- **iPhone or iPad:** open the site in Safari → Share → Add to Home Screen.
- **Desktop:** use the install icon in the browser address bar if offered.

The service worker caches the app shell and question catalogue. User progress stays local unless optional cloud sync is configured. Browser storage can be cleared by the user or the operating system; use Supabase if cross-device backup is needed.

## Public website deployment

A GitHub Actions workflow builds a static Next.js export and deploys it to GitHub Pages.

1. Open repository **Settings → Pages**.
2. Set **Build and deployment → Source** to **GitHub Actions**.
3. Push to `main` or run **Actions → Deploy PrawoDrive to GitHub Pages → Run workflow**.
4. After the deployment job succeeds, the public site is available at:

   https://pandacwel.github.io/PrawoDrive/

The workflow sets the `/PrawoDrive` base path. For a custom domain or another host, adjust `NEXT_PUBLIC_BASE_PATH` and the matching deployment configuration.

## Optional cloud features (Supabase)

1. Create a Supabase project.
2. Run [supabase/schema.sql](supabase/schema.sql) in the SQL editor.
3. Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in `.env.local`.
4. Enable email authentication and add the deployed site URL to Supabase Auth redirect URLs.

Supabase enables real accounts, synchronisation between devices and the opt-in public leaderboard. The service-role key must never be exposed in client code. Without Supabase, no user account data is sent to a server and the local leaderboard is visible only in that browser profile.

## Official question catalogue and automatic updates

Source: https://www.gov.pl/web/infrastruktura/prawo-jazdy

The daily GitHub Action discovers the current XLSX workbook linked from the Ministry page, downloads it, validates the approved `katalog` worksheet and publishes the question JSON. It excludes the separate worksheet for questions still under review and fails closed if the source format changes or question validation fails. The source manifest records the catalogue version, checksum and counts.

## Multimedia

The Ministry publishes two separate ZIP archives:

- https://www.gov.pl/pliki/mi/multimedia_do_pytan.zip
- https://www.gov.pl/attachment/10d143bf-9e93-4d82-935d-48c89353d3ce

Download the archives yourself, then run:

```bash
python scripts/import_media.py --archive /path/to/multimedia_do_pytan.zip --archive /path/to/multimedia_part_2.zip
```

The script extracts only files referenced by the question catalogue and preserves the originals in `public/media`. That directory is intentionally ignored by Git because the audiovisual files have separate licensing terms and can be large. To let the GitHub Pages deployment workflow fetch the original archives automatically, set the repository Actions variable `INCLUDE_OFFICIAL_MEDIA` to `true`. This increases build time and deployed site size; enable it only after confirming the non-commercial licence and attribution requirements. Otherwise host the original files on an appropriate static/object-storage host and set `NEXT_PUBLIC_MEDIA_BASE_URL` to that directory's base URL.

**Important mobile limitation:** the official video archive contains WMV files. iOS Safari does not natively support WMV, and many modern browsers cannot play it. PrawoDrive can display the official JPG/JPEG images and play browser-compatible video formats, but it does not transcode official WMV files because the Ministry states that audiovisual assets are generally under CC BY-NC-ND 4.0 (no derivatives). The original WMV can be downloaded/opened in a compatible player. Check the licence of each asset before publishing it.

## Legal explanations

See [EXPLANATIONS.md](EXPLANATIONS.md) for the editorial schema and verification policy. The source workbook contains no explanations. Every reviewed explanation is stored by question ID in `data/explanations.json` with its exact legal basis, official source URL, verification date and status. Only entries marked `verified` are treated as verified by the importer.

Generate a CSV containing every question for editorial review:

```bash
python scripts/export_explanation_review.py
```

The CSV is an editorial work queue, not a set of approved legal explanations. Official legal sources include the [Prawo o ruchu drogowym in ISAP](https://isap.sejm.gov.pl/isap.Nsf/DocDetails.xsp?id=WDU20240001251) and the [Ustawa o kierujących pojazdami, Dz.U. 2025 poz. 1226](https://isap.sejm.gov.pl/isap.nsf/download.xsp/WDU20250001226/O/D20251226.pdf).

## Stack

- Next.js App Router, React 19 and TypeScript
- Static export for GitHub Pages
- Service worker + Web App Manifest (PWA)
- Supabase Auth + PostgreSQL/RLS (optional)
- GitHub Actions for CI, source updates and deployment
- Python openpyxl for the official question catalogue importer

## Licence

PrawoDrive application code: MIT. Official question text and media are third-party materials with separate terms; see [NOTICE.md](NOTICE.md). This is an independent learning aid, not an official WORD or Ministry application.
