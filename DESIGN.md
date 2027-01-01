---
name: StatDash
description: A survey-map-key workspace for checking one tabular file before trusting what it says.
colors:
  band: "#a3104a"
  band-ink: "#ffffff"
  band-ink-2: "#f7d9e5"
  accent: "#a3104a"
  accent-ink: "#ffffff"
  select: "#f6e4ec"
  ground: "#f7f9fa"
  surface: "#ffffff"
  surface-2: "#f1f4f6"
  ink: "#1b2228"
  ink-2: "#4c5862"
  ink-3: "#66727c"
  rule: "#d5dde4"
  rule-strong: "#9fb3c4"
  grid: "#e4edf5"
  ref: "#3d5468"
  t-numeric: "#1a63a3"
  t-categorical: "#2a7340"
  t-datetime: "#96501c"
  t-text: "#1b2228"
  t-mixed: "#7a4fa0"
  t-excluded: "#66727c"
  warn: "#6f5a00"
  warn-bar: "#c9a400"
  warn-soft: "#fbf4cf"
  crit: "#b3261e"
  crit-soft: "#fbe9e7"
  info-soft: "#eaf2fa"
  pos-1: "#eceff2"
  pos-2: "#cfd6dd"
  pos-3: "#a3afba"
  pos-4: "#5a6a77"
  pos-5: "#36444f"
  neg-1: "#f8e8ee"
  neg-2: "#efc5d4"
  neg-3: "#dc8fab"
  neg-4: "#c04d78"
  neg-5: "#8e0f40"
typography:
  display:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.01em"
  figure:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "30px"
    fontWeight: 500
    lineHeight: 1.15
    fontFeature: "tnum"
  title:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.2
  body:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  body-sm:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
  meta:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.3
  column-head:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.02em"
  label:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.08em"
  grid-ref:
    fontFamily: "Barlow Semi Condensed, Barlow, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.06em"
    fontFeature: "tnum"
rounded:
  sm: "2px"
spacing:
  cell-y: "8px"
  cell-x: "12px"
  panel: "14px"
  section: "28px"
  column-gap: "36px"
  gutter: "32px"
  band-h: "52px"
  rail-w: "216px"
  key-w: "256px"
components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "0 14px"
    height: "36px"
  button-hover:
    backgroundColor: "{colors.surface-2}"
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    rounded: "{rounded.sm}"
    padding: "0 14px"
    height: "36px"
  button-band:
    backgroundColor: "{colors.band}"
    textColor: "{colors.band-ink}"
    rounded: "{rounded.sm}"
    padding: "0 14px"
    height: "32px"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0 10px"
    height: "36px"
  segmented-active:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    padding: "0 14px"
    height: "34px"
  rail-item:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    padding: "0 16px 0 20px"
    height: "38px"
  rail-item-active:
    backgroundColor: "{colors.select}"
    textColor: "{colors.ink}"
  band:
    backgroundColor: "{colors.band}"
    textColor: "{colors.band-ink}"
    padding: "0 18px 0 20px"
    height: "52px"
  figure-strip:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    rounded: "{rounded.sm}"
    padding: "12px 16px 13px"
  table-head:
    backgroundColor: "{colors.surface-2}"
    textColor: "{colors.ink}"
    typography: "{typography.column-head}"
    padding: "8px 12px"
  table-grid-ref:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ref}"
    typography: "{typography.grid-ref}"
    padding: "3px 12px"
    height: "24px"
  notice-info:
    backgroundColor: "{colors.info-soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "11px 14px"
  notice-warning:
    backgroundColor: "{colors.warn-soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "11px 14px"
  status-review:
    backgroundColor: "{colors.warn-soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "2px 8px"
---

# Design System: StatDash

## Overview

**Creative North Star: "The Survey Map Key"**

The dataset is read like a survey sheet. A magenta sheet-title band runs across the top of every screen and says which file is open, how big it is, and how long the session lasts. Below it the work sits on map-white ground in near-black ink. Each semantic column type has one map-symbol colour, and that colour marks the type everywhere it appears: in table headers, schema rows, chart bars, and the Key panel. The Key panel stays on the right on wide screens and states what was assumed (alpha, correlation method, missing-data strategy, normality sample limit, seed), the way a map legend states its projection.

