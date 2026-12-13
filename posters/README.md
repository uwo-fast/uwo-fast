# Recruiting posters

One-page US-letter posters for FAST projects, built to PDF by `just posters`
(`just posters-preview` also writes PNGs to `artifacts/posters/png`).

Each `posters/<slug>.md` is one poster: the YAML front matter fills the layout in
`templates/poster.tex`, and the Markdown body becomes "The project" paragraph.
Copy `allears.md` to start a new one.

## Rules

- **Real images only.** A photo of the actual hardware, a CAD render from the
  project's repo, or a composite of those. No generated product shots or
  people. Put files in `posters/images/` and name them as `hero.image`.
- **Credit what the licence asks for.** A CC BY or CC BY-SA photo needs
  `hero.credit` (author, licence, source), which prints under the image. A
  photo of a recognisable person needs that person's OK first.
- **No image yet?** Leave `hero.image` out and write `hero.placeholder` as a
  brief for the photo. It prints as a marked box. A poster with a placeholder
  cannot be set to `status: approved`.
- **Facts carry a source.** Anything about funding, partners or results goes in
  `sources` in the front matter, so the next editor can check it.
- **Print the address, too.** `apply.url` becomes the QR code and is printed
  under it for phones that will not scan.

## Multi-photo hero (optional)

Add `layout` and `panels` under `hero` to split the hero band into several
photos. Each panel takes the same `image` / `credit` / `placeholder` keys.

| `layout` | Panels | Shape |
|---|---|---|
| `diagonal` | 2 | One slanted cut |
| `diagonal3` | 3 | Two parallel slanted cuts, wide middle panel |
| `mosaic` | 3 | One large photo, two stacked on the right |

Without `layout` the single `hero.image` is used, so deleting `layout` and
`panels` returns a poster to its single photo. Keep `hero.image` filled in as
that fallback.

## Concept renderings

Projects without hardware yet get a concept image, built from a script rather
than generated: `posters/concepts/<slug>.py` models the machine in Blender from
simple bevelled parts, and `concepts/studio.py` supplies the shared look (dark
backdrop, Western-purple glow, purple rim lights, palette, camera). Each image is
captioned "Concept rendering" on the poster.

There is one script each for SPROUT, SUBLIME, BLOOM, QUACK, HaloAir and Magic
Water. `just concepts sublime` (or several names) re-renders
`posters/images/<slug>-concept.png`. It needs Blender 4.3 and takes 5-10 minutes
per image on CPU; CI uses the committed PNGs and does not run Blender.

Every image shares the studio: the shared palette (#100B18, #241338,
Western Purple #4F2683, #9676BE, #D7D3DF), a three-quarter view through an 85 mm
lens, and the product kept mostly in shadow with one functional feature lit.
Change the look in `studio.py`, not per project, so the set stays consistent.

## Image sources

Every committed photo, where it came from, and what the poster credits.
Each one is resized or cropped for its panel. Check a new photo's file page
for the real photographer: an uploader's "own work" tag is not always right.

| File | Author | Licence | Source |
| --- | --- | --- | --- |
| `bloom-hero.jpg` | Shreevaishnavi96 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Pleurotus_mushroom.jpg> |
| `bloom-substrate.jpg` | Livehealthy | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Coffee_substrate_bags.jpg> |
| `haloair-seminar-room.jpg` | RyuMinjoo | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Seminar_room_at_University_of_Kent.jpg> |
| `join-fast-chips.jpg` | Nathan Shaiyen / Michigan Tech | CC BY | <https://www.appropedia.org/File:Chips2forrecycling.jpg>, from The Conversation |
| `join-fast-hero.jpg` | Max Qian | CC BY-SA 4.0 | <https://www.appropedia.org/File:Tunnel-front-angled.jpg> |
| `join-fast-pv.jpg` | J.M. Pearce | CC BY-SA 4.0 | <https://www.appropedia.org/File:Outsiderack.png> |
| `magic-water-chlorine-test.jpg` | JonnyTwoDogs | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Free_chlorine_testing.jpg> |
| `quack-hero.jpg` | Fernando Losada Rodríguez | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Lemna_minor.006_-_Ruta_do_Perdouro_(Burela).jpg> |
| `quack-photobioreactor.jpg` | Laura Danier | CC BY-SA 4.0 | <https://www.appropedia.org/File:Photobioreactor_2_set_up.png> |
| `sprout-berries.jpg` | Kathryn Hollinrake / Weston Family Foundation | CC BY-SA 4.0 | <https://www.appropedia.org/File:Flowering_berries.jpg>, uploaded by J.M. Pearce |
| `sprout-hero.jpg` | EmilyBP | CC BY-SA 4.0 | <https://www.appropedia.org/File:Vertical_Hydroponic_Farm_with_LED_Lighting.jpg> |
| `sublime-hero.jpg` | Matylda Sęk | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Benchtop_freeze-drier.jpg> |
| `sublime-iss-vial.jpg` | NASA | Public domain | <https://commons.wikimedia.org/wiki/File:Iss065e094345.jpg> |

The `*-concept.png` files are rendered from `posters/concepts/` and carry no
third-party rights.

## Photos held out of this repo

Two posters have printed versions that use photos not committed here, so the
repo builds them with placeholders (ALLEars) or other photos (Join FAST):

- **ALLEars:** two stills from Western Health Sciences' video "Western
  University using AI and 3D printing to develop custom earmolds for children"
  (<https://youtu.be/1YooQhXrUeM>), at 54 s and 107 s. © Western University;
  needs Western Communications' permission before it is published.
- **Join FAST:** the FAST group photo of November 2026, by Christopher
  Kindratsky, who shared it with the group to use freely. It shows about 22
  identifiable people; it needs the group's agreement before it is published.

Once cleared, add the file to `posters/images/` and point the poster's panel
at it.

## Checks the build makes

- The poster fits on one page. The layout flows, so text that does not fit
  pushes onto a second page and the build fails instead of printing it.
- Every character is in the font (shared with the lab signs).
- A named image exists, and an approved poster has no placeholder.

## Before an approved print

- Confirm the Western purple (`accent` in `templates/poster.tex`, `#4F2683`)
  and any use of the Western name against the Western Brand Standards Guide.
- Scan the printed QR code with a phone.

The typeface is IBM Plex Sans, vendored in `branding/fonts/ibm-plex` under the
SIL Open Font License, so the PDF looks the same on every machine and in CI.
