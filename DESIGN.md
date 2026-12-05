---
name: Octopalm 2
description: Nocturnal Harbor Gallery — pure black anime archive pairing a fixed coastal twilight hero with a centered 5-poster Top 100 showcase rail.
colors:
  void-black: "#000000"
  harbor-ink: "#0a0c12"
  abyss-panel: "#0e121b"
  pure-white: "#ffffff"
  muted-chrome: "#8e929b"
  moonlight-tint: "#d6e2ff"
  cobalt-mark: "#1947a6"
  cobalt-signal: "#3b74e8"
typography:
  display:
    fontFamily: "Bricolage Grotesque, sans-serif"
    fontSize: "clamp(3.25rem, 6.2vw, 5.4rem)"
    fontWeight: 800
    lineHeight: 0.95
    letterSpacing: "-0.03em"
  headline:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: "clamp(1.25rem, 2vw, 1.55rem)"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Manrope, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.45
    letterSpacing: "0.01em"
rounded:
  none: "0px"
  sm: "4px"
  pill: "999px"
spacing:
  sm: "12px"
  md: "24px"
  lg: "56px"
  xl: "84px"
components:
  button-hero:
    backgroundColor: "rgba(0, 0, 0, 0.62)"
    textColor: "{colors.pure-white}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "12px 22px"
  button-hero-hover:
    backgroundColor: "{colors.pure-white}"
    textColor: "{colors.void-black}"
  nav-link:
    textColor: "{colors.muted-chrome}"
    typography: "{typography.label}"
    padding: "6px 2px"
  nav-link-hover:
    textColor: "{colors.pure-white}"
  poster-card:
    backgroundColor: "{colors.harbor-ink}"
    textColor: "{colors.pure-white}"
    rounded: "{rounded.none}"
---

# Design System: Octopalm 2

## Overview

**Creative North Star: "Nocturnal Harbor Gallery"**

Octopalm 2 pairs a fixed midnight harbor pier first viewport with a pitch-black archival gallery. Rather than surfacing noisy card grids and chrome badges everywhere, the interface holds silence on `#000000` and reveals rich metadata—scores, seasons, synopses, and bookmark controls—on hover or selection.

Typography alternates between expressive geometric display (`Bricolage Grotesque`) for the hero mark and crisp monospace (`JetBrains Mono`) for navigation, section headings, and tabular telemetry, anchored by `Manrope` for long-form synopses.

**Key Characteristics:**
- Pure void-black (`#000000`) ground across every post-hero section.
- Fixed first-sight background illustration dissolving cleanly into black at the bottom edge.
- Centered 5-poster showcase rail advancing gradually in 2-item increments across 100 entries.
- Muted grey header controls (`#8e929b`) and cobalt octopus emblem (`#1947a6`) that shift cleanly to crisp white (`#ffffff`) on hover.

## Colors

The palette commits to absolute black and white contrast accented exclusively by harbor cobalt tones drawn from the logo and night pier artwork.

### Primary
- **Cobalt Mark** (`#1947a6`): Brand octopus emblem resting fill and text selection highlight.
- **Cobalt Signal** (`#3b74e8`): Active bookmark state, carousel position meter fill, and modal rank label.

### Neutral
- **Void Black** (`#000000`): Global page background beneath the hero and footer.
- **Harbor Ink** (`#0a0c12`): Elevated surfaces such as news highlight cards, poster placeholders, and search result tiles.
- **Abyss Panel** (`#0e121b`): Subtle surface step for overlays and drawers.
- **Pure White** (`#ffffff`): Primary headings, poster titles, hover states, and focus rings.
- **Muted Chrome** (`#8e929b`): Resting header links, secondary metadata, and carousel arrows before hover.
- **Moonlight Tint** (`#d6e2ff`): Hero editorial description copy tuned for legibility over dark blue harbor water.

### Named Rules
**The White-On-Hover Chrome Rule.** Header links (`News`, `Popular`, `About`), utility icons, and the cobalt octopus mark rest muted or cobalt and shift to `#ffffff` on hover and keyboard focus.

**The Pure Black Horizon Rule.** The fixed hero illustration is clipped strictly to the first viewport (`100vh`) and fades into `#000000` at its lower edge; every section below remains pure black.

## Typography

