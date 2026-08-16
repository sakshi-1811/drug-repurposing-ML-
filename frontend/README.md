# DrugRepurpose — Frontend

A **React 18 + TypeScript + Tailwind CSS** single-page application for the
DrugRepurpose clinical drug-recommendation assistant. It communicates with a
FastAPI backend over REST (`/api/*`) and runs on Vite in development.

---

## Table of Contents

1. [Tech Stack](#tech-stack)
2. [Getting Started](#getting-started)
3. [Project Structure](#project-structure)
4. [Architecture Overview](#architecture-overview)
5. [Routing](#routing)
6. [Pages (Detailed)](#pages-detailed)
7. [Components (Detailed)](#components-detailed)
8. [API Layer (`lib/api.ts`)](#api-layer-libapits)
9. [Design System](#design-system)
10. [Configuration Files](#configuration-files)
11. [Data Flow Walkthrough](#data-flow-walkthrough)
12. [Adding a New Feature](#adding-a-new-feature)
13. [Useful Commands](#useful-commands)

---

## Tech Stack

| Layer          | Technology                                              |
| -------------- | ------------------------------------------------------- |
| Framework      | React 18 (with `react-router-dom` v6 for routing)      |
| Language       | TypeScript 5                                            |
| Styling        | Tailwind CSS 3 + custom design tokens in `tailwind.config.js` |
| Charts         | Recharts (bar charts, pie charts)                       |
| Icons          | Lucide React                                            |
| Utility        | `clsx` + `tailwind-merge` (via the `cn()` helper)      |
| Build / Dev    | Vite 5 (`@vitejs/plugin-react`)                         |
| Fonts          | Google Fonts — Inter, Manrope, IBM Plex Mono            |

---

## Getting Started

```bash
# From the project root
cd frontend
npm install
npm run dev          # → http://localhost:5173
```

The Vite dev server **proxies** every `/api/*` request to `http://localhost:8000`
(the FastAPI backend) automatically — see `vite.config.ts`. So make sure the
backend is running in a separate terminal before using the app.

---

## Project Structure

```
frontend/
├── index.html                 # HTML shell — loads Google Fonts + mounts React
├── package.json               # deps & scripts (dev / build / preview)
├── vite.config.ts             # Vite config: React plugin, @ alias, API proxy
├── tailwind.config.js         # Design tokens: colors, fonts, shadows, animations
├── postcss.config.js          # PostCSS → Tailwind + Autoprefixer
├── tsconfig.json              # TypeScript config (paths: @/* → src/*)
├── tsconfig.node.json         # Node-side TS config for Vite itself
│
└── src/
    ├── main.tsx               # Entry point — renders <BrowserRouter> + <App>
    ├── App.tsx                # Top-level route definitions
    ├── index.css              # Global CSS — Tailwind directives + base styles
    ├── vite-env.d.ts          # Vite client types
    │
    ├── lib/                   # Shared utilities
    │   ├── api.ts             # ← All API calls + TypeScript types (mirrors backend schemas)
    │   └── utils.ts           # cn() helper (clsx + tailwind-merge)
    │
    ├── pages/                 # Route-level page components (one per route)
    │   ├── HomePage.tsx       # "/" — search form + KPI summary strip
    │   ├── ResultsPage.tsx    # "/results" — curated + ML drug recommendations
    │   ├── DashboardPage.tsx  # "/dashboard" — analytics + model metrics + CSV upload
    │   ├── ChatPage.tsx       # "/chat" — conversational doctor assistant
    │   └── DrugFinderPage.tsx # "/drug-finder" — reverse lookup: drug → diseases
    │
    └── components/            # Reusable UI pieces
        ├── Header.tsx         # App header with nav bar + ECG divider
        ├── Disclaimer.tsx     # Medical disclaimer banner
        ├── EcgDivider.tsx     # Animated ECG heartbeat SVG line
        ├── DrugCard.tsx       # Drug result card (used on Results page)
        ├── KpiRow.tsx         # Row of KPI stat cards
        ├── DiseaseAccordion.tsx  # Expandable disease detail (Drug Finder page)
        │
        └── ui/                # Low-level UI primitives (shadcn-style)
            ├── button.tsx     # <Button> — variants: primary, outline, ghost
            ├── card.tsx       # <Card> (hover lift) + <CardStatic> (no hover)
            ├── badge.tsx      # <Badge> — tones: curated, dataset, ml, neutral
            ├── input.tsx      # <Input> — styled text input
            ├── select.tsx     # <Select> — styled native <select>
            └── slider.tsx     # <Slider> — styled native range input
```

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────┐
│                     Browser (React SPA)                  │
│                                                          │
│  main.tsx → BrowserRouter → App.tsx (Routes)             │
│       │                                                  │
│       ├── HomePage ──────┐                               │
│       ├── ResultsPage    │  All pages import             │
│       ├── DashboardPage  ├──► components/* + ui/*        │
│       ├── ChatPage       │  and call lib/api.ts          │
│       └── DrugFinderPage ┘                               │
│                                                          │
│  lib/api.ts ──► fetch("/api/*") ──► Vite proxy           │
└──────────────────────────┬───────────────────────────────┘
                           │  HTTP (JSON)
                           ▼
              FastAPI backend @ :8000/api/*
```

**Key design decisions:**

- **No global state management** (Redux, Zustand, etc.) — each page manages its
  own state with `React.useState` / `React.useEffect`. The app is small enough
  that prop-drilling and URL search params handle all state needs.
- **API calls use URL-relative paths** (`/api/...`). Vite's dev server proxies
  them to `localhost:8000`. In production, you'd serve both from the same origin
  or configure the proxy differently.
- **No external component library** — all UI primitives (`Button`, `Card`,
  `Badge`, `Input`, `Select`, `Slider`) are hand-written in `components/ui/`,
  following the shadcn/ui pattern of copy-paste-own components.

---

## Routing

Defined in [`App.tsx`](src/App.tsx):

| Path            | Component          | Description                                     |
| --------------- | ------------------ | ----------------------------------------------- |
| `/`             | `HomePage`         | Patient case entry form + KPI summary           |
| `/results`      | `ResultsPage`      | Drug recommendations (curated + ML)             |
| `/dashboard`    | `DashboardPage`    | Dataset analytics, model metrics, CSV upload    |
| `/chat`         | `ChatPage`         | Doctor Chat (RAG or curated fallback)           |
| `/drug-finder`  | `DrugFinderPage`   | Reverse lookup: pick a drug, see all diseases   |

Navigation between pages is done via the **Header nav bar** (present on every
page) and programmatic `useNavigate()` calls (e.g., the search form navigates
to `/results?disease=...&age=...&gender=...&severity=...`).

---

## Pages (Detailed)

### 1. `HomePage.tsx` — `/`

The landing page. On mount it fetches:
- `GET /api/diseases` — populates the condition dropdown
- `GET /api/home-summary` — fills the KPI strip (curated conditions, reference
  medicines, ML training records, candidate compounds)

**User flow:**
1. Select a condition from the dropdown (or type a free-text name).
2. Fill in patient age, gender, severity (1–5 slider).
3. Click **"Get Recommendation"** → navigates to `/results` with URL search
   params.

**Key components used:** `Header`, `Disclaimer`, `KpiRow`, `Card`, `Button`,
`Input`, `Select`, `Slider`.

---

### 2. `ResultsPage.tsx` — `/results`

Reads URL search params (`disease`, `age`, `gender`, `severity`) and calls
`POST /api/recommend` to fetch results. Displays two sections:

#### Curated Section (top)
- **`curated` source** → renders a grid of `DrugCard` components showing match
  scores, drug class, line of treatment, typical role, and side effects.
- **`dataset` source** → shows a fallback info box with dataset-listed treatments.
- **`none` source** → amber warning that no data was found.

#### ML Section (bottom)
- Shows a classifier's predicted repurposing candidates, scored by match
  probability.
- Includes a **category dropdown** — the backend auto-guesses the best disease
  category, but the user can override it, which re-fetches ML results.
- An explanatory callout describes how the ML score is computed.

**Separated by:** the animated `EcgDivider` component.

---

### 3. `DashboardPage.tsx` — `/dashboard`

Fetches `GET /api/dashboard` on mount. Optionally, doctors can **upload a
patient CSV** (`POST /api/dashboard/upload`) to replace the default dataset.

**Sections rendered:**
1. **KPI row** — curated conditions, reference drugs, dataset diseases, avg
   severity.
2. **Model Performance** — test accuracy, precision, recall, ROC-AUC (from the
   trained classifier). Shows confusion matrix table and a feature-importance
   bar chart.
3. **High-Severity Watchlist** — bar chart of diseases with severity ≥ 4.
4. **Dataset Analytics** — 4-panel grid: top diseases, severity distribution,
   age group distribution, dosage form distribution.
5. **Side Effects** — most frequent reported side effects bar chart.
6. **Molecular Similarity** — avg similarity score by drug (exploratory).
7. **Patient Record Explorer** — scrollable table showing first 25 rows × 8
   columns of the loaded dataset.

**Local helper:** `MiniBarChart` — a thin wrapper around Recharts' `BarChart`
with consistent styling, used for all the analytics charts on this page.

---

### 4. `ChatPage.tsx` — `/chat`

A chat interface for asking drug/condition questions in plain language.

- Messages are managed with local `useState` (array of `ChatMessage` objects).
- Each user message is sent via `POST /api/chat` with the full conversation
  `history` for context.
- Responses are tagged with a `source` badge: **"RAG · grounded"** (Gemini +
  FAISS) or **"Curated fallback"** (no vector DB / no API key).
- Auto-scrolls to the latest message. Includes a "Clear conversation" button.

---

### 5. `DrugFinderPage.tsx` — `/drug-finder`

A reverse-lookup tool: start from a drug name, see every condition it's linked
to in the dataset.

**On mount:** fetches `GET /api/drugs` to populate a `<datalist>` autocomplete.

**On search:** calls `GET /api/drug-diseases?drug_name=...` and renders:
1. **KPI row** — drug name, diseases found, avg confidence, avg similarity.
2. **Charts** (if ≥ 2 diseases) — confidence-score bar chart + disease-category
   pie chart.
3. **Disease list** — an expandable accordion (`DiseaseAccordion`) for each
   disease showing symptoms, side effects, clinical trial phase, similarity
   score, target proteins, and gene targets.
4. **Download CSV** button — generates a client-side CSV export of the results.

---

## Components (Detailed)

### `Header.tsx`
The top-of-page hero banner, used by every page. Contains:
- App logo (Activity icon), title, and subtitle text.
- **Navigation bar** — four `NavLink` items: Search, Drug → Disease Finder,
  Dashboard, Doctor Chat. Active link gets a white background.
- An `EcgDivider` in white tone running beneath the nav.

### `Disclaimer.tsx`
A static amber-toned warning banner reminding users this is an educational demo,
not a substitute for professional medical advice. Appears on the Home, Results,
Chat, and Drug Finder pages.

### `EcgDivider.tsx`
The app's signature visual element — an **animated ECG/heartbeat SVG line**.
- `buildWaveform()` generates a repeating heartbeat path (6 units across the
  viewport).
- A secondary glowing path with `strokeDasharray="60 940"` and the
  `animate-pulseTravel` CSS animation creates a "pulse" that travels across the
  waveform continuously.
- Supports two tones: `"teal"` (for section dividers) and `"white"` (inside the
  header).

### `DrugCard.tsx`
A card displaying a single drug recommendation. Shows:
- Drug name + drug class.
- A gradient pill with the match score (teal for curated, violet for ML).
- A chip label (e.g., "First-Line", "Phase III").
- Footnote text + optional side-effect warning.

### `KpiRow.tsx`
A responsive grid of stat cards. Each card shows an icon, a label, and a
large monospace value. Used on the Home page, Dashboard, and Drug Finder page.

### `DiseaseAccordion.tsx`
A collapsible card built on native `<details>`/`<summary>` (no JS accordion
library). Shows the disease name, category badge, and confidence score in the
summary; expands to reveal symptoms, side effects, trial phase, similarity
score, target proteins, and gene targets as chip lists.

### `ui/` — Primitive Components

| Component | File        | Notes                                                                |
| --------- | ----------- | -------------------------------------------------------------------- |
| `Button`  | `button.tsx`| `forwardRef`, 3 variants (`primary`/`outline`/`ghost`), 3 sizes      |
| `Card`    | `card.tsx`  | Hover shadow lift. Also exports `CardStatic` (no hover, for grids)   |
| `Badge`   | `badge.tsx` | 4 tones: `curated` (green), `dataset` (amber), `ml` (violet), `neutral` |
| `Input`   | `input.tsx` | Styled `<input>` with border/focus ring                              |
| `Select`  | `select.tsx`| Styled native `<select>` with custom arrow                          |
| `Slider`  | `slider.tsx`| Styled native `<input type="range">` with teal accent               |

---

## API Layer (`lib/api.ts`)

All backend communication is centralized in a single file. It exports:

### TypeScript Types
Every type mirrors a Pydantic model from `backend/app/schemas.py`:

| Type                  | Used By            | Description                                      |
| --------------------- | ------------------ | ------------------------------------------------ |
| `CuratedDrug`         | ResultsPage        | A curated drug match (name, class, score, etc.)  |
| `MlDrug`              | ResultsPage        | An ML-predicted drug candidate                   |
| `RecommendResponse`   | ResultsPage        | Full recommendation payload (curated + ML)       |
| `ChatMessage`         | ChatPage           | `{ role, content }` for conversation history     |
| `ChatResponse`        | ChatPage           | `{ reply, source }` from the chat endpoint       |
| `HomeSummary`         | HomePage           | KPI numbers for the landing page                 |
| `DiseaseList`         | HomePage           | Lists of curated / dataset / all disease names   |
| `ModelMetrics`        | DashboardPage      | Accuracy, precision, recall, ROC-AUC, etc.       |
| `DashboardPayload`    | DashboardPage      | Full dashboard data (KPIs, charts, table)        |
| `DrugList`            | DrugFinderPage     | List of all drug names in the dataset            |
| `DrugDiseaseEntry`    | DrugFinderPage     | One disease row for a given drug                 |
| `DrugFinderResponse`  | DrugFinderPage     | Summary + array of disease entries               |

### `request<T>()` — Internal Fetch Wrapper
- Validates that the path starts with `/api/`.
- Automatically sets `Content-Type: application/json` for non-FormData bodies.
- Parses error details from the response body on failure.

### `api` Object — Public API
```ts
api.health()                    // GET  /api/health
api.diseases()                  // GET  /api/diseases
api.homeSummary()               // GET  /api/home-summary
api.recommend({ ... })          // POST /api/recommend
api.dashboard()                 // GET  /api/dashboard
api.dashboardUpload(file)       // POST /api/dashboard/upload (multipart)
api.chat(message, history)      // POST /api/chat
api.drugs()                     // GET  /api/drugs
api.drugDiseases(drugName)      // GET  /api/drug-diseases?drug_name=...
```

---

## Design System

### Color Palette (from `tailwind.config.js`)

| Token            | Hex         | Usage                                        |
| ---------------- | ----------- | -------------------------------------------- |
| `ink`            | `#0f172a`   | Primary text, header background              |
| `teal`           | `#0e7490`   | Primary accent, curated scores, buttons      |
| `teal-deep`      | `#155e75`   | Button hover, deep teal text                 |
| `teal-light`     | `#67e8f9`   | ECG glow, light teal accents                 |
| `surface`        | `#f3f5f8`   | Page background                              |
| `violet`         | `#6d28d9`   | ML section accent                            |
| `violet-soft`    | `#ede9fe`   | ML badges, light violet backgrounds          |
| `violet-deep`    | `#4c1d95`   | Deep violet text                             |
| `amber`          | `#d97706`   | Warnings, dataset badges                     |
| `danger`         | `#dc2626`   | Error text, side effects                     |
| `border`         | `#e2e8f0`   | Card borders, dividers                       |

### Typography

| Role       | Font Family     | Tailwind Class    |
| ---------- | --------------- | ----------------- |
| Body text  | Inter           | `font-sans`       |
| Headings   | Manrope         | `font-display`    |
| Data/Mono  | IBM Plex Mono   | `font-mono`       |

### Shadows

| Token         | Effect                                          |
| ------------- | ----------------------------------------------- |
| `shadow-card`       | Subtle resting card shadow                |
| `shadow-card-hover` | Elevated shadow on card hover             |
| `shadow-header`     | Deep shadow for the header banner         |

### Animations

| Animation        | Description                                       |
| ---------------- | ------------------------------------------------- |
| `pulseTravel`    | A `strokeDashoffset` animation that makes a       |
|                  | glowing dot travel across the ECG waveform SVG.   |
|                  | Duration: 3.2s, linear, infinite.                 |

### Accessibility

- `prefers-reduced-motion` is respected — all animations collapse to near-zero
  duration.
- `:focus-visible` outlines are styled with a 2px teal ring.
- Text selection uses a teal highlight (`::selection`).

---

## Configuration Files

### `vite.config.ts`
- **React plugin** for JSX transform and fast refresh.
- **`@` path alias** → `./src` (so imports look like `@/components/Header`).
- **Dev proxy** → `/api` requests forward to `http://localhost:8000` (the
  backend). This means the frontend never hard-codes the backend URL.

### `tailwind.config.js`
- Custom color tokens, font families, box shadows, and the `pulseTravel`
  keyframe animation.
- Content globs: `./index.html` and `./src/**/*.{ts,tsx}`.

### `tsconfig.json`
- Strict mode enabled.
- Path alias: `@/*` → `./src/*`.
- Target: ES2020, module: ESNext.

### `postcss.config.js`
- Plugins: `tailwindcss`, `autoprefixer`.

### `index.html`
- Loads Google Fonts (Inter, Manrope, IBM Plex Mono) via `<link>`.
- Mounts the React app into `<div id="root">`.

---

## Data Flow Walkthrough

Here's how data flows through the app for the most common use case — **getting
a drug recommendation**:

```
1. User lands on HomePage ("/")
   │
   ├─ useEffect → api.diseases()     → populates condition dropdown
   └─ useEffect → api.homeSummary()  → fills KPI strip
   │
2. User fills the form (condition, age, gender, severity)
   │
   └─ handleSubmit() → navigate("/results?disease=...&age=...&gender=...&severity=...")
   │
3. ResultsPage mounts, reads URL search params
   │
   └─ useEffect → api.recommend({ disease_name, age, gender, severity })
      │
      └─ Backend responds with RecommendResponse:
         ├─ curated_drugs[]    → rendered as DrugCard grid (teal)
         ├─ ml_drugs[]         → rendered as DrugCard grid (violet)
         ├─ curated_source     → determines which curated section to show
         └─ all_categories     → populates the category override dropdown
   │
4. User optionally changes the disease category dropdown
   │
   └─ load(newCategory) → api.recommend({ ..., category_override }) → re-renders ML section
```

---

## Adding a New Feature

### Adding a new page

1. Create `src/pages/MyPage.tsx` exporting a `MyPage` component.
2. Add a route in `App.tsx`:
   ```tsx
   <Route path="/my-page" element={<MyPage />} />
   ```
3. Add a nav item in `Header.tsx`'s `NAV_ITEMS` array:
   ```ts
   { to: "/my-page", label: "My Page", icon: SomeIcon },
   ```

### Adding a new API call

1. Add the TypeScript response type in `lib/api.ts`.
2. Add the method to the `api` object:
   ```ts
   myEndpoint: (param: string) =>
     request<MyResponse>(`/api/my-endpoint?param=${encodeURIComponent(param)}`),
   ```
3. Call `api.myEndpoint(...)` from your page component.

### Adding a new UI primitive

1. Create `src/components/ui/my-widget.tsx`.
2. Use the `cn()` helper for conditional class merging.
3. Follow the existing pattern: export a named component, accept `className` as
   a prop, spread remaining HTML attributes.

---

## Useful Commands

```bash
npm run dev       # Start Vite dev server → http://localhost:5173
npm run build     # TypeScript check + Vite production build → dist/
npm run preview   # Preview the production build locally
```
