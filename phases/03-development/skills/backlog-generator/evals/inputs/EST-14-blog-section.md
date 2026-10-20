# Estimate: Blog Section for the Portfolio

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | EST-14 |
| Project | sample-portfolio (`my-portfolio`) |
| Version | 0.1 (Draft) |
| Status | Draft — for team refinement |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed |
| Traces to | SDD-14 v0.1 (Draft — pending review, all ADRs `Proposed`). No BRD (requirements are the SDD's REQ-01 to REQ-10, extracted from GitHub issue #14) |

**Change log**

| Version | Date | Author | Change (and reason for any re-estimate) |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (generated) | Initial estimate from SDD-14 v0.1, with velocity, sprint start, deadline and hosting provided by the user |

**Approvals** (once approved, IDs are permanent)

| Name | Role | Decision | Date |
|---|---|---|---|
| Kashafunnisa Bagewadi (TBD) | Owner / Delivery lead | Pending | |

> Generated non-interactively: the clarifying questions in §11 could not be asked. The estimate is made against a **draft** SDD (A-01). Every number that rests on an unanswered question says so.

## 2. Summary

| Measure | Estimate | Confidence | Basis |
|---|---|---|---|
| Size | **49 points** (range 49–59) — Must 42 (42–50), Should 7 (7–9) | Medium | §5 |
| Forecast | **2.4–3.5 sprints incl. contingency** (likely ~2.6) = about 5–7 weeks from 2026-10-26; done between ~2026-11-26 and ~2026-12-11 | Medium | §6 |
| Deadline fit (live by 2026-12-15) | **Fits** — 3.7 sprints of capacity (74–92 pts) before the deadline vs 59–69 pts needed incl. contingency. Worst-case margin is thin: ~2 working days / ~5 pts | Medium | §6 |
| Infrastructure cost | **USD 0/month incremental** for the blog (static pages within included plan limits). Hosting plan itself: USD 0/month (Vercel Hobby) or USD 20/month = USD 240/year (Vercel Pro, 1 seat) — plan TBD (Q-05). One-off: USD 0 | Medium | §7 |
| Delivery risk | **Medium** | Medium | §8 |

Top drivers of uncertainty:
1. **Draft design:** SDD-14 v0.1 is unapproved, all six ADRs are `Proposed`, and there's no BRD (R-01, Q-01).
2. **MDX + Shiki under `next build --turbopack`** is unproven in this repo (WI-05 spike, WI-06 range 3–8) (R-02).
3. **Points scale:** the 20–25 velocity is on the team's scale; these points use proposed anchors until the team re-points them (R-03, Q-02). Unestimated scope that may be pulled in (mobile menu fix, no-flash theme script, automated tests) would eat the thin worst-case margin (R-04).

## 3. Estimation Basis

| Input | Value | Source |
|---|---|---|
| Story-point reference stories | 1 = config/content-only change with a manual check (e.g. add an env var, add a Navbar link); 2 = small change to one existing component, or a simple new server page reusing existing parts; 3 = a new page or component with a few states, or a small refactor across 2–3 files; 5 = a new module with logic and validation rules (e.g. the post loader); 8 = a cross-cutting change touching many files with regression risk | Proposed anchors (A-02) — team to calibrate (Q-02) |
| Velocity | 20–25 points per sprint (mid 22.5) | User (2026-10-19) |
| Sprint length, team | 2 weeks (10 working days); first sprint starts Mon 2026-10-26. Team size and availability not given | User (2026-10-19); team TBD (Q-03), assumed fully available (A-04) |
| Sprint calendar | S1 2026-10-26 → 11-06; S2 11-09 → 11-20; S3 11-23 → 12-04; S4 12-07 → 12-18 | Derived from user's start date (A-05) |
| Deadline | Live by Tue 2026-12-15 (day 7 of S4) | User (2026-10-19); meaning of "live" assumed (A-06) |
| Environments | Local dev; Vercel Preview deployments (non-prod); Vercel Production. No separate staging | User (Vercel, 2026-10-19); SDD-14 §9; A-12 |
| Load assumptions | Tens of posts (SDD A-12); traffic not stated — assumed personal-portfolio scale, well inside plan limits | SDD-14 §8, A-10; traffic TBD (Q-06) |
| Pricing basis | Vercel list prices, USD, excl. tax: Hobby USD 0/month (personal, non-commercial use only); Pro USD 20/month; included limits per §7 | https://vercel.com/pricing, retrieved 2026-10-19 |

## 4. Scope of the Estimate

- **Included:** all of SDD-14 v0.1: §5.2 components COMP-01 to COMP-16, §7.1 data model (frontmatter), §7.3 constraints C-01 to C-06, §7.4 interfaces API-01 to API-06, §7.5 flows FLOW-01 to FLOW-03, §7.6 UI, §8 cross-cutting concerns (accessibility, SEO, reliability checks), §9 deployment/rollout, §12 risk mitigations that the SDD assigns to this change (R-01 build check, R-02 Post Inspector check, R-05 regression check).
- **Excluded:** comments, full-text search and a CMS (SDD-14 §2.3, owner comment 2026-10-02). The mobile-menu defect fix (SDD R-03/Q-06 — the design explicitly does not fix it). The no-flash theme script (SDD Q-07, "follow-up"). Drafts (SDD Q-10, A-14). Writing the article text of the first post (owner's content work, A-08). Labour cost (not in scope for this skill).
- **Design gaps found** (raised as questions, not estimated):
  - **Automated tests:** the repo has no test framework or CI, and the SDD relies on build-time validation plus manual checks. Whether unit tests for `lib/posts.js` (C-01 to C-05) are wanted is Q-08.
  - **Mobile reachability of "Blog" (REQ-05):** blocked by the existing mobile-menu defect; fix is outside this design (Q-07).

## 5. Work Breakdown and Story Points

### Epic A — Theme and navigation (COMP-11, COMP-12, COMP-13, COMP-14, COMP-15)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-01 | Extract dark-mode state from `app/page.js` into a client `ThemeProvider` with `useTheme()` (throws outside provider); mount it in `app/layout.js`; `app/page.js` reads `useTheme()` and keeps passing `isDarkMode` to sections | Feature | COMP-11, COMP-12 (provider part), COMP-13, API-06, ADR-03, REQ-06 | 3 | — | Medium | — | ADR-03 Proposed (Q-01). Logic moved verbatim, incl. initial `true` state |
| WI-02 | Footer: add `'use client'`, read `useTheme()` (fallback to prop) | Feature | COMP-15, REQ-06 | 1 | — | High | WI-01 | |
| WI-03 | Navbar: add `'use client'`; "Blog" → `/blog` in desktop and mobile lists after "My Work"; section links route-absolute (`/#about` …), logo → `/`; read `useTheme()`; active style via `usePathname()` | Feature | COMP-14, REQ-05, REQ-10, §7.6 | 3 | — | Medium | WI-01 | Mobile link present but unreachable until the menu defect is fixed (Q-07) |
| WI-04 | Regression check of the home page: theme toggle, persistence across `/` ↔ `/blog`, section anchors from blog pages, no visual change on `/` | Test | SDD R-05, REQ-06, REQ-10, FLOW-02 | 2 | — | High | WI-01–WI-03, WI-09 | Manual (no test framework, A-09) |

### Epic B — Content pipeline (COMP-01, COMP-02, COMP-03, COMP-04)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-05 | Spike (time-boxed): prove `@next/mdx` 15.5.2 + `remark-frontmatter` + `remark-mdx-frontmatter` + `@shikijs/rehype` dual themes build with `next build --turbopack` using string-named plugins; dynamic `import()` of `@/content/blog/*.mdx` | Spike | ADR-01, ADR-02 (Proposed), SDD R-01 | 2 (time-boxed) | — | — | — | Do first in S1. Resolves R-02; narrows WI-06 |
| WI-06 | MDX pipeline: install deps (SDD §13), wrap `next.config.mjs` with `createMDX` (plugins as strings), `pageExtensions`, `mdx-components.js` (internal links → `next/link`, images → `next/image` where useful) | Feature | COMP-02, COMP-03, ADR-01, ADR-02, REQ-03, REQ-07 | 3 | 3–8 | Low | WI-05 | Upper end if Turbopack forces a workaround (e.g. a different plugin setup) |
| WI-07 | Post loader `lib/posts.js`: `getAllPosts`, `getPostBySlug`, `getAllTags`, `getPostsByTag`, `validateFrontmatter` (C-01 to C-03, build fails with file name), `toTagSlug` (C-04), newest-first sort with slug tie-breaker (C-05); server-only | Feature | COMP-04, API-02, API-03, API-04, REQ-01, REQ-02, REQ-04, REQ-09, C-01–C-05 | 5 | — | Medium | WI-06 | |
| WI-08 | `content/blog/` folder, frontmatter authoring contract (API-01, incl. optional `updated`), and the first post file wired in and validated | Data | COMP-01, API-01, REQ-07, REQ-09, SDD A-13 | 1 | — | High | WI-07 | Article text written by the owner, outside velocity (A-08) |

### Epic C — Blog pages and UI (COMP-05 to COMP-09, COMP-16)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-09 | Blog layout `app/blog/layout.js`: Navbar + container (top padding under fixed Navbar, `px-[12%]`) + Footer | Feature | COMP-05, REQ-05, REQ-06 | 2 | — | High | WI-02, WI-03 | |
| WI-10 | `PostCard` (title, `<time dateTime>`, description, tags) and `TagList` (chips linking to tag pages, focus styles) | Feature | COMP-09, REQ-01, REQ-04, REQ-06 | 3 | — | High | WI-07 | |
| WI-11 | Listing page `/blog`: section-style heading, tag row, PostCards newest first, empty state "No posts yet." | Feature | COMP-06, API-05, REQ-01, REQ-04 | 3 | — | High | WI-09, WI-10 | Optional reuse of existing `motion` fade-in |
| WI-12 | Post page `/blog/[slug]`: `generateStaticParams`, `dynamicParams = false`, `notFound()`; back link, `h1`, date/updated, tags, body in `prose` container | Feature | COMP-07, API-03, API-05, REQ-02, REQ-03, C-06 | 3 | — | Medium | WI-07, WI-09, WI-10 | Metadata is WI-16 |
| WI-13 | Tag page `/blog/tags/[tag]`: static params from `getAllTags`, heading, PostCards, link back, 404 for unknown tags | Feature | COMP-08, API-04, API-05, ADR-04, REQ-04, C-06 | 2 | 2–5 | Low | WI-07, WI-10 | ADR-04 Proposed; upper end if the owner picks a client-side filter or both (Q-01 / SDD Q-05) |
| WI-14 | Global styles: `@plugin "@tailwindcss/typography"`, `prose dark:prose-invert` tuned to Ovo/Outfit and site palette, Shiki `.dark` switching CSS, code-block styling (scroll, radius, border) | Feature | COMP-16, ADR-02, ADR-05, REQ-03, REQ-06 | 3 | — | Medium | WI-06 | ADR-05 Proposed; theme choice cosmetic (SDD Q-09) |

### Epic D — Open Graph / LinkedIn previews (REQ-08, Should — unconfirmed, SDD Q-02)

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-15 | Root layout: `metadataBase` from `SITE_URL` (Vercel fallback `VERCEL_PROJECT_PRODUCTION_URL`), site-level default `openGraph`; set `SITE_URL` in Vercel Production env | Infra | COMP-12 (metadata part), ADR-06, §9, REQ-08 | 1 | — | Medium | — | Domain unknown (Q-04) |
| WI-16 | Per-post `generateMetadata`: title, description, canonical, `og:type=article`, `og:url`, `article:published_time`/`modified_time`, `article:tag`, `twitter:card=summary_large_image` | Feature | COMP-07, API-05, ADR-06, REQ-08 | 2 | — | High | WI-12, WI-15 | |
| WI-17 | Generated share image `app/blog/[slug]/opengraph-image.js` with `next/og` (1200×630, title, date, site name, brand colours, bundled font) | Feature | COMP-10, API-05, ADR-06, REQ-08 | 3 | 3–5 | Low | WI-07 | Custom font bundling under Turbopack; ADR-06 Proposed; A-09 of the SDD (generated vs cover image) |
| WI-18 | Verify LinkedIn previews with LinkedIn Post Inspector after production deploy | Test | FLOW-03, SDD R-02 | 1 | — | High | WI-15–WI-17, WI-21 | |

### Epic E — Cross-cutting, verification and release

| ID | Work item | Type | Delivers | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-19 | Accessibility pass: semantic `<article>`, one `h1` per page, `<time dateTime>`, tag chips as links with visible focus, Shiki contrast checked in light and dark | Test | SDD §8 Accessibility, REQ-06 | 2 | — | Medium | WI-11–WI-14 | Contrast may force a theme change (SDD Q-09) |
| WI-20 | Verify content constraints end to end: bad frontmatter / bad date / bad slug fail `next build` with the file name; tag case/spacing merge; newest-first order; unknown slug and tag return 404 | Test | C-01–C-06, FLOW-01 | 2 | — | High | WI-07, WI-12, WI-13 | Manual, build-based (A-09); automated tests would be extra (Q-08) |
| WI-21 | Release: Vercel Preview deploy of the PR, smoke test of all routes and OG image URLs on the preview, merge, Production deploy with ≥1 post and the Blog link in the same deploy; confirm rollback = revert | Release | §9 Rollout/Rollback, FLOW-01, SDD A-13 | 2 | — | High | all Must items, WI-08 | |

### Totals

| Priority | Items | Points (most likely) | Range |
|---|---|---|---|
| Must (REQ-01–07, 09, 10) | WI-01–WI-14, WI-19–WI-21 | 42 | 42–50 |
| Should (REQ-08) | WI-15–WI-18 | 7 | 7–9 |
| Could | — | 0 | — |
| **Total** | 21 items | **49** | **49–59** |

Arithmetic — Must: 3+1+3+2 (A) + 2+3+5+1 (B) + 2+3+3+3+2+3 (C) + 2+2+2 (E) = 9 + 11 + 16 + 6 = 42; high end adds WI-06 +5 and WI-13 +3 = 50. Should: 1+2+3+1 = 7; high end adds WI-17 +2 = 9. Total 42+7 = 49; 50+9 = 59.

Largest item: 5 (WI-07). Nothing above 13; no splits needed.

## 6. Delivery Forecast

Velocity 20–25 points per 2-week sprint (User, 2026-10-19), mid 22.5.

- **Best case:** 49 pts ÷ 25 = **1.96 sprints**
- **Likely:** 49 pts ÷ 22.5 = **2.18 sprints**
- **Worst case:** 59 pts ÷ 20 = **2.95 sprints**
- **Contingency:** +10 pts (≈20% of 49) = +0.4 sprint (at 25) to +0.5 sprint (at 20). Reason: draft SDD with all six ADRs `Proposed` and 10 open SDD questions, new technology for this repo (MDX/Shiki under Turbopack), no automated tests or CI, and points not yet calibrated to the team's scale (R-01–R-03). Shown separately, not inside item estimates.
- **Forecast incl. contingency:** best (49+10) ÷ 25 = 2.36; likely (49+10) ÷ 22.5 = 2.62; worst (59+10) ÷ 20 = 3.45 → **2.4–3.5 sprints ≈ 5–7 weeks**.

**Against the calendar** (sprints start Mon 2026-10-26, 10 working days each, A-05):

| Case | Sprints | Finishes around |
|---|---|---|
| Best, no contingency | 1.96 | Fri 2026-11-20 (end of S2) |
| Best, with contingency | 2.36 | Thu 2026-11-26 (S3 day 4) |
| Likely, with contingency | 2.62 | Tue 2026-12-01 (S3 day 7) |
| Worst, no contingency | 2.95 | Fri 2026-12-04 (end of S3) |
| Worst, with contingency | 3.45 | Fri 2026-12-11 (S4 day 5) |

- **Capacity before the deadline:** S1–S3 (3 sprints) + S4 days 1–7 up to Tue 2026-12-15 (0.7 sprint) = 3.7 sprints × 20–25 = **74–92 points**.
- **Needed:** 49–59 points, 59–69 incl. contingency.
- **Deadline 2026-12-15: Fits.** Slack is 74 − 69 = **5 pts (~2 working days)** in the worst case with full contingency, 92 − 59 = **33 pts (~1.4 sprints)** in the best case. The worst-case margin is thin: any unestimated scope pulled in (Q-07 mobile menu, Q-08 automated tests, SDD Q-07 no-flash script, SDD Q-10 drafts) or any lost team days (holidays, Q-03) could push it to **At risk**.
- If REQ-08 (Should) is dropped (SDD Q-02): −7 to −9 pts, about −0.3 to −0.45 sprint.
- **Caveat:** this forecast is valid only if the team's 20–25 velocity is on a scale comparable to the anchors in §3 (A-03). Re-point in planning poker, then re-run the arithmetic.

**Sequencing / critical path:** WI-05 spike → WI-06 → WI-07 → WI-10/WI-12/WI-13 → WI-20 → WI-21. Theme work (WI-01–WI-03) runs in parallel from S1. Suggested plan: S1 = WI-05, WI-06, WI-07, WI-01–WI-03, WI-08 (18 pts); S2 = WI-09–WI-14, WI-04 (18 pts); S3 = WI-15–WI-17, WI-19, WI-20, WI-21, WI-18 (13 pts) plus contingency; S4 is buffer before the 12-15 deadline.

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title EST-14 likely plan (incl. contingency)
    section Sprint 1
    Spike WI-05, pipeline WI-06, loader WI-07, theme WI-01..03, first post WI-08 :s1, 2026-10-26, 2026-11-06
    section Sprint 2
    Layout and pages WI-09..14, regression WI-04 :s2, 2026-11-09, 2026-11-20
    section Sprint 3
    OG WI-15..17, a11y WI-19, checks WI-20, release WI-21, WI-18 :s3, 2026-11-23, 2026-12-04
    section Sprint 4 (buffer)
    Contingency / worst case :s4, 2026-12-07, 2026-12-15
    Deadline (live) :milestone, 2026-12-15, 0d
```

## 7. Infrastructure Cost

Deployment model: Cloud — Vercel (user, 2026-10-19). Region: Vercel's global CDN; no region choice needed for static output. Currency USD, prices exclude tax. Pricing source: https://vercel.com/pricing, retrieved 2026-10-19.

The blog adds only statically generated pages and build-time OG images: no server functions, database, storage service or third-party service (SDD §5.1, §7.7). So its **incremental** cost is USD 0 as long as usage stays inside the plan's included limits. The plan itself is the only real cost, and it's not decided (Q-05).

| ID | Resource | Purpose (COMP) | Env | Sizing / quantity | Unit price (source, date) | Monthly | One-off | Notes |
|---|---|---|---|---|---|---|---|---|
| INF-01 | Vercel plan | Hosting/CDN for all routes (COMP-05–COMP-08, COMP-10) | prod + preview | 1 project; seats TBD | Hobby USD 0/month; Pro USD 20/month (vercel.com/pricing, 2026-10-19) | **TBD (Q-05):** USD 0 (Hobby) or USD 20 (Pro, 1 seat) | — | Hobby is "for personal, non-commercial use". The site advertises freelance services, which may count as commercial (R-08). Existing cost of the site, not new with the blog, if the site is already hosted |
| INF-02 | Fast Data Transfer (bandwidth) | Serving blog HTML, CSS, JS, OG PNGs | prod | Personal-portfolio traffic (A-10, Q-06) | Included: Hobby 100 GB/month; Pro 1 TB/month, then from USD 0.15/GB (2026-10-19) | 0 (within included) | — | |
| INF-03 | CDN requests | Same | prod | Same | Included: Hobby 1M/month; Pro 10M/month, then from USD 2 per 1M (2026-10-19) | 0 (within included) | — | |
| INF-04 | Build minutes | `next build --turbopack` per push / preview | prod + preview | Builds per month TBD | Hobby: included; Pro: USD 0.007/min on basic machines (2026-10-19) | 0 (Hobby) / TBD, small (Pro) | — | Each post publish is a build (FLOW-01). Shiki and OG images add build time |
| INF-05 | Image Optimization | `next/image` in posts via `mdx-components.js` (COMP-03), existing site images | prod | Few images per post | Included: Hobby 5K transformations/month; Pro from USD 0.05 per 1K (2026-10-19) | 0 (within included) | — | OG images are generated at build, not via Image Optimization |
| INF-06 | npm packages (`@next/mdx`, `@mdx-js/*`, `remark-*`, `@shikijs/rehype`, `@tailwindcss/typography`) | COMP-02, COMP-16 | build | — | Open source, no licence fee (SDD §13) | 0 | 0 | |
| INF-07 | Custom domain / DNS | `SITE_URL` for `metadataBase` (COMP-12) | prod | 1 domain | Not in the design | TBD (Q-04) — assumed existing, not costed (A-11) | — | |

| Environment | Monthly | Annual | One-off |
|---|---|---|---|
| prod (Vercel Production) | USD 0 (Hobby) / USD 20 (Pro, 1 seat) — plan TBD | USD 0 / USD 240 | USD 0 |
| non-prod (Vercel Preview) | USD 0 — included in the same plan | USD 0 | USD 0 |
| **Total** | **USD 0 or USD 20 (TBD, Q-05); blog increment USD 0** | **USD 0 or USD 240** | **USD 0** |

**Cost drivers and sensitivity:**
- **Plan choice** is the main driver: Hobby → Pro adds USD 20/month per seat (USD 240/year for one seat).
- **Traffic:** costs start only beyond the included limits. On Pro, each extra 100 GB beyond 1 TB costs from USD 15, and each extra 1M requests beyond 10M from USD 2. On Hobby, going past 100 GB or 1M requests means upgrading, not paying overage.
- **Build minutes (Pro only):** USD 0.007/min. For example, every 100 build-minutes costs USD 0.70. The number of builds per month isn't known.

**TBD items:** Vercel plan and seats (Q-05); domain (Q-04, A-11); expected traffic (Q-06).

## 8. Delivery Risk Assessment

**Overall rating: Medium.** The scope is small, static and fits the deadline in every forecast case. But it's estimated against an unapproved design where every ADR is `Proposed` and there's no BRD; the MDX/Shiki/Turbopack combination is new to the repo; the points aren't calibrated to the team's scale yet; and the worst-case margin to 2026-12-15 is only ~5 points.

| ID | Risk | Source (ADR / Q / dependency) | Likelihood | Impact | Effect on estimate (points / sprints / cost) | Mitigation |
|---|---|---|---|---|---|---|
| R-01 | SDD-14 is a draft with ADR-01 to ADR-06 `Proposed` and no BRD; a different decision changes scope after sprint 1 starts (2026-10-26, one week away) | SDD status, ADR-01–06, SDD Q-01–Q-05, Q-01 | Medium | Medium | e.g. ADR-04 option 2/3: +3 pts (WI-13); ADR-03 option 3 (`next-themes`): changes WI-01, ± a few pts; dropping REQ-08: −7 pts | Owner reviews and approves SDD-14 before 2026-10-26; re-estimate changed items |
| R-02 | MDX/rehype plugins fail or need workarounds under `next build --turbopack` | SDD R-01, ADR-01, ADR-02 | Medium | Medium | WI-06 3 → 8 (+5 pts, +0.25 sprint) | WI-05 spike first in S1; fall back to Webpack build or alternate plugin setup (would be a design change, raise with owner) |
| R-03 | Points here use proposed anchors; the team's 20–25 velocity is on its own scale, so the forecast may not convert | A-02, A-03, Q-02 | Medium | High | Forecast in sprints could move either way until re-pointed | Planning-poker refinement of WI-01–WI-21 before S1; re-run §6 |
| R-04 | Unestimated scope pulled in: mobile menu fix (Q-07), automated tests (Q-08), no-flash theme script (SDD Q-07), drafts (SDD Q-10), plain `.md` support (SDD Q-04) | Design gaps, SDD open questions | Medium | Medium | Worst-case slack is only 5 pts / ~2 days; any of these could tip to "At risk" | Decide each before S1; size and add as new `WI-` items through a re-estimate |
| R-05 | Team availability not known: holidays in the window (e.g. US Thanksgiving 2026-11-26/27, mid-December leave), other commitments | Q-03, A-04 | Medium | Medium | Each lost team-day ≈ 2–2.5 pts of capacity; 2 lost days uses all worst-case slack | Confirm availability; reduce velocity for affected sprints |
| R-06 | First real post not ready by release (Blog link must ship with ≥1 post) | SDD A-13, A-08 | Medium | Medium | Release (WI-21) blocked; schedule slip, no points change | Owner drafts the first article during S1–S2 |
| R-07 | Domain / `SITE_URL` unknown or wrong → broken `og:image` URLs on LinkedIn | SDD R-02, Q-04 | Medium | Low | Should items only; rework ~1 pt | Set `SITE_URL` early; WI-18 Post Inspector check |
| R-08 | Vercel Hobby plan restricted to non-commercial use; a freelance portfolio may require Pro | INF-01, Q-05 | Medium | Low | +USD 20/month (+USD 240/year) per seat | Owner confirms plan/use |
| R-09 | Theme extraction regresses the home page's dark mode | SDD R-05, ADR-03 | Low | Medium | +1–2 pts rework | WI-04 regression check; logic moved verbatim |
| R-10 | No automated tests or CI in the repo; verification is manual, so regressions are easier to miss | Codebase (no test setup), A-09 | Medium | Low | Not in points unless Q-08 adds tests | WI-20 and WI-04 checklists; Vercel preview per PR |

## 9. Coverage Matrix

| Design element | Work items | Notes |
|---|---|---|
| COMP-01 Post content files | WI-08 | Article text by owner (A-08) |
| COMP-02 MDX build pipeline | WI-05, WI-06 | |
| COMP-03 MDX element mapping | WI-06 | |
| COMP-04 Post loader | WI-07, WI-20 | |
| COMP-05 Blog layout | WI-09 | |
| COMP-06 Blog listing page | WI-11 | |
| COMP-07 Post page | WI-12, WI-16 | |
| COMP-08 Tag page | WI-13 | |
| COMP-09 Blog UI components | WI-10 | |
| COMP-10 Post OG image | WI-17 | |
| COMP-11 ThemeProvider | WI-01 | |
| COMP-12 Root layout | WI-01 (provider), WI-15 (metadata) | |
| COMP-13 Home page | WI-01, WI-04 | |
| COMP-14 Navbar | WI-03, WI-04 | Mobile reachability: **gap**, see Q-07 |
| COMP-15 Footer | WI-02 | |
| COMP-16 Global styles | WI-14 | |
| API-01 Frontmatter contract | WI-08, WI-07 | |
| API-02 `getAllPosts()` | WI-07 | |
| API-03 `getPostBySlug()` | WI-07, WI-12 | |
| API-04 `getAllTags()` / `getPostsByTag()` | WI-07, WI-13 | |
| API-05 Blog routes | WI-11, WI-12, WI-13, WI-16, WI-17 | |
| API-06 `useTheme()` | WI-01 | |
| ADR-01 MDX pipeline (Proposed) | WI-05, WI-06 | Low confidence |
| ADR-02 Shiki dual themes (Proposed) | WI-05, WI-06, WI-14 | |
| ADR-03 ThemeProvider (Proposed) | WI-01–WI-04 | |
| ADR-04 Static tag pages (Proposed) | WI-13 | Low confidence |
| ADR-05 Typography plugin (Proposed) | WI-14 | |
| ADR-06 OG metadata + image (Proposed) | WI-15, WI-16, WI-17 | Low confidence (WI-17) |
| §7.1 Data model (frontmatter) | WI-07, WI-08 | No DB, no migrations |
| §7.3 C-01–C-06 | WI-07, WI-12, WI-13, WI-20 | |
| FLOW-01 Author publishes | WI-20, WI-21 | |
| FLOW-02 Visitor reads a post | WI-04, WI-11, WI-12 | |
| FLOW-03 LinkedIn share | WI-18 | |
| §7.6 UI changes | WI-03, WI-09–WI-13 | |
| §8 Accessibility | WI-19 | |
| §8 Security / Performance / Observability / Privacy | — | No work required by the design (no new input, SSG, no new data) |
| §8 SEO | WI-15, WI-16 | |
| §9 Env var `SITE_URL` | WI-15 | |
| §9 Config (`next.config.mjs`, `globals.css`) | WI-06, WI-14 | |
| §9 Rollout / Rollback | WI-21 | |
| §12 R-01 / R-02 / R-05 mitigations | WI-05, WI-18, WI-04 | |
| §12 R-03 mobile menu defect | — | Excluded by the design; **gap**, Q-07 |
| §13 Dependencies | WI-06, WI-14 | |
| Testing (automated) | — | **Gap**: Q-08 |

## 10. Assumptions

| ID | Assumption | Effect if wrong | Related question |
|---|---|---|---|
| A-01 | Estimated against **draft** SDD-14 v0.1 (unapproved, all ADRs `Proposed`, no BRD); couldn't ask whether to proceed (non-interactive) | Changed decisions change WI-01, WI-06, WI-13, WI-14, WI-15–WI-17; re-estimate needed | Q-01 |
| A-02 | Proposed anchor stories in §3 approximate the team's scale | All points shift; forecast may move | Q-02 |
| A-03 | The user's 20–25 velocity is measured on a scale comparable to A-02 | Forecast in sprints invalid until re-pointed | Q-02 |
| A-04 | The team is fully available for this work from S1 to the deadline; no holidays or other commitments deducted | Lower capacity; worst case becomes "At risk" after ~2 lost days | Q-03 |
| A-05 | Sprints run back-to-back, Mon–Fri, 10 working days, from Mon 2026-10-26 | Calendar dates in §6 shift | Q-03 |
| A-06 | "Live by 2026-12-15" means deployed to Vercel Production with the Blog link and ≥1 post by end of Tue 2026-12-15 | If it means dev-complete earlier (e.g. a code freeze), capacity shrinks | Q-03 |
| A-07 | REQ-08 (OG / LinkedIn previews) is in v1 as a Should, as in the SDD | Dropping it: −7 to −9 pts | Q-01 (SDD Q-02) |
| A-08 | The first article's text is written by the owner outside the team's velocity; WI-08 covers only the file and validation | Add writing effort or slip release (R-06) | Q-03 |
| A-09 | Verification is manual and build-based, as the SDD specifies; no automated test suite is estimated | Adding tests adds points | Q-08 |
| A-10 | Traffic is personal-portfolio scale, inside Vercel included limits | Overage (Pro) or forced upgrade (Hobby) | Q-06 |
| A-11 | The production domain already exists and isn't part of this design's cost | Add domain cost (TBD) | Q-04 |
| A-12 | Vercel Preview deployments serve as the non-prod environment; no separate staging | Extra environment config, possible cost | Q-05 |

## 11. Open Questions

| ID | Question | Ask (role) | Affects (WI / INF / forecast) | Suggested answer |
|---|---|---|---|---|
| Q-01 | SDD-14 is still a draft with all six ADRs `Proposed` and 10 open questions (incl. REQ-08 in v1, tag UX). Can it be approved before sprint 1 (2026-10-26)? Should we proceed against the draft meanwhile? | Owner / Tech lead | WI-01, WI-06, WI-13–WI-17; Should total; forecast | Approve as-is (recommended answers in SDD §15); proceed against the draft and re-estimate any changed item |
| Q-02 | Are the 20–25 points on the same scale as the §3 anchors? Do you have reference stories (e.g. "our 3-point story is…")? | Team | All points; forecast | Run planning poker on WI-01–WI-21 using your own references before S1 |
| Q-03 | Team size and availability Oct 26 – Dec 15 (holidays, leave, other work)? Does "live by 2026-12-15" mean production deploy that day, or is there a freeze earlier? Who writes the first post? | Delivery lead / Owner | Capacity (74–92 pts), deadline fit | Deduct known days off from velocity; treat 12-15 as production go-live; owner writes the first post in S1–S2 |
| Q-04 | What is the production domain for `SITE_URL`? Is a domain cost in scope? | Owner | WI-15, WI-18, INF-07 | Use the existing custom domain; not costed here |
| Q-05 | Which Vercel plan — Hobby (USD 0, non-commercial only) or Pro (USD 20/month per seat)? Is the site already deployed on that account? | Owner | INF-01, cost totals | Pro if the site is used to win freelance work; otherwise Hobby |
| Q-06 | Any expected traffic (monthly visitors / page views) for the blog? | Owner | INF-02–INF-05 | Assume well under 100 GB/month and 1M requests/month |
| Q-07 | The mobile menu is broken (SDD R-03), so "Blog" won't be reachable on mobile. Fix in this delivery (needs a new `WI-`) or separately? | Owner | Scope; worst-case slack (5 pts) | Separate small issue, merged before release; size it at refinement |
| Q-08 | Do you want automated tests (e.g. unit tests for `lib/posts.js` constraints C-01–C-05, a CI build check)? The repo has none and the design relies on build-time validation | Owner / Tech lead | New `WI-` items; forecast | Worth adding for the loader if slack allows; decide before S1 |
