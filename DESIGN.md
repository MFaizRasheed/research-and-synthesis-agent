# Design System & UX Guidelines

**Product:** Research & Synthesis Agent
**Stack:** React 19 · TypeScript · Vite · Tailwind CSS
**Status:** Implemented in `frontend/`

---

## 1. Design Philosophy

Three principles:

1. **Clarity over decoration.** Research topics and results are protagonist. Chrome is muted.
2. **Immediate feedback.** Loading states, errors, API health always visible.
3. **Calm density.** Show enough to compare without crowding.

---

## 2. Visual Identity

### Color System

Dark theme with gold accents:

| Token | Hex | Usage |
|-------|-----|-------|
| `bg-primary` | `#0c0d11` | Page background |
| `bg-secondary` | `#15171d` | Card surfaces, chat bubbles |
| `bg-tertiary` | `#1c1e26` | Input backgrounds |
| `accent-gold` | `#d4a853` | Primary actions, highlights, user bubbles |
| `accent-gold-light` | `#e8c87a` | Hover states |
| `text-primary` | `#f4f4f5` | Headings, values, user text |
| `text-secondary` | `#a1a1aa` | Body text |
| `text-muted` | `#71717a` | Labels, hints, timestamps |
| `border-color` | `#2a2d38` | Card borders, input borders |
| `success` | `#34d399` | API online, completed tasks |
| `error` | `#f87171` | Errors, failed tasks |
| `warning` | `#fbbf24` | Running tasks |

### Typography

| Role | Font | Size |
|------|------|------|
| Display | Playfair Display | 20-24px |
| Headings | DM Sans | 16-20px |
| Body | DM Sans | 14px |
| Labels | DM Sans | 12px |

### Layout

- Max width: 6xl (1152px)
- Responsive: single column → with sidebar
- Gap: 6 (24px), 8 (32px)
- Padding: 4 (16px), 8 (32px)

---

## 3. Components

### Header
- Logo (gold chat icon) + title "Research Agent" left
- API status indicator (dot + "API online/offline") right
- Tasks button right
- Sticky, backdrop blur

### Chat Area
- Scrollable message list
- User messages: gold background, dark text, right-aligned
- Assistant messages: secondary background, light text, left-aligned
- Timestamps on messages
- Loading indicator (bouncing dots)
- Status badges for research tasks

### Chat Input
- Textarea with auto-expand
- Character count (X / 5000)
- Send button with loading spinner
- Disabled state while loading

### Tasks Panel
- Slide-in sidebar (w-80)
- Task list with topic text, status badges
- Status: Pending (gray), Running (yellow), Completed (green), Failed (red)
- Close button

### Empty State
- Centered icon + "Start a conversation"
- Subtitle: "Enter a research topic and I'll search the web, gather sources, and create a comprehensive report."

---

## 4. Animations

| Moment | Effect |
|--------|--------|
| Page load | fadeIn (0.6s) |
| Tasks panel | slideUp (0.5s) |
| Message appear | slideUp (0.5s) |
| Button click | scale (0.98) |
| Loading dots | bounce (1s, staggered) |

---

## 5. States

| State | Treatment |
|-------|-----------|
| Empty chat | Empty state with icon |
| Loading | Spinner in input, disabled input |
| Error | Red error banner above chat |
| API offline | Red indicator in header |

---

## 6. Accessibility

- Color + text together for status (not color alone)
- Focus rings on all interactive elements
- Semantic HTML (header, main, aside)
- ARIA labels for icons and buttons

---

## 7. Responsive

| Breakpoint | Layout |
|------------|--------|
| < 640px | Single column, full-width input |
| ≥ 640px | Chat with optional tasks sidebar |
| ≥ 1024px | Full layout with sidebar |

---

## 8. API Integration

### Endpoints Used
- `GET /health` - Poll every 30s for API status
- `POST /research` - Start research task
- `GET /research/{task_id}` - Get task status
- `GET /research/{task_id}/result` - Get task results

### Error Handling
- Network errors: Show error banner
- 429 Rate Limited: Show warning
- 500 Server Error: Show generic error message

### Loading States
- Initial: Empty state or history load
- Sending: Button spinner + disabled input
- Tasks: Loading spinner in panel

---

## Implementation Notes

The frontend was adapted from the original design to fit the Research & Synthesis Agent:
- Chat messages become research topics (user) and results (assistant)
- Tickets panel becomes Tasks panel showing research task history
- Status tracking for research tasks (pending → running → completed/failed)

### Files Created

- `frontend/package.json` - Dependencies and scripts
- `frontend/vite.config.ts` - Vite configuration with API proxy
- `frontend/tsconfig.json` - TypeScript configuration
- `frontend/tailwind.config.js` - Tailwind with design tokens
- `frontend/index.html` - Entry HTML
- `frontend/src/main.tsx` - React entry point
- `frontend/src/App.tsx` - Main application component
- `frontend/src/index.css` - Global styles
- `frontend/src/api/client.ts` - TypeScript API client
- `frontend/src/components/Header.tsx` - Header component
- `frontend/src/components/ChatArea.tsx` - Chat messages display
- `frontend/src/components/ChatInput.tsx` - Input component
- `frontend/src/components/EmptyState.tsx` - Empty state
- `frontend/src/components/ErrorBanner.tsx` - Error display
- `frontend/src/components/TasksPanel.tsx` - Tasks sidebar

*Backend API documentation: CLAUDE.md*