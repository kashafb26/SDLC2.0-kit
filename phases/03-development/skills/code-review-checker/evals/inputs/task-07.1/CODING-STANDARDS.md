# Coding Standards: sample-portfolio (my-portfolio)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | STD-sample-portfolio |
| Version | 0.1 (Draft) |
| Status | Draft — pending review. Clarifying questions were not answered (non-interactive run); every rule that depends on them is `Proposed` |
| Date | 2026-10-20 |
| Prepared by | Generated with Claude, to be reviewed by Kashafunnisa Bagewadi |
| Applies to | Whole repo: `app/`, `assets/`, `public/`, root configs |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-20 | Claude (generated) | Initial draft derived from the code at commit `3a1b48d` and its tool configs |

**Approvals**

| Role | Name | Decision | Date |
|---|---|---|---|
| Owner / developer | Kashafunnisa Bagewadi | Pending | |

**How to read a rule:** `| ID | Rule | Origin (evidence) | Enforcement | Status |`. Origin is `Enforced` (a tool config enforces it), `Observed` (the code consistently does it), `Baseline` (mainstream convention filling a gap) or `Decided` (owner's choice). Rule IDs are permanent once approved; a changed rule gets a new ID and the old one is marked `Superseded`.

## 2. Stack and Scope

| Item | Value |
|---|---|
| Kind of app | Single-page personal portfolio, static content, one external call (Web3Forms contact form) |
| Language | JavaScript (`.js` / `.jsx`), no TypeScript; `jsconfig.json` provides the `@/*` path alias |
| Framework | Next.js 15.5.2 (App Router, Turbopack for `dev` and `build`), React 19.1.0 |
| Styling | Tailwind CSS v4 via `@tailwindcss/postcss`; theme tokens in `app/globals.css` (`@theme`) |
| Animation | `motion` 12.x (`motion/react`) |
| Fonts | `next/font/google` (Outfit, Ovo) in `app/layout.js` |
| Package manager / runtime | npm (`package-lock.json`, lockfileVersion 3); Node 22 used locally |
| Linter | ESLint 9 flat config, `next/core-web-vitals` (`eslint.config.mjs`). `npm run lint` currently passes with zero findings |
| Formatter | none (see Q-02) |
| Tests | none (see Q-06) |
| CI | none (see Q-07) |
| Backend / database / API routes | none, so database naming (§4) and API route rules don't apply |
| Logging / observability | none (static site; see §8) |
| Git | GitHub remote, single branch `main`, two commits, one author (see Q-08) |
| Design docs (SDD) | none found in the repo (`docs/` doesn't exist) |

## 3. Project Structure (STR)

```
app/
  layout.js          root layout: fonts, <html>/<body>, metadata
  page.js            the single page ('use client'): theme state + section order
  globals.css        Tailwind import, @theme tokens, dark variant, font helpers
  components/        one page section per file: Navbar, Header, About, Services, Work, Contact, Footer
assets/
  assets.js          image import map (`assets`) + content data (workData, serviceData, infoList, toolsData)
  *.png / *.svg      images imported by components through assets.js
  public/            duplicate copy of public/ files (see Q-09)
public/              files served by URL: resume PDF, work-*.png, footer-bg-color.png
```

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-STR-01 | Routing files live in `app/` (App Router). The site is one page: `app/page.js` composes the sections in display order; `app/layout.js` owns fonts, `<html lang>`, body classes and `metadata`. | Observed (`app/page.js`, `app/layout.js`) | Review | Active |
| STD-STR-02 | Each page section is one component in `app/components/<Name>.jsx`, one component per file. New sections go there and are added to `app/page.js`. | Observed (all 7 files in `app/components/`) | Review | Active |
| STD-STR-03 | Images used by components are stored in `assets/`, imported once in `assets/assets.js` and added to the `assets` object. Components use `assets.<key>`; they never import image files directly. | Observed (`assets/assets.js`; every component imports from `@/assets/assets`) | Review | Active |
| STD-STR-04 | Files that must be reachable by URL (downloadable PDF, CSS `background-image`, `bgImage` data values) go in `public/` and are referenced with a root-relative path (`/work-1.png`, `/sample-resume.pdf`). | Observed (`Header.jsx` resume link, `Contact.jsx` bg, `workData`) | Review | Active |
| STD-STR-05 | Repeated content (cards, tools, services, projects) is a named exported array in `assets/assets.js` and rendered with `.map()`; don't hand-copy repeated JSX blocks. | Observed (`workData`, `serviceData`, `infoList`, `toolsData`) | Review | Active |
| STD-STR-06 | Imports of project files outside the current folder use the `@/` alias (`@/assets/assets`). Relative imports are only for the same folder tree (`./components/About` from `app/page.js`). | Observed (all components); Enforced alias in `jsconfig.json#paths` | Review | Active |
| STD-STR-07 | Global CSS lives only in `app/globals.css`. Colour tokens are added to its `@theme` block; no other CSS files. | Observed (`app/globals.css`, no other CSS) | Review | Active |
| STD-STR-08 | Every file in `assets/` and `public/` is referenced somewhere, and each file exists once. Remove `assets/public/`, unused images (`assets/profile-img.png`, `assets/user-image.png`, `assets/react.svg`) and unused create-next-app SVGs in `public/`. | Baseline (keep the repo free of dead files) | Review | Proposed (Q-09) |

## 4. Naming Conventions (NAM)

| Element | Convention | Example |
|---|---|---|
| Component files | `PascalCase.jsx`, same as the component | `Contact.jsx` → `Contact` |
| Next.js special files | framework names, lowercase `.js` | `page.js`, `layout.js` |
| Non-component modules | lowercase `camelCase.js` | `assets.js` |
| Image files | `kebab-case`, dark variant suffix `-dark` (inconsistent today, see Q-01) | `arrow-icon.png`, `arrow-icon-dark.png` |
| Components | `PascalCase` | `Navbar` |
| Functions, variables, props, data fields | `camelCase` | `onSubmit`, `sideMenuRef`, `bgImage`, `iconDark` |
| Booleans | `is…` with setter `setIs…` | `isDarkMode` / `setIsDarkMode` |
| Exported content arrays | `camelCase` + `Data` / `List` suffix | `workData`, `infoList` |
| `assets` map keys | `snake_case` mirroring the file name, `_dark` for dark variant | `right_arrow_white`, `logo_dark` |
| Module-level primitive constants | `UPPER_SNAKE_CASE` | `WEB3FORMS_ENDPOINT` |
| Section anchors (`id`) | lowercase single word, same as nav `href` | `id="contact"` ↔ `href="#contact"` |
| Theme tokens | `--color-<camelCase>` in `@theme`, used as `bg-<name>` | `--color-darkHover` → `dark:bg-darkHover` |
| Environment variables | `UPPER_SNAKE_CASE`, browser-exposed ones prefixed `NEXT_PUBLIC_` | `NEXT_PUBLIC_WEB3FORMS_ACCESS_KEY` |
| Database tables / API routes | n/a: no database and no route handlers | |
| Branches, commits | see §13 | |

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-NAM-01 | Component files are `PascalCase.jsx` and the file name equals the exported component name. | Observed (7/7 in `app/components/`) | Review | Active |
| STD-NAM-02 | Functions, variables, props and data-object fields are `camelCase`; event handlers are verbs (`openMenu`, `closeMenu`) or `on<Event>` (`onSubmit`). | Observed (`Navbar.jsx`, `Contact.jsx`, `assets.js` fields) | Review | Active |
| STD-NAM-03 | Boolean state and props start with `is` and their setter is `setIs…`. Spell them correctly (`isScroll`, not `isSroll`). | Observed (`isDarkMode`, `setIsScroll`); typo in `Navbar.jsx:6` | Review | Active |
| STD-NAM-04 | Exported content arrays in `assets.js` are `camelCase` with a `Data` or `List` suffix. | Observed (`workData`, `serviceData`, `toolsData`, `infoList`) | Review | Active |
| STD-NAM-05 | Keys of the `assets` map are `snake_case` derived from the file name (hyphens → underscores); the dark variant ends in `_dark`. | Observed (37/37 keys in `assets/assets.js`; exceptions `logo` ← `text-logo-light.png`, `user_image` ← `user-img.png`) | Review | Active |
| STD-NAM-06 | Image files are `kebab-case`; a dark-theme variant has the same name plus `-dark`. | Observed majority (~38 of 43 files); 5 files use `snake_case` (`mail_icon.png`, `mail_icon_dark.png`, `sun_icon.png`, `moon_icon.png`, `profile_img.png`) | Review | Proposed (Q-01) |
| STD-NAM-07 | Module-level primitive constants (URLs, magic numbers such as the scroll threshold `50`) are `UPPER_SNAKE_CASE` and declared at the top of the file. | Baseline (Airbnb JS style §23; none exist today) | Review | Active |
| STD-NAM-08 | Section `id`s are lowercase single words and match the nav links exactly (`top`, `about`, `services`, `work`, `contact`). | Observed (`Navbar.jsx` links ↔ section ids) | Review | Active |
| STD-NAM-09 | Environment variables are `UPPER_SNAKE_CASE`; anything read in the browser must start with `NEXT_PUBLIC_` and must not be a secret. | Baseline (Next.js environment variables docs) | Review | Active |

## 5. Style and Formatting (STY)

ESLint (`next/core-web-vitals`) is the only enforcing tool. There's no formatter, and the code mixes quote styles (`'next/image'` vs `"motion/react"` in the same file), semicolons and 2/4-space indentation, so formatting rules are `Proposed` until Q-02 is answered.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-STY-01 | `npm run lint` passes with zero errors and zero warnings before every merge. Don't disable a rule without an inline reason (see §17). | Enforced (`eslint.config.mjs` → `next/core-web-vitals`) | Tool: ESLint | Active |
| STD-STY-02 | All JS/JSX/CSS is formatted by Prettier (2-space indent, single quotes in JS and JSX, semicolons, trailing commas `es5`) plus `prettier-plugin-tailwindcss` for class order. Never hand-format against it. | Baseline (Prettier); quote choice follows the majority in `app/components/*` | Tool: Prettier (proposed) | Proposed (Q-02) |
| STD-STY-03 | Styling is Tailwind utility classes in `className`. No CSS modules, styled-components or `style={{}}`, except for values only known at runtime (e.g. `backgroundImage` from data in `Work.jsx`). | Observed (all components) | Review | Active |
| STD-STY-04 | Dark mode is styled with the `dark:` variant (`@custom-variant dark` on the `.dark` class in `globals.css`). Don't add a second mechanism (media queries, separate stylesheets). | Observed (`globals.css`, `dark:` used in every component) | Review | Active |
| STD-STY-05 | Colours come from the Tailwind palette or the `@theme` tokens (`darkTheme`, `lightHover`, `darkHover`). A new brand colour is added to `@theme`, not written as a hex arbitrary value in `className`. | Observed (tokens used across components); one exception `shadow-[2px_2px_0_#000]` in `Work.jsx` | Review | Active |
| STD-STY-06 | Use only valid Tailwind v4 classes. Opacity uses the slash modifier (`bg-white/50`), not v3 `bg-opacity-*`. No misspelt classes (they fail silently). | Observed (`/50`, `/80`, `/30` used widely); Baseline (Tailwind v4 upgrade guide). Deviations: `bg-opacity-50` (`Navbar.jsx:30,35`), `cusrsor-pointer` (`Work.jsx:36`), `border-grey-500` (`Navbar.jsx:48`) | Review (Tool: `prettier-plugin-tailwindcss` won't catch typos; see §16) | Active |
| STD-STY-07 | Entrance animations use the existing `motion` pattern: `initial` + `whileInView` + `transition`, `duration` ≤ 1 s, `delay` ≤ 1.5 s; hover uses `whileHover={{ scale: 1.05 }}` (1.1 for small icons). | Observed (all `motion.*` usages in `About`, `Header`, `Services`, `Work`, `Contact`) | Review | Active |

## 6. Language and Framework Practices (LNG)

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-LNG-01 | Section components are named exports of arrow functions with destructured props: `export const About = ({ isDarkMode }) => { … }`, imported with `import { About } from …`. | Observed (7/7 components; imports in `app/page.js`) | Review | Active |
| STD-LNG-02 | Next.js special files (`page.js`, `layout.js`) use `export default function <Name>`, as the framework requires. | Observed (`app/page.js`, `app/layout.js`); Baseline (Next.js docs) | Tool: build fails otherwise | Active |
| STD-LNG-03 | The client boundary is explicit: every component file that uses hooks, event handlers, `motion` or browser APIs starts with `'use client'`. `app/layout.js` stays a server component. | Observed: only `app/page.js` declares it and the components inherit it. Baseline (Next.js "Server and Client Components") | Review | Proposed (Q-03) |
| STD-LNG-04 | Browser APIs (`window`, `document`, `localStorage`, `matchMedia`) are used only inside `useEffect` or event handlers, never during render. | Observed (`app/page.js` theme effects) | Review | Active |
| STD-LNG-05 | An effect that subscribes to something (`addEventListener`, timers) has a dependency array and returns a cleanup that unsubscribes. | Baseline (React docs, "Synchronizing with Effects"). Deviation: `Navbar.jsx:16-24` adds a new scroll listener on every render and never removes it | Review (`react-hooks/exhaustive-deps` doesn't catch a missing array) | Active |
| STD-LNG-06 | UI state changes are expressed with React state and conditional classes, not by writing to `ref.current.style`. | Baseline (React docs, "Manipulating the DOM with Refs"). Deviation: `Navbar.jsx:9-14` (also uses the invalid unit `16erm`, so the mobile menu doesn't open) | Review | Proposed (Q-04) |
| STD-LNG-07 | Theme state lives in `app/page.js` (`isDarkMode`, persisted to `localStorage.theme`) and is passed as a prop **only** to components that read it; everything else styles dark mode with `dark:` classes. | Observed (state in `page.js`); `Header`, `Services`, `Contact` receive `isDarkMode` but don't use it | Review | Proposed (Q-04) |
| STD-LNG-08 | Images are rendered with `next/image` `<Image>` from a static import (`assets.<key>`), never with `<img>`. | Enforced (`next/core-web-vitals` → `@next/next/no-img-element`); Observed (all components) | Tool: ESLint | Active |
| STD-LNG-09 | List `key`s use a stable unique field (`title`) when the item has one. Index keys are acceptable only for static arrays from `assets.js` that are never filtered or reordered. | Observed (index keys on static arrays everywhere); Baseline (React docs, "Rendering Lists") | Review | Active |
| STD-LNG-10 | Links have a real destination. No `href=''`, and no quoted JSX expressions (`href='{link}'` renders the literal text). Items without a link render no anchor. | Baseline (HTML). Deviations: `Services.jsx:41`, `Work.jsx:53`, `Footer.jsx:19-21` | Review | Active |
| STD-LNG-11 | Fonts are loaded only with `next/font` in `app/layout.js` and applied through its `className` or `variable` (exposed to Tailwind via `@theme --font-*`), not by raw family name (`font-family: Outfit`). | Observed (`next/font/google` in `layout.js`); Baseline (Next.js font docs: `next/font` self-hosts under a generated family name, so `font-family: Outfit` / `Ovo` in `globals.css` probably doesn't resolve; verify) | Review | Proposed (Q-11) |
| STD-LNG-12 | The project stays plain JavaScript (`.js`/`.jsx`). Adding TypeScript is a separate, explicit decision. | Observed (no `.ts` files; `jsconfig.json`) | Review | Active |

## 7. Error Handling (ERR)

There's only one failure-prone operation: the contact form `fetch` in `Contact.jsx`. It has no `try`/`catch`, doesn't check `response.ok`, and shows the provider's raw `message` to the user.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-ERR-01 | Every network call is wrapped in `try`/`catch`; a network failure or non-JSON response puts the UI into an error state. The UI is never left showing "Sending…". | Baseline (JS/React baseline: recoverable error state). Deviation: `Contact.jsx:10-31` | Review | Active |
| STD-ERR-02 | Check `response.ok` (and `data.success` for Web3Forms) before treating a call as successful. | Baseline (Fetch API / MDN) | Review | Active |
| STD-ERR-03 | Users see a fixed, friendly message ("Something went wrong. Please try again or email me."), never a raw error or provider message. | Baseline. Deviation: `setResult(data.message)` in `Contact.jsx:29` | Review | Active |
| STD-ERR-04 | Async UI has explicit states (`idle` → `sending` → `success` / `error`), and the submit button is disabled while sending. | Baseline | Review | Active |

Next.js `error.js` / `not-found.js` boundaries aren't required for a single static page; the framework defaults are accepted.

## 8. Logging and Observability (LOG)

The site has no server code, logging library, analytics or monitoring, so only the browser console rules apply.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-LOG-01 | No `console.log` in committed code. `console.error` is allowed only in a `catch` block, with a short context string. | Baseline. Deviation: `Contact.jsx:28` | Review now; Tool: ESLint `no-console` (proposed, §16) | Active |
| STD-LOG-02 | Never log form contents (name, email, message) or keys; log only the error type or status code. | Baseline (OWASP Logging Cheat Sheet, PII) | Review | Active |

## 9. Security (SEC)

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-SEC-01 | No keys, tokens or credentials in source. Configuration comes from environment variables; the Web3Forms access key is read from `process.env.NEXT_PUBLIC_WEB3FORMS_ACCESS_KEY`. Values with the `NEXT_PUBLIC_` prefix ship to the browser, so only keys the provider designs to be public may use it. | Baseline (Next.js env docs). Current code has a hard-coded placeholder string in `Contact.jsx:15` | Review | Proposed (Q-05) |
| STD-SEC-02 | `.env` and `.env*.local` files are never committed. A committed `.env.example` lists every variable name with an empty value. | Enforced (`.gitignore`: `.env`, `.env*.local`); `.env.example` is Baseline | Tool: `.gitignore`; Review | Active (`.env.example`: Proposed, Q-05) |
| STD-SEC-03 | Every `target="_blank"` link has `rel="noopener noreferrer"`. | Baseline (OWASP, reverse tabnabbing). Deviation: `Footer.jsx:19-21` | Review; Tool: `react/jsx-no-target-blank` (proposed, §16) | Active |
| STD-SEC-04 | No `dangerouslySetInnerHTML`. Content is rendered as JSX text. | Baseline; none in the code today | Review | Active |
| STD-SEC-05 | The contact form keeps `required` and `type="email"` and adds Web3Forms spam protection (the `botcheck` honeypot field). Client validation is for UX only. | Baseline (Web3Forms docs) | Review | Proposed (Q-05) |
| STD-SEC-06 | `npm audit --omit=dev` reports no high or critical issues before a release (see STD-DEP-03). | Baseline | Review; Tool: CI (proposed) | Proposed (Q-07) |

## 10. Testing (TST)

**There are no tests and no test tooling in the project.** Everything below is `Proposed` until Q-06 is answered.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-TST-01 | Unit/component tests use Vitest + React Testing Library, live next to the component as `<Name>.test.jsx`, and run with `npm test`. | Baseline (JS baseline) | Tool: `npm test` (proposed) | Proposed (Q-06) |
| STD-TST-02 | Components with logic must have tests: `Contact` (success, provider error, network error), `Navbar` (menu open/close, scroll state) and the theme logic in `app/page.js` (default, toggle, persistence). Purely presentational sections don't need unit tests. | Baseline | Review | Proposed (Q-06) |
| STD-TST-03 | E2E smoke tests use Playwright in `e2e/`: page loads, each nav link scrolls to its section, the theme toggle persists across reload, and the contact form succeeds against a mocked route. | Baseline (JS baseline) | Tool: Playwright (proposed) | Proposed (Q-06) |
| STD-TST-04 | Each acceptance criterion has at least one test whose name includes its AC ID, e.g. `it('AC-03.2-1 shows an error when submit fails')`. | Baseline (SDLC 2.0 traceability) | Review | Proposed (Q-06) |
| STD-TST-05 | Select elements by role or label (`getByRole('button', { name: /submit/i })`); `data-testid` only as a last resort. | Baseline (Testing Library guiding principles) | Review | Proposed (Q-06) |
| STD-TST-06 | Tests never call the real Web3Forms API; mock `fetch` (unit) or `page.route` (E2E). | Baseline | Review | Proposed (Q-06) |
| STD-TST-07 | No numeric coverage target at first; STD-TST-02 sets the scope. Revisit if the site gains more logic. | Baseline (small static site) | Review | Proposed (Q-06) |

## 11. Accessibility (A11Y) and Performance (PRF)

Accessibility rules are WCAG 2.2 AA basics that the current code doesn't yet meet in places. Deviations are listed in §16.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-A11Y-01 | Informative images have a descriptive `alt` (logo: "Kashafunnisa Bagewadi"; profile photo); decorative images (arrows, hand icon, backgrounds) use `alt=''`. A link or button containing only an image gets its name from that image's `alt` or from `aria-label`. | Baseline (WCAG 1.1.1, 4.1.2). Partly enforced: `jsx-a11y/alt-text` (via `next/core-web-vitals`) checks only that `alt` exists | Tool (partial): ESLint; Review | Active |
| STD-A11Y-02 | Icon-only controls have an accessible name: the theme toggle (`aria-label="Switch to light/dark theme"`), the menu open/close buttons. | Baseline (WCAG 4.1.2). Deviations: `Navbar.jsx:44,51,58` | Review | Active |
| STD-A11Y-03 | Clickable things are `<button>` or `<a>`, never `onClick` on a `<div>`/`<span>`, so they're keyboard reachable. | Baseline (WCAG 2.1.1). Deviation: mobile menu close `div` in `Navbar.jsx:58` | Review; Tool: `jsx-a11y/click-events-have-key-events` (proposed) | Active |
| STD-A11Y-04 | Every form field has a `<label>` (it may be visually hidden with `sr-only`); a placeholder isn't a label. | Baseline (WCAG 1.3.1, 3.3.2). Deviation: `Contact.jsx:60-74` | Review | Active |
| STD-A11Y-05 | The form status message is in an element with `role="status"` (or `aria-live="polite"`). | Baseline (WCAG 4.1.3). Deviation: `Contact.jsx:80` | Review | Active |
| STD-A11Y-06 | List markup is valid: `<ul>` contains only `<li>`. | Baseline (HTML). Deviation: `<div>` inside `<ul>` in `Navbar.jsx:58` | Review | Active |
| STD-A11Y-07 | Heading levels follow the outline: one `<h1>` (hero), section titles `<h2>`, card titles `<h3>`. The small "eyebrow" line above a section title is a `<p>`, not an `<h4>`. | Observed (`h2` sections, `h3` cards); the `h4` eyebrow before each `h2` is consistent today, so changing it is a choice | Review | Proposed (Q-10) |
| STD-A11Y-08 | Animations respect the user's reduced-motion setting: wrap the page in `<MotionConfig reducedMotion="user">`. | Baseline (WCAG 2.3.3; motion docs) | Review | Proposed (Q-10) |
| STD-PRF-01 | The above-the-fold profile image (`Header.jsx`) uses `<Image priority>`. | Baseline (Next.js Image docs, LCP) | Review | Active |
| STD-PRF-02 | Images that bypass `next/image` (CSS backgrounds and `bgImage` in `public/`) are WebP/AVIF and ≤ 200 KB each. Today `work-1..4.png` are 430-590 KB. | Baseline (web.dev image guidance) | Review | Proposed (Q-09) |
| STD-PRF-03 | Grid layouts are responsive, with a mobile-first column count (e.g. `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4`), not a fixed `grid-cols-4`. | Observed (`About.jsx` uses `grid-cols-1 sm:grid-cols-3`); deviations `Services.jsx:34` (has a TODO), `Work.jsx:32` | Review | Active |

## 12. Dependencies (DEP) and Documentation (DOC)

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-DEP-01 | npm is the only package manager; `package-lock.json` is committed and updated in the same commit as `package.json`. CI installs with `npm ci`. The README shouldn't suggest yarn/pnpm/bun. | Observed (`package-lock.json` v3, no other lockfile) | Review | Active |
| STD-DEP-02 | `next`, `react`, `react-dom` and `eslint-config-next` are pinned to exact versions, and `next` and `eslint-config-next` always move together. Other packages use caret ranges. | Observed (`package.json`) | Review | Active |
| STD-DEP-03 | A new runtime dependency needs a line in the PR saying why existing tools (`motion`, Tailwind, `next/*`) aren't enough, plus its licence (MIT/Apache/BSD/ISC) and recent maintenance. Dev tooling is exempt from the justification. | Baseline | Review | Active |
| STD-DEP-04 | Run `npm outdated` and `npm audit` monthly, and before any release; fix high/critical findings first. | Baseline | Review | Proposed (Q-07) |

### Documentation (DOC)

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-DOC-01 | `README.md` describes this project: what it is, `npm run dev/build/lint`, required env vars, and how it's deployed. Update it in the same PR as any change to those. | Baseline. Current README is create-next-app boilerplate | Review | Active |
| STD-DOC-02 | Comments explain *why*, not *what*. No commented-out code; delete it (Git keeps history). Follow-ups are written `// TODO(#<issue>): …`. | Baseline. Deviations: commented `@theme` block in `globals.css`; untracked TODO in `Services.jsx:35` | Review | Active |
| STD-DOC-03 | JSX section markers like `{/* ------- mobile menu ----------- */}` are allowed for long components. | Observed (`Navbar.jsx:56`) | Review | Active |

## 13. Git and Pull Requests (GIT)

Today: one branch (`main`), two free-form commits ("Initial commit", "first commit - project upload"), one author, no PR template, no issue tracker in use. So there's no observed workflow to keep; everything here is `Proposed` until Q-08 is answered.

| ID | Rule | Origin (evidence) | Enforcement | Status |
|---|---|---|---|---|
| STD-GIT-01 | Work happens on short-lived branches `<type>/<issue-id>-<slug>`, type ∈ `feat`, `fix`, `chore`, `docs`, `test`, `refactor`. The issue ID is required once issues exist (e.g. `fix/12-mobile-menu`). | Baseline (Git baseline) | Review | Proposed (Q-08) |
| STD-GIT-02 | Commits follow Conventional Commits: `<type>(<scope>): <summary>`, scope = component or area, e.g. `fix(navbar): remove scroll listener on unmount (#12)`. | Baseline (conventionalcommits.org) | Review; Tool: commitlint (optional) | Proposed (Q-08) |
| STD-GIT-03 | No direct pushes to `main`. Changes merge through a GitHub PR with squash merge; `main` is protected and requires green CI once CI exists. | Baseline | Tool: GitHub branch protection (proposed) | Proposed (Q-08) |
| STD-GIT-04 | One issue per PR, about 400 changed lines or fewer (excluding `package-lock.json` and binary assets). The PR description includes the linked issue, the AC checklist, tests run, and before/after screenshots in light **and** dark mode for UI changes. | Baseline | Review; Tool: `.github/pull_request_template.md` (proposed) | Proposed (Q-08) |
| STD-GIT-05 | Review: while the project has one developer, the author self-reviews against §15 and runs an automated review (e.g. `/code-review`) before merging. Once there's a second contributor, one approval from someone other than the author is required. | Baseline, adapted to a solo project | Review | Proposed (Q-08) |
| STD-GIT-06 | Build output, dependencies, env files and OS files (`.next/`, `node_modules/`, `.env*`, `.DS_Store`) are never committed. | Enforced (`.gitignore`) | Tool: `.gitignore` | Active |

## 14. Definition of Ready and Definition of Done

**Ready** (before work starts)
- The story has 2–4 testable acceptance criteria with IDs.
- Content (copy, images, links) is supplied. Images are already named per STD-NAM-06 and sized per STD-PRF-02.
- The light and dark appearance is known (design or reference screenshot).
- Dependencies are done or can be mocked (e.g. the Web3Forms key exists, STD-SEC-01).
- Sized at half a day or less; otherwise split.

**Done**
- All ACs pass, each covered by a test once test tooling exists (STD-TST-02, STD-TST-04).
- `npm run lint` is clean (STD-STY-01) and `npm run build` succeeds.
- Naming, structure and styling rules are met (STD-STR-*, STD-NAM-*, STD-STY-03..06).
- Error handling and security rules are met for any network or form code (STD-ERR-*, STD-SEC-01, STD-SEC-03, STD-LOG-01).
- Accessibility basics are met (STD-A11Y-01..06).
- Checked at mobile and desktop widths in both themes (STD-PRF-03, STD-STY-04).
- Reviewed per STD-GIT-05 with the PR hygiene of STD-GIT-04; CI green once it exists.
- README/docs and `.env.example` updated if behaviour or configuration changed (STD-DOC-01).
- Deployed to the production host (Vercel assumed, A-04) and smoke-checked.

## 15. Code Review Checklist

Severity: `Blocker` (must fix before merge) · `Major` (fix before merge unless an exception is recorded) · `Minor` (fix now or open an issue) · `Nit` (optional).

| # | Check | Rules | Default severity |
|---|---|---|---|
| 1 | Does the change do what the issue and ACs say, and nothing beyond the issue? | DoR/DoD | Major |
| 2 | Tests exist for each AC and for any logic (once tooling exists). | STD-TST-02, STD-TST-04..06 | Major |
| 3 | Lint passes; formatting is consistent. | STD-STY-01, STD-STY-02 | Blocker (lint) / Nit (format) |
| 4 | Files, components and variables are named and placed per convention. | STD-STR-*, STD-NAM-* | Minor |
| 5 | Styling uses Tailwind and tokens, `dark:` for dark mode, valid v4 classes, responsive grids. | STD-STY-03..06, STD-PRF-03 | Minor |
| 6 | Effects clean up; browser APIs only in effects/handlers; no DOM writes via refs; `'use client'` where needed. | STD-LNG-03..06 | Major |
| 7 | Links have real `href`s; no quoted JSX expressions. | STD-LNG-10 | Major |
| 8 | Network calls handle failure, check `ok`, show a friendly message, never hang. | STD-ERR-01..04 | Major |
| 9 | No secrets in code; env vars named correctly; `rel="noopener noreferrer"` on new-tab links; no `dangerouslySetInnerHTML`. | STD-SEC-01..05, STD-NAM-09 | Blocker (secret) / Major |
| 10 | No `console.log`; no PII in logs. | STD-LOG-01, STD-LOG-02 | Minor / Major (PII) |
| 11 | Alt text, accessible names, labels, keyboard access, live status, valid lists. | STD-A11Y-01..06 | Major |
| 12 | Images use `next/image`; LCP image has `priority`; new public images within budget. | STD-LNG-08, STD-PRF-01, STD-PRF-02 | Minor |
| 13 | New dependency justified; lockfile updated in the same commit. | STD-DEP-01..03 | Major |
| 14 | Branch, commits, PR size and description follow the workflow. | STD-GIT-01..05 | Nit / Minor |

## 16. Enforcement and Recommended Tooling Changes

None of these have been applied. They're proposals for the owner to accept or reject.

1. **Prettier** (STD-STY-02, Q-02): add devDependencies `prettier` and `prettier-plugin-tailwindcss`, a `.prettierrc` with `{ "singleQuote": true, "jsxSingleQuote": true, "semi": true, "trailingComma": "es5", "plugins": ["prettier-plugin-tailwindcss"] }`, a `"format": "prettier --write ."` script, and a one-time formatting commit.
2. **ESLint additions** in `eslint.config.mjs` (after `next/core-web-vitals`):
   - `"no-console": ["warn", { "allow": ["error"] }]` (STD-LOG-01)
   - `"react/jsx-no-target-blank": "error"` (STD-SEC-03)
   - `"jsx-a11y/click-events-have-key-events": "warn"`, `"jsx-a11y/no-static-element-interactions": "warn"`, `"jsx-a11y/label-has-associated-control": "warn"` (STD-A11Y-03, STD-A11Y-04)
   - Optionally `eslint-plugin-tailwindcss` (if its v4 support suits you) to catch invalid class names (STD-STY-06).
3. **CI** (Q-07): `.github/workflows/ci.yml` on `pull_request` and `push` to `main`: `npm ci` → `npm run lint` → `npm run build` → `npm test` (once it exists) → `npm audit --omit=dev --audit-level=high`.
4. **Branch protection** on `main`: require a PR and a green CI check (STD-GIT-03).
5. **PR template** `.github/pull_request_template.md` with: linked issue, AC checklist, tests run, light/dark screenshots, new-dependency justification (STD-GIT-04, STD-DEP-03).
6. **`.env.example`** with `NEXT_PUBLIC_WEB3FORMS_ACCESS_KEY=` (STD-SEC-01, STD-SEC-02).

**Existing code that doesn't meet `Active` rules** (fix plan is Q-12):

| Where | Issue | Rule |
|---|---|---|
| `Navbar.jsx:9-14` | `translateX(±16erm)` is an invalid unit, so the mobile menu never opens; also DOM writes via ref | STD-LNG-06 |
| `Navbar.jsx:16-24` | Scroll listener added on every render, never removed; uses the global `scrollY` | STD-LNG-05 |
| `Navbar.jsx:6` | `isSroll` typo | STD-NAM-03 |
| `Navbar.jsx:30,35,48` | `bg-opacity-50` (v3 class), `border-grey-500` (invalid) | STD-STY-06 |
| `Navbar.jsx:44,51,58` | Icon-only buttons with no name; clickable `div` inside `<ul>` | STD-A11Y-02, -03, -06 |
| `Contact.jsx:10-31` | No `try`/`catch`, no `response.ok`, raw provider message, `console.log` | STD-ERR-01..03, STD-LOG-01 |
| `Contact.jsx:15` | Hard-coded access-key placeholder | STD-SEC-01 |
| `Contact.jsx:60-80` | Placeholder-only inputs; status not announced | STD-A11Y-04, -05 |
| `Services.jsx:41` | `href='{link}'` renders literally; `link` values are empty | STD-LNG-10 |
| `Work.jsx:53`, `Footer.jsx:19-21` | Empty `href`; `target='_blank'` without `rel` | STD-LNG-10, STD-SEC-03 |
| `Work.jsx:36` | `cusrsor-pointer` typo | STD-STY-06 |
| `Services.jsx:34`, `Work.jsx:32` | Fixed `grid-cols-4` on mobile | STD-PRF-03 |
| `Footer.jsx:9`, `Navbar.jsx:32` | Logo `alt=''`; the nav home link has no accessible name | STD-A11Y-01 |
| `Header.jsx:13` | Profile image has no `priority` and `alt=''` | STD-PRF-01, STD-A11Y-01 |
| `README.md` | Unmodified create-next-app text (mentions Geist and yarn/pnpm/bun) | STD-DOC-01, STD-DEP-01 |
| `app/globals.css:17-25` | Commented-out `@theme` block | STD-DOC-02 |

## 17. Exceptions

- To deviate from a rule, add an inline comment with the rule ID and reason, e.g. `// STD-LNG-09 exception: list is static and has no unique field`, or `// eslint-disable-next-line <rule> -- <reason>` for lint rules.
- Mention every exception in the PR description. A `Major` or `Blocker` exception needs the owner's explicit OK.
- An exception that keeps recurring is a signal to change the rule: propose a new version of it (§1).

## 18. Assumptions

| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|
| A-01 | The project is maintained by one developer (the owner), so review is self-review plus automated review for now. | GIT-05 should require a second approver | Q-08 |
| A-02 | Where the code is inconsistent, the majority pattern is the intended convention (kebab-case image files, single quotes in components). | NAM-06 and STY-02 pick the wrong side | Q-01, Q-02 |
| A-03 | The site stays a single static page with no backend, database or API routes, so DB naming, API conventions and server logging are out of scope. | §4, §7 and §8 need server-side rules | — |
| A-04 | Deployment target is Vercel (create-next-app default, `.vercel` in `.gitignore`); nothing in the repo confirms it. | DoD "deployed to" and the CI/preview setup change | Q-07 |
| A-05 | The Web3Forms access key is meant to be public (the provider's design), so `NEXT_PUBLIC_` is acceptable. | If the key must stay private, the form needs a server route handler instead | Q-05 |
| A-06 | No issue tracker is in use yet, so issue IDs in branches/commits are optional until one is. | GIT-01/02 should require IDs now | Q-08 |
| A-07 | The `isDarkMode` prop passed to `Header`, `Services` and `Contact` is leftover, not planned future use. | LNG-07 would remove props that were meant to be used | Q-04 |

## 19. Open Questions

| ID | Question | Options and recommendation | Affects rules |
|---|---|---|---|
| Q-01 | Image file names mix `kebab-case` (~38 files) and `snake_case` (5 files: `mail_icon*.png`, `sun_icon.png`, `moon_icon.png`, `profile_img.png`). Which is the standard? | (a) **kebab-case, rename the 5 files and update `assets.js` (recommended)**; (b) allow both; (c) snake_case everywhere | STD-NAM-06 |
| Q-02 | Adopt Prettier to settle mixed quotes/semicolons/indentation? | (a) **Prettier with single quotes, semicolons, `prettier-plugin-tailwindcss`, one formatting commit (recommended)**; (b) Prettier defaults (double quotes, matching `layout.js`/`page.js`); (c) no formatter, review only | STD-STY-02 |
| Q-03 | Only `app/page.js` declares `'use client'`; the components rely on it. Make the boundary explicit per component? | (a) **Add `'use client'` to each component using hooks/`motion`/handlers (recommended; safe if the page later becomes a server component)**; (b) keep the single page-level boundary | STD-LNG-03 |
| Q-04 | UI state approach: the mobile menu writes to `ref.current.style`, and `isDarkMode` is passed to components that don't use it. | (a) **Menu open state in `useState` + conditional classes; pass `isDarkMode` only where an image swap needs it (recommended)**; (b) also replace image swaps with `dark:hidden`/`hidden dark:block` pairs and drop the prop entirely; (c) keep as is | STD-LNG-06, STD-LNG-07 |
| Q-05 | Contact form configuration and spam protection. | (a) **`NEXT_PUBLIC_WEB3FORMS_ACCESS_KEY` env var + `.env.example` + Web3Forms honeypot (recommended)**; (b) keep the key in code; (c) proxy through a Next.js route handler with a server-only key | STD-SEC-01, STD-SEC-02, STD-SEC-05 |
| Q-06 | No tests exist. Adopt test tooling, and at what scope? | (a) **Vitest + RTL for `Contact`/`Navbar`/theme logic, plus a Playwright smoke suite, no numeric coverage target (recommended)**; (b) Playwright smoke only; (c) no automated tests | STD-TST-01..07 |
| Q-07 | No CI exists. Add GitHub Actions? Where is the site deployed? | (a) **CI running lint, build, tests and `npm audit` on PRs; confirm Vercel as host (recommended)**; (b) rely on Vercel's build check only | STD-SEC-06, STD-DEP-04, STD-GIT-03 |
| Q-08 | Git workflow for a solo project. | (a) **Branch + PR + squash merge, Conventional Commits, self-review + `/code-review`, protected `main` (recommended)**; (b) commit to `main` directly with Conventional Commits only; (c) full team workflow with a second approver | STD-GIT-01..05 |
| Q-09 | Clean up duplicate and oversized assets? `assets/public/` duplicates `public/`; `profile-img.png`/`profile_img.png` and `user-img.png`/`user-image.png` are near-duplicates; 3 assets and 5 create-next-app SVGs are unused; `work-*.png` are 430-590 KB. | (a) **Delete duplicates/unused, convert `work-*` to WebP ≤ 200 KB (recommended)**; (b) leave as is | STD-STR-08, STD-PRF-02 |
| Q-10 | Accessibility choices that change a consistent pattern: make the `h4` eyebrow above each section title a `<p>`, and honour reduced motion? | (a) **Both (recommended)**; (b) reduced motion only; (c) neither | STD-A11Y-07, STD-A11Y-08 |
| Q-11 | Fonts: `globals.css` sets `font-family: Outfit`/`Ovo` by name, and `layout.js` applies both fonts' `className` to `<body>` (the second overrides the first). Switch to `next/font` CSS variables mapped to `@theme --font-outfit/--font-ovo`? | (a) **Yes, after checking in the browser which font actually renders (recommended)**; (b) keep the current setup | STD-LNG-11 |
| Q-12 | How should existing deviations (§16 table) be fixed? | (a) **One `fix` PR for functional bugs (mobile menu, scroll listener, links, contact error handling), the rest fixed as files are touched (recommended)**; (b) one big cleanup PR; (c) only new code must comply | All rules with deviations |