The density is that of a working instrument, not a marketing page. Sections are separated by 1px rules rather than enclosed in cards. Figures are set in a semi-condensed face with tabular numerals so columns of numbers line up. Data tables carry lettered column references (A, B, C...) and numbered rows, with a guide line above naming the span in view. That grid-reference framing is the system's signature. Pale-blue grid ruling appears only behind plots, where it helps the reader judge a value.

The dark theme is a night-reading sheet. The ground turns to deep slate, the band to a deeper magenta, and the symbol colours are lifted for contrast but keep their meaning. Both themes are first-class. Every colour, typeface, and dimension an adopter would rebrand lives in the token block at the top of `frontend/src/styles.css`, so the system must stay expressible through those tokens.

**Key Characteristics:**
- One magenta product colour on the band, the primary action, selection, and focus.
- One symbol colour per semantic type, reserved for types only.
- Ruled sections; boxes only for the figure strip, table frames, and control groupings.
- Barlow for prose and controls, Barlow Semi Condensed for headings, figures, captions, and references, always with tabular figures for numbers.
- Square 2px corners, 1px rules, and no shadows on content.
- Grid-referenced tables with lettered columns, numbered rows, and a guide line.

## Colors

A survey-map palette: a magenta title band over map-white paper, near-black ink, and a small set of symbol colours that each mean exactly one thing. Dark-theme values for every token are defined twice in `styles.css` (under `prefers-color-scheme: dark` and `[data-theme="dark"]`) and must be changed together with the light value.

### Primary
- **Sheet-Title Magenta** (band): the full-width band at the top of every screen and the 3px rule on the report-sheet preview. It is the product colour and the first thing an adopter rebrands. In dark it deepens rather than brightens.
- **Action Magenta** (accent): the one primary button, the active segment of a segmented control, the active nav icon, focus outlines, the Q-Q reference line, the focused heatmap header, and histogram bar hover. In light it equals the band; in dark it lifts to a brighter pink so it reads against slate.
- **Selection Blush** (select): active rail row and text selection. It is a tint of the accent and never carries meaning on its own.

### Secondary: semantic-type symbols
- **Water Blue** (t-numeric): numeric columns, histogram bars, scatter and Q-Q points.
- **Woodland Green** (t-categorical): categorical and boolean columns and their frequency bars.
- **Contour Brown** (t-datetime): datetime columns.
- **Ink Outline** (t-text): identifier and free-text columns, drawn as a hollow square.
- **Survey Violet** (t-mixed): unsupported or mixed columns. Not named in the original world brief; the build added it and it is part of the system.
- **Struck Grey** (t-excluded): excluded columns, drawn as a hollow square with a diagonal strike, and the strike-through colour of excluded cells and names.

### Tertiary: state and the correlation ramp
- **Map Ochre** (warn, with warn-bar and warn-soft): warning text, the missing-value meter, the warning count badge in the rail, the warning notice and review status ground.
- **Survey Red** (crit, crit-soft): critical findings and the error banner.
- **Survey Blue Wash** (info-soft): the information notice ground.
- **Slate Ramp** (pos-1 to pos-5): positive correlation, one step per 0.2 of |r|.
- **Magenta Ramp** (neg-1 to neg-5): negative correlation, one step per 0.2 of |r|.

### Neutral
- **Map White** (ground): the page.
- **Sheet White** (surface): rail, Key panel, figure strip, table frames, inputs, and buttons.
- **Shaded Cell** (surface-2): table header rows, hover fills, disabled inputs, empty bar tracks.
- **Survey Ink** (ink), **Secondary Ink** (ink-2), **Faint Ink** (ink-3): body text, captions and descriptions, placeholders.
- **Hairline** (rule) and **Section Rule** (rule-strong): 1px dividers between rows and around boxes; the heavier rule opens each section, frames controls, and draws plot axes.
- **Plot Grid** (grid): grid ruling behind plots only.
- **Reference Slate** (ref): links, link buttons, info icons, and the grid-reference letters and row numbers on data tables. It is deliberately not a type colour, so a reference never reads as a numeric column.

