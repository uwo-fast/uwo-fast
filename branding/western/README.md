<!-- Last checked against brand.westernu.ca: 2026-12-13 -->

# Western University brand

Western's colours, typefaces and graphic rules, copied from Western's brand site
so FAST's posters, lab signs and website use the same values. Recheck the
sources when you change anything here, and update the date above.

Sources:

- Colours: <https://brand.westernu.ca/visual-identity/colours.html>
- Typography: <https://brand.westernu.ca/visual-identity/typography.html>
- Graphics: <https://brand.westernu.ca/visual-identity/graphics.html>
- Brand Standards Guide (PDF): <https://brand.westernu.ca/assets/western-brand-standards-guide.pdf>

The same values in machine-readable form:

| File | For |
| --- | --- |
| `western.css` | CSS custom properties, e.g. `var(--western-purple)`. |
| `western-tokens.json` | Every colour with all its values, for scripts and other tools. |
| `western-colors.sty` | LaTeX `xcolor` definitions, e.g. `\color{WesternPurple}`. |

## Colours

| Name | Group | Hex | RGB | CMYK | PMS |
| --- | --- | --- | --- | --- | --- |
| Western Purple | Primary | `#4F2683` | 79, 38, 131 | 82, 100, 0, 12 | 268 C |
| White | Primary | `#FFFFFF` | 255, 255, 255 | 0, 0, 0, 0 | — |
| Orchid | Secondary | `#8F55E0` | 154, 100, 246 (see note) | — (spot only) | 265 C |
| Deep Focus | Secondary | `#201436` | 32, 20, 54 | 85, 90, 45, 60 | 275 C |
| Black | Secondary | `#000000` | 0, 0, 0 | 0, 0, 0, 100 | Black 6 C |
| Grey | Secondary | `#818284` | 129, 130, 132 | 0, 0, 0, 60 | Cool Gray 6 C |
| Sky | Accent | `#7DEAFB` | 125, 234, 250 (see note) | 40, 0, 0, 0 | — |
| Spring | Accent | `#B9F876` | 185, 248, 118 | 40, 0, 80, 0 | — |
| Vivid | Accent | `#FCF05E` | 252, 240, 94 | 5, 0, 75, 0 | — |
| Tiger | Accent | `#F0A757` | 240, 167, 87 | 0, 20, 80, 0 | — |

**Two of Western's values disagree.** Orchid's listed RGB (154, 100, 246) is
`#9A64F6`, not its listed hex `#8F55E0` (143, 85, 224). Sky's hex is 125, 234, 251,
one off from its listed RGB. The files here use the hex values, which is what
Western's own site and the FAST website use.

Western's rules:

- Purple is always the primary colour. Purple and white are used freely, in
  backgrounds, headlines, illustrations and text containers.
- Orchid and Deep Focus add depth (headers, text containers, a filter over a
  photo) and must not be the only purples on a page.
- Grey can be a background, and can be lightened with transparency. Black is for
  text only, never a background.
- Accents (Sky, Spring, Vivid, Tiger) are for small details only, such as an
  underline or an arrow, and must not dominate.
- Print: Western Purple is ideally a PMS 268 C spot colour, with CMYK allowed when
  there is no spot. Orchid must be printed as a spot colour, never CMYK.
- Every colour pairing must meet WCAG contrast (Western links the WebAIM checker:
  <https://webaim.org/resources/contrastchecker/>). Western lists no approved pairings.

## Typefaces

| Role | Western's typeface | Its fallback |
| --- | --- | --- |
| Body copy | Benton Sans Book | Tahoma Regular |
| Headers, sub-heads, callouts | Benton Sans Bold (never whole paragraphs) | Tahoma Regular |
| Pull quotes and emphasis only | Tiempos Headline Regular | Georgia Regular |

Benton Sans and Tiempos Headline are commercial fonts, and Western's pages don't
say how to get them. Tahoma and Georgia are Microsoft fonts. None of them can be
committed to a public repository.

**FAST's choice:** the posters use IBM Plex Sans
(`branding/fonts/ibm-plex/`, SIL Open Font License). It is open, committed here so
local and CI builds match, and close in style to Benton Sans. Decided 2026-12-13.

## Graphics

Western's two graphic elements are the Impact Circles (concentric white rings
behind a photo's subject) and the Impact Waves (white waveform lines that flow off
the edge). Western says they are to be used "sparingly" and "only with the support
of a professional graphic designer", by contacting brand@uwo.ca. No files are offered
for download. FAST does not use them.
