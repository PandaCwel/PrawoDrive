# PrawoDrive roadmap

## Phase 1 — app foundation
- [x] Responsive dashboard and navigation
- [x] Practice interaction and explanation panel
- [x] Local attempt history and basic statistics
- [x] Local nickname profile without backend
- [x] Device-only leaderboard for completed full exams
- [x] Optional Supabase authentication and cloud leaderboard
- [x] Daily official workbook discovery, validation and publishing

## Phase 2 — verified official catalogue
- [x] Deterministic parser and source version detection
- [x] Validate unique IDs, answer counts, correct answer, group and point values
- [x] Preserve original question text, translations and media references
- [x] Editorial explanation schema merged during each catalogue refresh
- [x] Export all questions to a review CSV
- [ ] Review and verify explanations/legal citations for all 3,518 questions
- [ ] Historical question-set versions and atomic activation of validated imports

## Phase 3 — full exam and media
- [x] Official 20 basic + 12 category-specific question composition
- [x] Official point distribution (74 max / 68 pass) and 25-minute timer
- [x] No-backtracking exam mode
- [x] Image viewer and browser-supported video player
- [x] Original WMV fallback and media archive extraction tool
- [ ] Confirm per-asset media rights and publish original media to an appropriate host
- [ ] iOS-compatible official video playback (requires an officially permitted compatible format)
- [ ] Review incorrect answers and spaced repetition

## Phase 4 — offline-first PWA
- [x] Web App Manifest and service-worker registration
- [x] Offline app shell and question catalogue cache
- [x] Android/iOS installation instructions
- [x] Static export for GitHub Pages
- [x] Automated GitHub Pages deployment workflow
- [ ] Real-device QA: iOS Safari, iPadOS and Android Chrome
- [ ] Add robust local-data export/import and storage quota handling

## Phase 5 — cloud and production
- [x] Optional cloud-synced exam and practice attempts
- [x] Optional public profiles and opt-in community leaderboard
- [ ] Category/topic analytics
- [ ] Privacy settings, account deletion and export
- [ ] Rate limiting, abuse protection and operational monitoring
- [ ] End-to-end tests and production environment checklist
