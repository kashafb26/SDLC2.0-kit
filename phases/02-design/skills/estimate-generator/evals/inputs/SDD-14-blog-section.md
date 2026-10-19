# Solution Design Document: Blog Section for the Portfolio

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | SDD-14 |
| Project | sample-portfolio (`my-portfolio`) |
| Version | 0.1 (Draft) |
| Status | Draft — pending review |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed |
| Traces to | No BRD. Requirements extracted from GitHub issue #14 (https://github.com/kashafbagewadi/sample-portfolio/issues/14) and its 2 comments; see §3 |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (generated) | Initial draft from GitHub issue #14 (body + comments of 2026-10-02 and 2026-10-03) |

**Approvals** (fill in at review; once approved, IDs in this SDD are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| Kashafunnisa Bagewadi (TBD) | Owner / Tech lead | Pending | |

> Generated non-interactively: the clarifying questions could not be asked. Every design choice with a real trade-off is an ADR with status **Proposed**, backed by an assumption (§14) and an open question (§15). Nothing here is confirmed by the owner yet.

## 2. Overview

### 2.1 Summary
Add a statically generated blog to the existing Next.js 15 App Router portfolio. Posts are MDX files committed under `content/blog/`, compiled at build time by the first-party `@next/mdx` integration, with Shiki-based syntax highlighting rendered to HTML at build time (no client-side highlighter). New routes `/blog`, `/blog/[slug]` and `/blog/tags/[tag]` are pre-rendered; each post gets Open Graph metadata and a generated share image. The theme (dark mode) logic that today lives only in `app/page.js` is lifted into a shared provider so the blog pages share the home page's look, Navbar, Footer and dark mode.

### 2.2 Goals
- Let the owner publish technical articles by committing Markdown/MDX files, with no CMS (REQ-07).
- Visitors can browse all posts newest first, read each post on its own page with highlighted code, and browse posts by tag (REQ-01 to REQ-04).
- The blog is reachable from the Navbar and looks consistent with the rest of the site, including dark mode (REQ-05, REQ-06).
- Posts render well when shared on LinkedIn (REQ-08).

### 2.3 Non-goals
Excluded by the issue author in the comment of 2026-10-02 ("Drop comments for v1 … Search can wait too, tags are enough" / "no CMS"):
- Comments on posts (deferred from v1).
- Full-text search (deferred; tags only).
- A CMS or any external content source.

## 3. Requirements Baseline

No BRD exists (`docs/requirements/brd/` is absent in the repo). The requirements below are extracted from issue #14. The owner's comment of 2026-10-02 overrides parts of the original body (comments and search dropped, no CMS). The OG-tag request comes from a third party (`friend-dev`) and has not been confirmed by the owner, so it is tagged `Should` pending Q-02.

| ID | Requirement | Priority | Origin |
|---|---|---|---|
| REQ-01 | A blog listing page shows all posts, newest first. | Must | Source (issue body) |
| REQ-02 | Each post has its own page. | Must | Source (issue body) |
| REQ-03 | Posts support code snippets with syntax highlighting. | Must | Source (issue body) |
| REQ-04 | Posts have tags; visitors can browse posts by tag. | Must | Source (issue body; reaffirmed in owner comment 2026-10-02 "tags are enough") |
| REQ-05 | A "Blog" link is added to the navbar. | Must | Source (issue body) |
| REQ-06 | The blog looks consistent with the rest of the site, including dark mode. | Must | Source (issue body) |
| REQ-07 | Posts are written as Markdown/MDX files in the repo; no CMS. | Must | Source (owner comment 2026-10-02) |
| REQ-08 | Each post has proper Open Graph tags so it previews well when shared on LinkedIn. | Should | Source (comment by `friend-dev`, 2026-10-03; owner has not confirmed, see Q-02) |
| REQ-09 | Each post carries a title, publish date, short description and tags, so that REQ-01 (ordering), REQ-04 (tags) and REQ-08 (OG description) can be met. | Must | Inferred (needed by REQ-01/04/08) |
| REQ-10 | Navbar links work from blog pages (they currently are in-page `#anchors` that only work on `/`). | Must | Inferred (needed by REQ-05/06 once the site has more than one route) |

**Design drivers**
- **Existing stack and size (REQ-07, REQ-06):** a small single-page Next.js 15.5.2 / React 19 / Tailwind v4 / `motion` site in JavaScript, no backend, no database. The blog must stay static and simple; no server, DB or CMS.
- **Turbopack builds:** `package.json` runs `next dev --turbopack` and `next build --turbopack`, so MDX plugins must be configured in a Turbopack-compatible (serialisable, string-named) way.
- **Dark mode via `.dark` class** (`app/globals.css` `@custom-variant dark`) drives how code highlighting and post typography must switch themes (REQ-03, REQ-06).
- **Share previews (REQ-08)** need absolute URLs, which need a known site origin (Q-03).

## 4. Current Architecture

- **Stack** (`package.json`): Next.js 15.5.2 (App Router), React 19.1.0, Tailwind CSS v4 via `@tailwindcss/postcss` (`postcss.config.mjs`), `motion` 12 for animations, ESLint `next/core-web-vitals`. JavaScript with the `@/*` path alias (`jsconfig.json`). No TypeScript, no tests, no `docs/` folder, no ADRs.
- **Routing:** a single route. `app/page.js` is a client component (`'use client'`) that renders `Navbar`, `Header`, `About`, `Services`, `Work`, `Contact`, `Footer` from `app/components/`. Navigation is by in-page anchors (`#top`, `#about`, `#services`, `#work`, `#contact`) in `app/components/Navbar.jsx`.
- **Layout and fonts:** `app/layout.js` loads Outfit and Ovo via `next/font/google`, sets static `metadata` (title, description only; no `metadataBase`, no Open Graph), and applies `dark:bg-darkTheme dark:text-white` on `<body>`.
- **Theme / dark mode:** `isDarkMode` state lives in `app/page.js`. On mount it reads `localStorage.theme` (or `prefers-color-scheme`), then toggles the `dark` class on `<html>` and writes `localStorage.theme` (`'dark'` or `''`). The state is passed as a prop to each section, which swaps light/dark image assets (`assets.logo` / `assets.logo_dark`, etc.). Colours: `--color-darkTheme #11001F`, `--color-lightHover #fcf4ff`, `--color-darkHover #2a004a` in `app/globals.css`.
- **Navbar specifics** (`app/components/Navbar.jsx`): has no `'use client'` directive itself (it works only because it's imported from the client `app/page.js`); its `sideMenuRef` is attached to the desktop `<ul>` rather than the mobile menu, and `openMenu`/`closeMenu` set `translateX(-16erm)` (typo for `rem`), so the mobile menu does not currently open. See R-03 / Q-06.
- **Data / backend:** none. Static content in `assets/assets.js`; the contact form posts from the browser to Web3Forms (`app/components/Contact.jsx`).
- **Hosting:** no `vercel.json`, Dockerfile or CI workflow in the repo; `README.md` is the create-next-app default that points to Vercel. Assumed Vercel (A-05).

## 5. Architecture Overview (High-Level Design)

### 5.1 Context / Container Diagram

```mermaid
flowchart LR
    Author[Owner / author] -- "commits .mdx file" --> Repo[(Git repo: content/blog/*.mdx)]
    Repo -- "next build --turbopack" --> Build[Next.js build: @next/mdx + Shiki + Post loader]
    Build -- "static HTML, CSS, OG images" --> Host[Hosting / CDN - assumed Vercel]
    Visitor[Visitor] -- "GET /blog, /blog/slug, /blog/tags/tag" --> Host
    LinkedIn[LinkedIn crawler] -- "GET /blog/slug, reads og: tags, fetches og:image" --> Host
```

All blog pages are generated at build time. There is no runtime server logic, database or third-party service.

### 5.2 Components

| ID | Component | Responsibility | Technology | New / Modified / Existing | Location | Traces to |
|---|---|---|---|---|---|---|
| COMP-01 | Post content files | One file per Post: YAML frontmatter + MDX body | MDX | New | `content/blog/<slug>.mdx` | REQ-07, REQ-09 |
| COMP-02 | MDX build pipeline | Compile `.mdx` with frontmatter export and build-time syntax highlighting | `@next/mdx`, `remark-frontmatter`, `remark-mdx-frontmatter`, `@shikijs/rehype` | New (config) | `next.config.mjs` | REQ-03, REQ-07 |
| COMP-03 | MDX element mapping | Map Markdown elements (headings, links, images, `pre`/`code`) to site-styled components; required by `@next/mdx` in the App Router | React | New | `mdx-components.js` (repo root) | REQ-03, REQ-06 |
| COMP-04 | Post loader | Discover post files, validate frontmatter, sort newest first, derive tags; the only module that knows where posts live | Node `fs` + dynamic `import()` (server-only) | New | `lib/posts.js` | REQ-01, REQ-02, REQ-04, REQ-09 |
| COMP-05 | Blog layout | Shared shell for all `/blog` routes: Navbar, page container (top padding under fixed Navbar), Footer | Server component | New | `app/blog/layout.js` | REQ-05, REQ-06 |
| COMP-06 | Blog listing page | List all Posts newest first, plus the tag list | Server component, SSG | New | `app/blog/page.js` | REQ-01, REQ-04 |
| COMP-07 | Post page | Render one Post, its metadata and Open Graph tags; 404 for unknown slugs | Server component, SSG (`generateStaticParams`, `generateMetadata`, `dynamicParams = false`) | New | `app/blog/[slug]/page.js` | REQ-02, REQ-03, REQ-08 |
| COMP-08 | Tag page | List Posts with a given Tag, newest first; 404 for unknown tags | Server component, SSG | New | `app/blog/tags/[tag]/page.js` | REQ-04 |
| COMP-09 | Blog UI components | `PostCard` (title, date, description, tags), `TagList` (tag chips linking to tag pages) | React, Tailwind | New | `app/components/blog/PostCard.jsx`, `app/components/blog/TagList.jsx` | REQ-01, REQ-04, REQ-06 |
| COMP-10 | Post OG image | Generate a 1200×630 share image per Post (title, date, site name, brand colours) | `next/og` `ImageResponse` (built into Next) | New | `app/blog/[slug]/opengraph-image.js` | REQ-08 |
| COMP-11 | ThemeProvider | Own the dark-mode state for every route; same `localStorage.theme` + `<html class="dark">` behaviour as today; expose `useTheme()` | React context, client component | New (extracted from `app/page.js`) | `app/components/ThemeProvider.jsx` | REQ-06 |
| COMP-12 | Root layout | Wrap children in ThemeProvider; add `metadataBase` and site-level Open Graph defaults | Next.js layout | Modified | `app/layout.js` | REQ-06, REQ-08 |
| COMP-13 | Home page | Read theme from `useTheme()` instead of local state; otherwise unchanged | Client component | Modified | `app/page.js` | REQ-06 |
| COMP-14 | Navbar | Add "Blog" link (desktop and mobile); make section links route-absolute (`/#about` …) and logo link `/`; read theme from `useTheme()`; add `'use client'` | Client component | Modified | `app/components/Navbar.jsx` | REQ-05, REQ-10 |
| COMP-15 | Footer | Read theme from `useTheme()` (falls back to prop) so it can be used in the blog layout; add `'use client'` | Client component | Modified | `app/components/Footer.jsx` | REQ-06 |
| COMP-16 | Global styles | Typography plugin, Shiki light/dark switching under `.dark`, code-block styling | Tailwind v4 CSS | Modified | `app/globals.css` | REQ-03, REQ-06 |

## 6. Key Design Decisions (ADRs)

### ADR-01: MDX pipeline: `@next/mdx` with frontmatter, posts in `content/blog/`
- **Status:** Proposed (see A-02, Q-04)
- **Context:** REQ-07 requires Markdown/MDX files in the repo with no CMS; REQ-01/04 need per-post metadata (date, tags) for the listing; builds use Turbopack. Nothing MDX-related is installed today.
- **Options considered:**
  1. **`@next/mdx` (first-party) + `remark-frontmatter` + `remark-mdx-frontmatter`, posts in `content/blog/*.mdx` loaded with dynamic `import()`.** Pros: maintained by the Next.js team, version-locked to Next (15.5.2), compiles at build time, works with Turbopack when plugins are given by name, JSX components available in posts, one parser for both metadata and body. Cons: Turbopack only accepts plugin options that are serialisable (no functions); listing must import every post module to read frontmatter (fine for tens of posts).
  2. **`next-mdx-remote-client` (or `next-mdx-remote`) + `gray-matter`, reading files with `fs`.** Pros: decoupled from the bundler; frontmatter read without compiling. Cons: community package (the original `next-mdx-remote` has had maintenance uncertainty), runtime-style compile in RSC, two parsers.
  3. **Plain Markdown via `unified`/`remark`/`rehype` → HTML string.** Pros: simplest mental model, no JSX. Cons: no components in posts if ever needed; more plumbing for an HTML string rendered with `dangerouslySetInnerHTML`.
  (Contentlayer was not considered: unmaintained.)
- **Decision:** Option 1. Posts are `.mdx` (plain Markdown is valid MDX, so the author can write pure Markdown). Frontmatter is YAML and exported as `frontmatter` by `remark-mdx-frontmatter`.
- **Consequences:** `mdx-components.js` must exist at the repo root. In `next.config.mjs`, plugins are listed as strings, e.g. `remarkPlugins: ['remark-frontmatter', ['remark-mdx-frontmatter', { name: 'frontmatter' }]]`, `rehypePlugins: [['@shikijs/rehype', { themes: { light: '…', dark: '…' } }]]`. If an option ever needs a function, it won't work under Turbopack. New dependencies listed in §13.

### ADR-02: Build-time syntax highlighting with Shiki dual themes
- **Status:** Proposed (see A-03, Q-09)
- **Context:** REQ-03 needs highlighted code; REQ-06 needs it to follow the site's dark mode, which is a `.dark` class on `<html>`, not only the OS preference.
- **Options considered:**
  1. **`@shikijs/rehype` at build time with `themes: { light, dark }`.** Pros: VS Code-grade grammars, zero client JS, output carries both themes as CSS variables, so a few lines of CSS under `.dark` switch it with the site toggle. Cons: larger build-time dependency; themes are fixed at build.
  2. **`rehype-pretty-code` (Shiki-based) at build time.** Pros: extras such as line highlighting and titles. Cons: features not asked for; another layer on top of Shiki.
  3. **Client-side Prism / highlight.js.** Pros: small and familiar. Cons: ships JS to every post, flash of unhighlighted code, weaker grammars.
- **Decision:** Option 1, with `github-light` / `github-dark` as the initial themes (cosmetic; see Q-09). CSS in `app/globals.css`: `.dark .shiki, .dark .shiki span { color: var(--shiki-dark) !important; background-color: var(--shiki-dark-bg) !important; }`.
- **Consequences:** no runtime cost. Line numbers, copy button and line highlighting are not included (not requested).

### ADR-03: Shared ThemeProvider for dark mode across routes
- **Status:** Proposed (see A-04, Q-07)
- **Context:** Dark-mode state exists only in `app/page.js`. `/blog` routes also need it, and the Navbar and Footer swap images based on `isDarkMode` (REQ-06).
- **Options considered:**
  1. **Extract the existing logic into a client `ThemeProvider` (React context) mounted in `app/layout.js`, with a `useTheme()` hook.** Pros: one source of truth, keeps the current `localStorage.theme` key and `.dark` class semantics exactly, no new dependency. Cons: small refactor of `app/page.js`, `Navbar.jsx`, `Footer.jsx`.
  2. **Copy the `useState`/`useEffect` logic into each blog page.** Pros: no change to existing files. Cons: duplicated logic that can drift; theme state is not shared across client navigations.
  3. **Adopt `next-themes`.** Pros: handles flash of the wrong theme and system preference. Cons: new dependency, and its storage values differ from today's (`'dark'`/`''`), so returning visitors would need migration.
- **Decision:** Option 1. Section components keep receiving `isDarkMode` as a prop from `app/page.js` (now sourced from `useTheme()`), so `Header`, `About`, `Services`, `Work`, `Contact` don't change. `Navbar` and `Footer` read `useTheme()` directly so the server-rendered blog layout can include them without passing props.
- **Consequences:** the existing behaviour (initial state `true`, then corrected from storage on mount, which can briefly flash dark for light-mode users) is preserved rather than redesigned. An inline no-flash script is a possible follow-up (Q-07).

### ADR-04: Tag browsing as static tag pages
- **Status:** Proposed (see A-06, Q-05)
- **Context:** REQ-04 asks for tags; search is deferred, so tags are the only discovery aid. Pages should stay static.
- **Options considered:**
  1. **Static tag pages `/blog/tags/[tag]`, generated at build; tag chips on cards and posts link to them.** Pros: zero client JS, shareable and indexable URLs, same rendering path as the listing. Cons: a full navigation per tag.
  2. **Client-side filter on `/blog` (`?tag=` query or local state).** Pros: instant filtering. Cons: makes the listing a client component (`useSearchParams` needs a Suspense boundary), filtered views not pre-rendered.
  3. **Both.** Cons: more code for a small blog.
- **Decision:** Option 1.
- **Consequences:** tag URLs use a normalised slug (lowercase, spaces → `-`, see RULE-like constraint C-04 in §7.3).

### ADR-05: Post typography with `@tailwindcss/typography`
- **Status:** Proposed (see A-07, Q-08)
- **Context:** Long-form Markdown needs readable defaults for headings, lists, blockquotes, tables and inline code, in light and dark (REQ-06).
- **Options considered:**
  1. **`@tailwindcss/typography`** (Tailwind v4: `@plugin "@tailwindcss/typography";` in `globals.css`), using `prose dark:prose-invert` and overriding fonts/colours to Ovo/Outfit and the site palette. Pros: well-tested defaults, very little CSS. Cons: one new dev dependency; needs light customisation to match the site.
  2. **Hand-styled element mapping in `mdx-components.js` only.** Pros: no dependency, full control. Cons: many elements to style and maintain by hand.
- **Decision:** Option 1, with `mdx-components.js` used only for behaviour (e.g. `next/link` for internal links, `next/image` where useful).
- **Consequences:** prose colours are tuned to `--color-darkTheme` / `--color-darkHover` in dark mode.

### ADR-06: Open Graph metadata via the Metadata API and a generated share image
- **Status:** Proposed (see A-08, A-09, Q-02, Q-03)
- **Context:** REQ-08 (unconfirmed priority) wants good LinkedIn previews: `og:title`, `og:description`, `og:image` (LinkedIn recommends 1200×627, i.e. a ~1.91:1 ratio), `og:url`, `og:type=article`. These need absolute URLs, and the root layout has no `metadataBase` today.
- **Options considered:**
  1. **`generateMetadata` per post + `opengraph-image.js` generated with `next/og`.** Pros: built into Next (no new dependency), every post gets a branded image automatically. Cons: the image design is generic (title on brand background); custom fonts in the image need the font file bundled.
  2. **`generateMetadata` + a `cover` image path in frontmatter, with a site-wide default image as fallback.** Pros: hand-picked visuals per post. Cons: the author must produce an image for every post or accept the default.
  3. **Site-wide static OG image only.** Pros: trivial. Cons: every share looks the same.
- **Decision:** Option 1. `metadataBase` comes from a `SITE_URL` env var. If it's unset on Vercel, Next 15 falls back to `VERCEL_PROJECT_PRODUCTION_URL` (verified in `node_modules/next/dist/lib/metadata/resolvers/resolve-url.js`), and otherwise to `http://localhost:3000`.
- **Consequences:** the production domain must be known (Q-03). Images are generated at build time for each static slug.

## 7. Detailed Design (Low-Level Design)

### 7.1 Data Model

No BRD Domain Model exists; the entity names below come from the issue's wording ("post", "tags", "blog"). There is no database: the source of truth is the files in `content/blog/`, read at build time.

```mermaid
erDiagram
    Post }o--o{ Tag : "tagged with"
    Post {
        string slug PK "file name without .mdx"
        string title
        date date "publish date, YYYY-MM-DD"
        string description
        string_array tags
        date updated "optional"
        MDXContent body
    }
    Tag {
        string slug PK "normalised name"
        string name "as written in frontmatter"
    }
```

| Entity | Field | Type | Constraints / Notes | Traces to |
|---|---|---|---|---|
| Post | `slug` | string | Derived from the file name `content/blog/<slug>.mdx`; must match `^[a-z0-9]+(-[a-z0-9]+)*$`; unique (guaranteed by the file system) | REQ-02 |
| Post | `title` | string | Required, non-empty; used in `<h1>`, `<title>`, `og:title` | REQ-02, REQ-08, REQ-09 |
| Post | `date` | string `YYYY-MM-DD` | Required, valid date; used for newest-first ordering and `article:published_time` | REQ-01, REQ-09 |
| Post | `description` | string | Required, non-empty; recommended ≤ 160 chars; used on cards, `meta description`, `og:description` | REQ-08, REQ-09 |
| Post | `tags` | string[] | Required, at least 1 (see Q-05); each tag non-empty | REQ-04, REQ-09 |
| Post | `updated` | string `YYYY-MM-DD` | Optional; shown as "Updated …" and `article:modified_time` if present | Inferred (A-10) |
| Post | `body` | MDX module default export | The compiled post content | REQ-02, REQ-03 |
| Tag | `slug` | string | `name` lowercased, trimmed, whitespace → `-`, non `[a-z0-9-]` removed; used in `/blog/tags/<slug>` | REQ-04 |
| Tag | `name` | string | Display name; first spelling encountered wins if two names normalise to the same slug | REQ-04 |

Example post file:

````mdx
---
title: "Deploying Next.js to Vercel with GitHub Actions"
date: "2026-10-20"
description: "A step-by-step walkthrough of a CI pipeline for a Next.js app."
tags: ["nextjs", "devops"]
---

Intro paragraph…

```js
export default function Page() { return <h1>Hello</h1> }
```
````

Storage, migrations, retention: not applicable (files in git).

### 7.2 State Management
- **Post lifecycle:** none. The issue defines no draft/scheduled states, so a Post is published when its file is merged to the deployed branch and removed when the file is deleted. Whether drafts are needed is Q-10.
- **Theme (UI state):** `ThemeProvider` (COMP-11) holds `isDarkMode: boolean`. Initial value `true` (same as today). On mount it is set from `localStorage.theme === 'dark'`, or from `prefers-color-scheme: dark` when no value is stored. On change it toggles `document.documentElement.classList` `dark` and writes `localStorage.theme` (`'dark'` / `''`). The toggle is triggered from the Navbar sun/moon button via `setIsDarkMode`.

| TR ID | From → To | Triggered by (COMP/API) | Enforced in | Guards (RULE IDs) | Side effects |
|---|---|---|---|---|---|
| — | No BRD lifecycle transitions | — | — | — | — |

### 7.3 Business Rule Enforcement
No BRD `RULE-` IDs. The content constraints below (C-xx) are derived from REQ-01/04/09 and enforced at build time, so a bad post fails the build instead of shipping a broken page.

| Constraint | Enforced in (COMP) | Mechanism | On violation |
|---|---|---|---|
| C-01 Required frontmatter (`title`, `date`, `description`, `tags`) present and typed correctly (REQ-09) | COMP-04 `lib/posts.js` `validateFrontmatter()` | Called for every post in `getAllPosts()`, which runs during `generateStaticParams` and the listing render | `throw new Error('content/blog/<file>: missing "date"')`, so `next build` fails with the file name |
| C-02 `date` (and `updated` if present) is a valid `YYYY-MM-DD` date (REQ-01) | COMP-04 | Regex + `Date.parse` check | Build fails with the file name |
| C-03 Slug format (REQ-02) | COMP-04 | File name checked against the slug regex | Build fails |
| C-04 Tag slugs are normalised and unique per tag (REQ-04) | COMP-04 `toTagSlug()` | Same function used to build tag URLs and `generateStaticParams` for tag pages | Not an error; tags that differ only in case or spacing merge |
| C-05 Newest-first ordering (REQ-01) | COMP-04 `getAllPosts()` | Sort by `date` descending, then `slug` ascending as a stable tie-breaker | — |
| C-06 Unknown slug or tag returns 404 (REQ-02, REQ-04) | COMP-07, COMP-08 | `export const dynamicParams = false`, plus `notFound()` if lookup fails | Next.js default 404 page |

### 7.4 Interfaces

#### API-01: Post frontmatter (authoring contract)
- **Type / operation:** YAML frontmatter at the top of `content/blog/<slug>.mdx`
- **Caller → provider:** Author → COMP-04
- **Auth:** Repo write access
- **Request:** `title: string`, `date: "YYYY-MM-DD"`, `description: string`, `tags: string[]`, optional `updated: "YYYY-MM-DD"`
- **Response:** Not applicable
- **Errors:** see §7.3 C-01 to C-03 (build fails with the file name)
- **Traces to:** REQ-07, REQ-09

#### API-02: `getAllPosts()`
- **Type / operation:** server-only module function in `lib/posts.js`
- **Caller → provider:** COMP-06, COMP-07 (`generateStaticParams`), COMP-08 → COMP-04
- **Auth:** None (build time)
- **Request:** —
- **Response:** `Promise<Array<{ slug, title, date, updated?, description, tags: Array<{ name, slug }> }>>` sorted newest first (C-05). The body is not included.
- **Errors:** throws on invalid frontmatter (C-01 to C-03)
- **Traces to:** REQ-01, REQ-02, REQ-04

#### API-03: `getPostBySlug(slug)`
- **Type / operation:** server-only module function in `lib/posts.js`; does `await import(\`@/content/blog/${slug}.mdx\`)`
- **Caller → provider:** COMP-07, COMP-10 → COMP-04
- **Request:** `slug: string`
- **Response:** `{ meta: <same shape as API-02 item>, Content: React component }`, or `null` if no file exists
- **Errors:** `null` → caller calls `notFound()`; invalid frontmatter throws
- **Traces to:** REQ-02, REQ-03

#### API-04: `getAllTags()` / `getPostsByTag(tagSlug)`
- **Type / operation:** server-only module functions in `lib/posts.js`
- **Caller → provider:** COMP-06, COMP-08 → COMP-04
- **Request:** `tagSlug: string` (for `getPostsByTag`)
- **Response:** `getAllTags()` → `Array<{ name, slug, count }>` sorted by name; `getPostsByTag()` → API-02 items with that tag, newest first, or `[]`
- **Errors:** `[]` for an unknown tag → caller calls `notFound()`
- **Traces to:** REQ-04

#### API-05: Blog routes
- **Type / operation:** statically generated pages
  - `GET /blog` → COMP-06
  - `GET /blog/[slug]` → COMP-07
  - `GET /blog/tags/[tag]` → COMP-08
  - `GET /blog/[slug]/opengraph-image` → COMP-10 (PNG 1200×630, referenced automatically as `og:image` / `twitter:image`)
- **Caller → provider:** Visitor / LinkedIn crawler → hosting CDN
- **Auth:** Public
- **Response:** HTML; post pages emit `<title>`, `meta description`, `og:title`, `og:description`, `og:type=article`, `og:url` (canonical `/blog/<slug>`), `og:image`, `article:published_time`, `article:tag`, `twitter:card=summary_large_image`
- **Errors:** unknown slug or tag → 404 (C-06)
- **Traces to:** REQ-01, REQ-02, REQ-04, REQ-08

#### API-06: `useTheme()`
- **Type / operation:** React hook exported from `app/components/ThemeProvider.jsx`
- **Caller → provider:** COMP-13, COMP-14, COMP-15 → COMP-11
- **Response:** `{ isDarkMode: boolean, setIsDarkMode: (v | (prev) => v) => void }`, the same signature `Navbar` already uses
- **Errors:** used outside the provider → throws a descriptive error (development aid)
- **Traces to:** REQ-06

### 7.5 Key Flows

#### FLOW-01: Author publishes a post (REQ-07)
```mermaid
sequenceDiagram
    actor A as Author
    participant Repo as COMP-01 content/blog
    participant Build as next build (COMP-02 MDX pipeline)
    participant Loader as COMP-04 Post loader
    participant Host as Hosting / CDN
    A->>Repo: add my-post.mdx (frontmatter + body), commit, push
    Repo->>Build: deploy triggers build
    Build->>Loader: generateStaticParams -> getAllPosts()
    Loader->>Loader: read file names, import each module, validateFrontmatter()
    alt invalid frontmatter
        Loader-->>Build: throw Error("content/blog/my-post.mdx: missing date")
        Build-->>A: build fails, previous deployment stays live
    else valid
        Loader-->>Build: posts sorted newest first, tags
        Build->>Build: compile MDX + Shiki highlight, render /blog, /blog/[slug], /blog/tags/[tag], OG images
        Build->>Host: deploy static output
    end
```

#### FLOW-02: Visitor reads a post from the navbar (REQ-01, REQ-02, REQ-05, REQ-06)
```mermaid
sequenceDiagram
    actor V as Visitor
    participant Nav as COMP-14 Navbar
    participant List as COMP-06 /blog
    participant Post as COMP-07 /blog/[slug]
    participant Theme as COMP-11 ThemeProvider
    V->>Nav: click "Blog"
    Nav->>List: navigate to /blog (next/link)
    List-->>V: posts newest first, tag chips
    V->>Post: click post card
    Post-->>V: article with highlighted code
    Theme->>Theme: on mount read localStorage.theme, set .dark on html
    V->>Nav: toggle theme
    Nav->>Theme: setIsDarkMode(prev => !prev)
    Theme-->>V: .dark toggled, prose and Shiki colours switch via CSS
    V->>Nav: click "About me"
    Nav-->>V: navigate to /#about (home page, scrolls to section)
    Note over V,Post: unknown slug -> 404 page (C-06)
```

#### FLOW-03: Post shared on LinkedIn (REQ-08)
```mermaid
sequenceDiagram
    actor O as Owner
    participant LI as LinkedIn crawler
    participant Host as Hosting / CDN
    O->>LI: paste https://SITE_URL/blog/my-post
    LI->>Host: GET /blog/my-post
    Host-->>LI: HTML with og:title, og:description, og:image (absolute, via metadataBase)
    LI->>Host: GET /blog/my-post/opengraph-image
    Host-->>LI: PNG 1200x630
    LI-->>O: rich preview card
    Note over LI,Host: if SITE_URL is wrong or missing, og:image points at the wrong origin and the preview has no image (R-02)
```

### 7.6 UI Changes
- **Navbar (COMP-14):** add `Blog` → `/blog` to both the desktop and mobile lists, placed after "My Work" (A-11). Section links become `/#top`, `/#about`, `/#services`, `/#work`, `/#contact`; the logo links to `/`. On `/blog*`, the Blog link gets an active style (`usePathname()`).
- **Blog listing `/blog` (COMP-06):** page heading in the home page's section style (`font-Ovo`, small `h4` kicker "My Blog" + `text-5xl` `h2`); a tag chip row (COMP-09 `TagList`); a responsive list/grid of `PostCard`s (title, formatted date via `<time dateTime>`, description, tags). Uses the same horizontal padding as sections (`px-[12%]`) and top padding to clear the fixed Navbar. `motion` fade-in may be reused for consistency, with no new animation patterns.
  - **Empty state:** "No posts yet." when `content/blog` has no posts.
  - Loading and error states: not applicable (static).
- **Post page `/blog/[slug]` (COMP-07):** back link to `/blog`, `h1` title, date (and "Updated" date), tag chips, then the body in `prose dark:prose-invert max-w-3xl`. Code blocks are Shiki `pre` with horizontal scroll, rounded corners and a border matching `dark:border-white/50`.
- **Tag page `/blog/tags/[tag]` (COMP-08):** heading "Posts tagged '<name>'", the same `PostCard` list, and a link back to all posts.
- **Footer (COMP-15):** rendered on blog pages via the blog layout; no visual change.
- **Home page:** no visual change.

### 7.7 Integrations
None. No external service is added. The existing Web3Forms contact integration is untouched. LinkedIn is only a consumer of public OG tags (FLOW-03).

## 8. Cross-Cutting Concerns
- **Security:** no user input, auth or runtime API is added. MDX is trusted content (repo write access only), so its JSX runs at build time with author privileges; acceptable for a single-author repo (R-04). No secrets; `SITE_URL` is not secret.
- **Performance and scalability:** all pages are SSG with no client-side highlighting JS. Blog pages ship the client JS of Navbar, Footer and ThemeProvider only. The loader imports every post at build time, which is fine for tens to low hundreds of posts. No pagination (A-12).
- **Reliability and error handling:** invalid content fails the build (§7.3), so a broken post never replaces a working deployment. Unknown routes return 404.
- **Observability:** not affected. Build logs surface content errors with file names.
- **Accessibility:** semantic `<article>`, single `<h1>` per page, `<time dateTime>`, tag chips as real links with visible focus styles, Shiki theme contrast checked in both modes (Q-09). Existing `alt=''` images in Navbar/Footer are unchanged; the new Blog link is text.
- **Privacy and compliance:** no new data collected; no comments, analytics or third-party scripts.
- **SEO (REQ-08):** per-post `title`/`description`/canonical/OG/Twitter tags; site-level `metadataBase` and default `openGraph` in `app/layout.js`.

## 9. Deployment and Configuration
- **Environment variables:** `SITE_URL` (e.g. `https://<domain>`), used for `metadataBase`. Optional on Vercel (falls back to `VERCEL_PROJECT_PRODUCTION_URL`), required elsewhere.
- **Config changes:** `next.config.mjs` wraps the config with `createMDX({ options: { remarkPlugins, rehypePlugins } })` from `@next/mdx`, with plugins named by string for Turbopack (ADR-01). `app/globals.css` adds `@plugin "@tailwindcss/typography";` and the Shiki dark-mode CSS.
- **Infrastructure / migrations:** none.
- **Rollout:** one PR: (1) ThemeProvider extraction + Navbar/Footer/page changes (verify the home page is unchanged), (2) MDX pipeline + loader + routes, (3) first post. "Blog" appears in the Navbar in the same deploy as at least one post (A-13). No feature flag needed.
- **Rollback:** revert the PR. No data to migrate back.

## 10. Impact on Existing System

| File / Module | Change | Notes |
|---|---|---|
| `package.json` | Modified | Add dependencies in §13 |
| `next.config.mjs` | Modified | Wrap with `createMDX`; Turbopack-compatible plugin config |
| `mdx-components.js` | New | Required by `@next/mdx` (App Router) |
| `lib/posts.js` | New | Post loader and frontmatter validation |
| `content/blog/*.mdx` | New | At least one post (A-13) |
| `app/layout.js` | Modified | Wrap in `ThemeProvider`; add `metadataBase` and default `openGraph` |
| `app/page.js` | Modified | Replace local theme state/effects with `useTheme()` |
| `app/components/ThemeProvider.jsx` | New | Logic moved from `app/page.js` unchanged |
| `app/components/Navbar.jsx` | Modified | `'use client'`; Blog link; route-absolute links; `useTheme()`; active state |
| `app/components/Footer.jsx` | Modified | `'use client'`; `useTheme()` |
| `app/blog/layout.js` | New | Navbar + container + Footer |
| `app/blog/page.js` | New | Listing |
| `app/blog/[slug]/page.js` | New | Post page + `generateMetadata` |
| `app/blog/[slug]/opengraph-image.js` | New | Generated share image |
| `app/blog/tags/[tag]/page.js` | New | Tag page |
| `app/components/blog/PostCard.jsx`, `TagList.jsx` | New | Blog UI |
| `app/globals.css` | Modified | Typography plugin, Shiki dark CSS, code-block styles |
| `app/components/Header.jsx`, `About.jsx`, `Services.jsx`, `Work.jsx`, `Contact.jsx` | Unchanged | Still receive `isDarkMode` prop from `app/page.js` |

## 11. Traceability Matrix

| Requirement ID | Design elements | Notes |
|---|---|---|
| REQ-01 | COMP-04, COMP-06, COMP-09, API-02, C-05, FLOW-02 | |
| REQ-02 | COMP-07, API-03, API-05, C-03, C-06, FLOW-02 | |
| REQ-03 | COMP-02, COMP-03, COMP-16, ADR-02 | |
| REQ-04 | COMP-04, COMP-08, COMP-09, API-04, ADR-04, C-04 | Tag UX pending Q-05 |
| REQ-05 | COMP-05, COMP-14, §7.6 | Mobile menu reachability depends on an existing defect, see R-03 / Q-06 |
| REQ-06 | COMP-05, COMP-11, COMP-13, COMP-14, COMP-15, COMP-16, ADR-03, ADR-05, API-06, FLOW-02 | |
| REQ-07 | COMP-01, COMP-02, ADR-01, API-01, FLOW-01 | MD vs MDX pending Q-04 |
| REQ-08 | COMP-07, COMP-10, COMP-12, ADR-06, API-05, FLOW-03 | Priority unconfirmed (Q-02); needs domain (Q-03) |
| REQ-09 | COMP-01, COMP-04, API-01, C-01, C-02, §7.1 | |
| REQ-10 | COMP-14, §7.6 | |

## 12. Risks and Technical Debt

| ID | Risk / debt | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | MDX/rehype plugin options that aren't serialisable fail under `--turbopack` builds | Medium | Medium | Keep plugin options to plain strings/objects (ADR-01); verify with `npm run build` early |
| R-02 | Wrong or missing `SITE_URL` produces broken `og:image` URLs, so LinkedIn previews have no image | Medium | Medium | Set `SITE_URL` in hosting env; check with LinkedIn Post Inspector after deploy (Q-03) |
| R-03 | Existing defect: the mobile menu never opens (`sideMenuRef` attached to the desktop `<ul>`, `translateX(-16erm)` typo in `Navbar.jsx`), so "Blog" is not reachable from the mobile navbar | High (already true) | Medium | Q-06: fix in this change or separately. Not silently fixed by this design |
| R-04 | MDX executes arbitrary JSX at build time | Low (single author) | Low | Only the owner has write access; review PRs from others |
| R-05 | Moving theme state could regress the home page's dark mode | Low | Medium | Logic moved verbatim; manual check of toggle and persistence on `/` and `/blog` |
| R-06 | Existing flash of dark theme for light-mode users on load (initial state `true`) also appears on blog pages | High (already true) | Low | Preserved deliberately; optional no-flash script (Q-07) |

## 13. Dependencies
New packages (versions to pin at implementation; latest observed on npm 2026-10-19):
- `@next/mdx` **15.5.2** (match the installed `next` version, not the latest 16.x), `@mdx-js/loader` ^3.1, `@mdx-js/react` ^3.1 (ADR-01)
- `remark-frontmatter` ^5.0, `remark-mdx-frontmatter` ^6.0 (ADR-01)
- `@shikijs/rehype` ^4.5 (brings `shiki`) (ADR-02)
- `@tailwindcss/typography` ^0.5 (dev) (ADR-05)
- `next/og` is part of `next`; no new package (ADR-06)

No new services, teams or paid products.

## 14. Assumptions

| ID | Assumption | Origin | Impact if wrong | Related question / ADR |
|---|---|---|---|---|
| A-01 | No BRD exists; requirements were extracted from GitHub issue #14 (body + 2 comments) into §3. The owner's 2026-10-02 comment overrides the body (comments, search and CMS out). | Unanswered question (non-interactive) | Missing or misread requirements; weaker traceability | Q-01 |
| A-02 | Posts are `.mdx` compiled by `@next/mdx` with YAML frontmatter; plain Markdown is written inside `.mdx` files. | Unanswered question | If plain `.md` is required, add `.md` handling to the loader/config | ADR-01, Q-04 |
| A-03 | Build-time Shiki with `github-light`/`github-dark` themes is acceptable. | Unanswered question | Theme swap is a config change; low impact | ADR-02, Q-09 |
| A-04 | Extracting theme state into a shared provider is acceptable, keeping the current storage key and behaviour. | Unanswered question | If the owner prefers no refactor, duplicate the logic per page (ADR-03 option 2) | ADR-03, Q-07 |
| A-05 | The site is hosted on Vercel (README default; no deployment config in repo). | Inferred | `metadataBase` fallback doesn't apply; `SITE_URL` becomes mandatory | ADR-06, Q-03 |
| A-06 | Tag browsing via static tag pages is what "tags" means. | Unanswered question | Switch to a client-side filter on `/blog` (ADR-04 option 2) | ADR-04, Q-05 |
| A-07 | `@tailwindcss/typography` is an acceptable new dev dependency. | Unanswered question | Hand-style elements in `mdx-components.js` instead | ADR-05, Q-08 |
| A-08 | REQ-08 (OG tags, from a third-party comment) is wanted by the owner in v1. | Unanswered question | Drop COMP-10 and per-post OG fields; keep basic `title`/`description` | ADR-06, Q-02 |
| A-09 | A generated, branded OG image per post is preferred over author-supplied cover images. | Unanswered question | Add a `cover` frontmatter field and a default image | ADR-06, Q-02 |
| A-10 | An optional `updated` date is useful for technical posts that get revised. | Inferred | Remove the field; no other impact | — |
| A-11 | "Blog" sits after "My Work" in the Navbar. | Inferred | Cosmetic | — |
| A-12 | Post volume is small (tens); no pagination needed. | Inferred | Add pagination to `/blog` later | — |
| A-13 | At least one real post is ready before the Blog link ships. | Inferred | Empty listing visible from the Navbar | — |
| A-14 | No draft or scheduled publishing is needed; every file in `content/blog` is published. | Inferred (issue doesn't mention it) | Work-in-progress posts would have to live on a branch | Q-10 |

## 15. Open Questions

| ID | Question | Why it matters | Recommended answer | Assumption used meanwhile | Owner |
|---|---|---|---|---|---|
| Q-01 | No BRD exists for issue #14. Should `/brd-generator` be run on issue #14 before this SDD is approved? | Formal requirement IDs, acceptance criteria and priorities would replace the extracted REQ list and strengthen traceability for development and testing | Yes: run `/brd-generator` on issue #14, then revise this SDD against the BRD | A-01 | Product owner (Kashafunnisa) |
| Q-02 | Do you want the OG tags / LinkedIn previews (suggested by `friend-dev`) in v1? If so, a generated branded image per post or a hand-picked cover image per post? | Adds COMP-10 and the `SITE_URL` config; it's the only requirement not from the owner | Yes, in v1, with a generated image (no extra work per post) | A-08, A-09 | Product owner |
| Q-03 | What is the production domain, and is the site deployed on Vercel? | OG tags need absolute URLs (`metadataBase`) | Set `SITE_URL` to the custom domain; Vercel fallback otherwise | A-05 | Owner |
| Q-04 | Markdown or MDX: will you want React components inside posts, or should plain `.md` files be supported too? | Determines the pipeline (ADR-01) and file extension | `.mdx` only (Markdown is valid MDX); revisit if needed | A-02 | Owner |
| Q-05 | How should tags work: separate tag pages (`/blog/tags/<tag>`), an instant filter on `/blog`, or both? Must every post have at least one tag? | Shapes routes and whether `/blog` needs client JS | Static tag pages; at least one tag required | A-06 | Owner |
| Q-06 | The mobile menu is currently broken (`Navbar.jsx`: ref on the wrong list, `16erm` typo), so "Blog" won't be reachable on mobile. Fix it as part of this issue, or in a separate issue? | REQ-05 isn't fully met on mobile without the fix | Fix in a separate small issue, merged before or with this one | — (not fixed in this design) | Owner |
| Q-07 | Is extracting dark-mode state into a shared `ThemeProvider` OK? And should the existing flash of dark theme on load be fixed while doing so? | Touches home page code; the fix adds an inline script | Extract it; fix the flash as a follow-up | A-04 | Owner |
| Q-08 | OK to add `@tailwindcss/typography` for post styling? | New dependency | Yes | A-07 | Owner |
| Q-09 | Any preferred code theme(s) for light and dark mode? | Visual consistency with the site's purple palette | `github-light` / `github-dark` to start | A-03 | Owner |
| Q-10 | Do you need drafts (posts in the repo but not published)? | Would add a `draft` field and filtering | Not for v1; keep drafts on branches | A-14 | Owner |

## 16. Glossary
- **MDX:** Markdown with embedded JSX components, compiled to a React component.
- **Frontmatter:** YAML metadata block at the top of a content file, between `---` lines.
- **SSG:** Static Site Generation; pages rendered to HTML at build time.
- **Shiki:** a syntax highlighter that uses VS Code TextMate grammars and themes, run at build time here.
- **Open Graph (OG):** `<meta property="og:*">` tags that social platforms such as LinkedIn read to build link previews.
- **`metadataBase`:** the Next.js setting that turns relative metadata URLs (e.g. OG images) into absolute ones.
- **Turbopack:** the Rust-based bundler used by this project's `dev` and `build` scripts.