**Display Font:** Bricolage Grotesque (with sans-serif fallback)
**Body Font:** Manrope (with sans-serif fallback)
**Label/Mono Font:** JetBrains Mono (with monospace fallback)

**Character:** Editorial geometric warmth at hero scale paired with disciplined monospace catalog telemetry across navigation, rankings, and poster titles.

### Hierarchy
- **Display** (`800`, `clamp(3.25rem, 6.2vw, 5.4rem)`, `0.95` line-height, `-0.03em` tracking): Reserved for the `Octopalm 2` hero headline.
- **Headline** (`600`, `clamp(1.25rem, 2vw, 1.55rem)`, `1.3` line-height): Monospace section headings (`Select an Anime`, `News & Seasonal Watch`, `Popular`, `About Octopalm 2`).
- **Body** (`400`, `1rem`, `1.6` line-height): Synopses and colophon copy capped at `44ch`–`62ch` for comfortable reading on dark surfaces.
- **Label** (`500`, `0.8125rem`–`0.875rem`, `1.45` line-height): Header navigation, poster captions, search results, and tabular stats (`font-variant-numeric: tabular-nums`).

## Layout

Content sits inside a centered `1360px` maximum-width container with responsive horizontal padding (`clamp(20px, 4vw, 56px)`). The hero locks typography to the left open-water region (`max-width: 540px`) so the right-side harbor illustration remains clear. Below, the `Select an Anime` showcase uses a 3-column grid shell (`40px` left arrow, flexible `minmax(0, 1fr)` track viewport, `40px` right arrow) displaying 5 posters on desktop (`>=1121px`), 3 on tablet (`769px`–`1120px`), and 2 on mobile (`<=768px`), advancing by 2 items per step while staying centered inside the container.

## Elevation & Depth

Surfaces rely on tonal steps (`#000000` to `#0a0c12`) and crisp `1px` hairlines (`rgba(255, 255, 255, 0.1)` resting, `rgba(255, 255, 255, 0.28)` interactive) rather than drop shadows. Backdrop blur (`10px` on the fixed header, `4px` on modal scrims) is reserved strictly for floating layers.

## Shapes

Sharp rectangular geometry (`0px` radius on posters, hairline buttons, drawers, and modals) reinforces the archival gallery voice; only the subtle header bookmark counter badge uses `999px` pill rounding.

## Components

### Navigation
- Fixed `64px` top bar (`rgba(0, 0, 0, 0.88)` with `1px` bottom border). Left cluster holds the `30px` blue octopus logo (inverts to `#ffffff` on hover via CSS filter) and `News`, `Popular`, `About` links (`#8e929b` to `#ffffff` on hover). Right cluster holds Search and Bookmarks SVG buttons.

### Poster Card & Hover Overlay
- Rectangular `2:3` poster frame (`border: 1px solid rgba(255, 255, 255, 0.08)`). Resting state shows full-bleed poster art with a 2-line `JetBrains Mono` title below. Hover or `focus-within` dims the poster and fades in title, tabular score + vote count, season/year, 6-line synopsis excerpt, bottom-left bookmark toggle, and bottom-right `Details ->` cue.

### Buttons
- **Shape:** Sharp rectangular (`0px` radius).
- **Primary (`Explore Top 100` / `Refresh Sync` / modal actions):** Hairline `1px solid rgba(255, 255, 255, 0.34)` over dark ground, inverting to solid `#ffffff` fill with `#000000` text on hover.

### Drawers & Detail Modal
- Search drawer slides cleanly beneath the fixed header (`64px` top offset) and queries `/api/anime?q=`. Bookmarks drawer slides in from the right (`440px` max width). Clicking any anime opens a centered `860px` detail modal displaying full synopsis, metadata, genres/studios, bookmark toggle, and external link.

## Do's and Don'ts

### Do:
- **Do** preserve `font-variant-numeric: tabular-nums` on every rank, score, and member count.
- **Do** keep the 5-poster carousel centered inside `.carousel-viewport` and step by 2 without overflowing the layout.
- **Do** maintain >=4.5:1 contrast on all body and caption text over dark grounds.

### Don't:
- **Don't** place eyebrow/kicker labels above section headings.
- **Don't** let the fixed hero background bleed past the first viewport into the black content sections.
- **Don't** add glowing borders, gradient text, or rounded pill-heavy SaaS cards.
