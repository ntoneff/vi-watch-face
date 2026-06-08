# VI Design Tokens — adapted for the watch face

Source of truth: `vi-dashboard/client/src/index.css` (`:root`) and `WallDashboard.css`.
Captured for the Galaxy Watch 8 face. The wallboard's 30-minute focus grid is the
direct inspiration for the pomodoro ring.

## Palette (exact hex)

| Token | Hex | Use on watch |
|---|---|---|
| `--bg` | `#0a1628` | Interactive background (brand navy). **Ambient → pure `#000000`** for battery. |
| `--bg-card` | `rgba(91,155,213,0.06)` | Subtle panel tint |
| `--text` | `#c8dce8` | Primary text (time, big numbers) |
| `--text-muted` | `#7a94a8` | Secondary labels |
| `--text-dim` | `#5a7a90` | Tertiary / units |
| `--cyan` | `#5b9bd5` | Primary blue — **future/remaining pomodoros** |
| `--cyan-bright` | `#7ec8e3` | Accent highlight |
| `--orange` | `#e8a33c` | Highlight — **current pomodoro**, active accents |
| `--orange-dark` | `#c97b1c` | Orange shade |
| `--green` | `#3ddc84` | Good/positive (e.g. step goal met) |
| `--red` | `#cc2030` | Danger/high |
| `--lime` | `#b8d430` | Improving |

### Pomodoro chunk states (from `.wall-chunk`)
- **current** → `--orange` `#e8a33c`
- **future / remaining** → `--cyan` `#5b9bd5`
- **past** → faded blue `rgba(91,155,213,0.14)` over navy ≈ **`#152940`** (solid dark blue)

## Typography
- **Rajdhani** (Google Font, SIL OFL — free to bundle) — condensed, techy. Weights used:
  400 / 500 / 600 / 700. Numbers use **tabular-nums**.
- Bundle TTFs in `watchface/src/main/res/font/`.

## Pomodoro day model (from `WallTime.jsx`)
- `DAY_START = 07:30` (450 min), `DAY_END = 22:30` (1350 min), `CHUNK = 30` min → **30 blocks**.
- Block i (0..29) spans `[450 + 30i, 450 + 30(i+1))` minutes since midnight.
- State vs `nowMin = hour*60 + minute`:
  - `past`    when `nowMin >= 450 + 30*(i+1)`
  - `current` when `450 + 30*i <= nowMin < 450 + 30*(i+1)`
  - `future`  when `nowMin < 450 + 30*i`

## Watch adaptation notes
- AMOLED round 438×438 (design on 450×450 virtual canvas, scales).
- Glows in the CSS (`box-shadow`) don't exist in WFF — approximate with a soft halo
  image or just a solid dot; keep ambient ultra-minimal (≤15% lit pixels).