### Named Rules
**The One Symbol Rule.** A semantic-type colour marks that type and nothing else. It never signals state, never fills a section, and never appears in the correlation ramp. Keep the six type colours distinct from each other, from warn and crit, and from both ramps.

**The Band Is the Brand Rule.** Magenta belongs to the band, the single primary action, selection, and focus. Do not spread it across data marks; the only data uses are hover and focus feedback and the Q-Q reference line.

**The Fixed Ramp Rule.** Correlation is always shown on the same ten-step diverging ramp, slate for positive and magenta for negative, in 0.2 steps of |r|. Never use a type colour, a continuous gradient, or a different ramp per screen.

## Typography

**Display Font:** Barlow Semi Condensed (with Barlow, system-ui, sans-serif)
**Body Font:** Barlow (with system-ui, sans-serif)

**Character:** Barlow is a grotesque drawn from road signs and plates, legible at small sizes. The semi-condensed cut fits more figures and longer column names into a narrow column, which gives the headings and numbers a cartographic legend tone. Both are self-hosted from `@fontsource` (Barlow 400, 500, 600; Barlow Semi Condensed 500, 600). No other weights are loaded, so do not specify any.

### Hierarchy
- **Display** (600, 34px, 1.1): the entry screen heading only.
- **Headline** (600, 28px, 1.1; 24px at 760px and below): each dashboard screen title.
- **Figure** (500, 30px, 1.15; 24px at 760px and below): headline figures in the figure strip. Related result sizes are 26px (normality statistic values) and 22px (distribution summary strip and normality result titles).
- **Title** (600, 17px, 1.2): section headings inside the work area.
- **Body** (400, 15px, 1.45): base text and controls. Descriptions and interpretations hold to 62-70ch.
- **Body small** (400, 14px): tables, lists, Key rows, notices.
- **Meta** (400, 13px): subtitles under section headings, notes under figures, the guide line, hints.
- **Column head** (600, 13px, 0.02em): table header cells.
- **Label** (600, 12px, 0.08em, uppercase): captions that name a legend, a figure, or a field group (Key, Assumed, Analysis, the figure labels, fieldset legends, and the band's sheet label).
- **Grid reference** (600, 12px, 0.06em, in reference blue): column letters and row numbers.

### Named Rules
**The Two Widths Rule.** The semi-condensed face carries headings, figures, captions, column heads, and references. Barlow carries sentences and controls. Never set running prose in the condensed cut.

**The Tabular Figures Rule.** Every number that can sit above or beside another number uses tabular numerals: tables, figure strips, Key values, meters, result values, the heatmap, and the guide line.

**The Caption Rule.** The uppercase tracked label captions something it sits on, such as a legend, a figure, or a field group. It is never a kicker or eyebrow above a page or section headline.

## Layout

The app is a three-column sheet under a sticky band (52px): a left navigation rail (216px), a centre work area, and the right Key panel (256px). Rail and Key are sticky below the band and scroll independently. The work area pads 26px top, 32px sides, and 56px bottom, and stacks sections with a 28px gap. Two-up grids inside it use a 28px row gap and a 36px column gap. Analysis screens weight the chart column at 1.65fr against a side column of at least 260px.

The entry and import-review screens use the same band with a single work column (the entry column is capped at 760px, padded 40px) and the Key on the right, which on the entry screen lists what will be checked before analysis.

Responsive behaviour:
- **1240px and below:** the Key leaves the right column and becomes a horizontal strip above the work area. On the entry screen it drops its check descriptions. Analysis grids collapse to one column.
- **900px and below:** two-up grids collapse; the four-figure strip becomes two-by-two; secondary band text hides.
- **760px and below:** the rail becomes an off-canvas drawer opened from a band toggle; the Key strip scrolls horizontally on one line; work padding drops to 20px by 16px; type steps down as noted above.
- **460px and below:** the session clock leaves the band; parsing options go to one column.

Table cells pad 8px by 12px. Key rows and list rows pad 7-10px vertically with a hairline below.

### Named Rules
**The Rail, Sheet, Key Rule.** Navigation on the left, work in the middle, assumptions on the right. On narrow screens the Key moves above the work but never disappears.

## Elevation & Depth

The system is flat. Depth comes from tone (ground, surface, shaded cell) and from 1px rules, never from shadows on content. The band is separated by colour alone. The only shadow in the build belongs to the mobile navigation drawer, which floats over the work area while open.

### Shadow Vocabulary
- **Drawer** (`box-shadow: 0 10px 30px rgb(0 0 0 / 0.18)`): the off-canvas rail at 760px and below, and nothing else.

### Named Rules
**The Flat Sheet Rule.** Nothing on the sheet casts a shadow. If a region needs separation, give it a rule or a tonal step.

## Shapes

Corners are square, rounded only 2px, on every button, input, box, badge, and frame. Borders are 1px solid hairlines or section rules. The file drop field uses a 1px dashed section rule at rest and turns solid on hover or after a file is chosen. Round shapes appear only as chart marks (scatter and Q-Q points). Type symbols are 9px squares: filled for numeric, categorical, datetime, and mixed; hollow for identifier and text; hollow with a diagonal strike for excluded.

### Named Rules
**The Ruled, Not Boxed Rule.** A section opens with a 1px section rule across its top and 14px of space, not with a card. Boxes are reserved for the figure strip, table frames, and control or message groupings: fieldsets, the file drop field, and notices.

**The Grid Behind Plots Rule.** Grid ruling (10% by 25% cells in plot-grid blue, with section-rule axes on the left and bottom) sits only behind histograms, scatterplots, and Q-Q plots. Never use it as a page or panel texture.

## Components

### Buttons
Standard web buttons, plain and exact.
- **Shape:** square, 2px corners, 36px tall, 14px side padding, weight 500.
- **Default:** sheet white with a section-rule border and ink text; on hover, shaded cell with a faint-ink border. Background and border transition in 0.15s ease-out.
- **Primary:** accent fill with accent ink. On hover the fill mixes 14% ink into the accent. Use one per view.
- **Band button:** transparent with a translucent white border on the band; on hover a 12% white wash and a solid band-ink border. New analysis is the only outlined button and sits after a divider, apart from the other band actions. Quiet band actions such as Export report drop the border.
- **Link button:** reference blue, weight 500, underline appears on hover.
- **Icon button:** 36px square.
- **Disabled:** 55% opacity and a not-allowed cursor.
- **Focus:** 2px accent outline at 2px offset everywhere; band-ink outline on the band.

### Segmented control
- **Style:** a single section-rule frame with internal dividers, 34px tall. The active segment fills with the accent. Used for binary method choices such as Pearson or Spearman.

### Inputs / Fields
- **Style:** native inputs and selects, 36px tall, 10px side padding, sheet white, section-rule border, 2px corners. Labels sit above in 13px secondary ink at weight 500. Checkboxes are native at 17px and take the accent through `accent-color`.
- **File selector:** the native file button is restyled as a default button.
- **Disabled:** shaded cell background, faint ink.

### Navigation
- **Rail:** sheet white with a hairline on its right. A 12px uppercase caption heads the list. Rows are 38px with a lucide icon in secondary ink; hover shades the row; the active row takes selection blush, weight 600, and an accent icon. A warning count appears as an ochre badge at the row's end. The API documentation link sits at the foot above a hairline.
- **Mobile:** the rail becomes a drawer of up to 280px (86vw at most) that slides in over 0.22s on `cubic-bezier(0.16, 1, 0.3, 1)` and carries the drawer shadow.

### Signature: The Band
The sheet-title band holds, in order: an optional nav toggle, the brand mark (a ruled square with one filled quadrant) and name, a caption-style sheet label after a translucent divider, the filename in 16px semi-condensed, rows by columns, the session countdown (bold when time is short), the theme toggle, quiet actions, and New analysis isolated after a divider.

### Signature: The Key Panel
A legend, not a card. A Key caption lists each type symbol with its name and column count. An Assumed caption lists alpha, correlation method, missing-data strategy, normality sample limit, and random seed. Rows are flex pairs with a hairline below and the value at weight 600. On the entry screen it lists the checks that will run and a session-lifetime note.

### Signature: Grid-Referenced Data Table
- **Guide line:** above the table, in 13px semi-condensed at weight 500: "Showing rows 1-N of T · columns A **first** - X **last**".
- **Reference row:** a 24px row of column letters in reference blue on sheet white, above the header row.
- **Header row:** shaded cell, column-head type, a type symbol before each name, and a section-rule bottom. Both rows stick while scrolling.
- **Row numbers:** reference blue, right-aligned, with a hairline to their right.
- **Excluded columns:** stay listed, in struck grey with a 1px strike-through, so the analyst can see what was set aside.
- **Frame:** hairline border, 2px corners, scrolls within 540px.
- Numeric tables right-align their values. Every chart is followed by an accessible data table in the same frame style with a caption.

### Figure strip
A boxed row of four headline figures separated by hairlines: a caption label, the figure in 30px semi-condensed, and an optional 13px note that turns ochre with a warning icon when it flags something. The distribution summary strip and the normality result values follow the same pattern at 22px and 26px.

### Notices
A boxed message with a 17px icon, a bold title, and secondary-ink detail. Info uses the blue wash with a reference-blue icon; warning uses the ochre wash with a 35% ochre border; the error banner uses the red wash with a 40% red border.

### Status and tags
- **Status:** 2px corners, 2px by 8px padding, 13px. Good and muted statuses are outlined in secondary ink; review uses the ochre wash.
- **Tag:** hairline outline, 12px at weight 600, secondary ink, used for counts such as "3 affected".
- **Void:** an outlined 11px uppercase struck-grey mark beside an excluded column name.

### Charts
Hand-built HTML and SVG. Histograms draw type-coloured bars with 1px gaps on the plot grid; scatter and Q-Q points are 6px dots at 80% opacity; the Q-Q reference line is a 1.5px dashed accent line. Meters and bar lists use a 10px track in shaded cell with a hairline. The correlation heatmap separates cells with 2px sheet-white gutters, prints r and n in each cell, and on hover dims cells outside the focused row and column to 32% opacity. The ramp legend sits beneath it.

## Do's and Don'ts

### Do:
- **Do** change a colour in all three token blocks at the top of `styles.css` (light, `prefers-color-scheme: dark`, `[data-theme="dark"]`) so the system preference and the toggle agree.
- **Do** mark every column with its type symbol wherever the column appears, using the 9px square in its type colour.
- **Do** put n, method, and assumptions beside the result they qualify, in meta type under the section heading or in the Key.
- **Do** open each new section with a 1px section rule and a semi-condensed 17px title, and space sections 28px apart.
- **Do** give every new data table the grid-reference treatment: guide line, lettered reference row, numbered rows.
- **Do** set numbers with tabular figures and right-align them in numeric tables.
- **Do** keep controls native and standard: 36px height, 2px corners, section-rule borders, accent focus outline.

### Don't:
- **Don't** use a type colour for state, emphasis, decoration, or the correlation ramp, and don't let a new type colour come near warn, crit, or the ramps.
- **Don't** wrap sections in cards or bordered panels; reserve boxes for the figure strip, table frames, fieldsets, the drop field, and notices.
- **Don't** add shadows to content; the drawer shadow belongs to the mobile drawer alone.
- **Don't** round containers or controls beyond 2px.
- **Don't** put grid ruling anywhere except behind a plot.
- **Don't** place an uppercase caption above a headline as a kicker or eyebrow; the caption style names a legend, figure, or field group.
- **Don't** load font weights other than those imported in `main.tsx`, or fetch fonts from a remote service.
- **Don't** hard-code colours in components; reach for a token so a rebrand reaches it.
