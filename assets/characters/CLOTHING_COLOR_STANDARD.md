# Clothing Color Standard — SIMULazionario

**Version:** 1.0
**Date:** 28 November 2026
**Status:** production rules; exact palettes are approved only after visual review.

## Goal
Create color variants of the seven canonical characters while preserving the original face, hair, body shape, pose, accessories, props, lighting and background. Color work is a garment-only edit, never a character redesign.

## Immutable source rules
1. Treat the current approved image in each character folder as read-only master.
2. Never overwrite, recolor in place, or use a recolored output as the new identity reference unless the user explicitly approves it as a new master.
3. Save every result as a separate variant with a version and color label.
4. Keep a direct side-by-side comparison against the exact source image.
5. If a garment boundary is uncertain, leave that region unchanged and flag it for review.

## Protected regions
Never recolor or regenerate:
- face, ears, skin, hands, neck and visible legs;
- eyes, eyebrows, eyelashes, lips, makeup and facial hair;
- scalp, hairstyle and individual hair strands;
- footwear, jewelry, glasses, watches and other accessories unless explicitly identified as garments;
- newspapers, documents, screens, logos, props, furniture and background;
- shadows/highlights that define facial identity or body shape.

## Garment segmentation and recoloring
- Build a separate mask for each garment panel, not one broad mask for the whole character.
- Refine edges around collars, cuffs, seams, folds, buttons, straps and overlaps.
- Preserve the original luminance, folds, texture, material response, shadows and highlights; apply color as a controlled hue/chroma transformation.
- Feather only a very small edge where needed to avoid halos; never blur garment boundaries into skin or background.
- Inspect masks at 200–400% before rendering.
- Keep an untouched source copy and a mask preview for every color variant.
- Do not use global tint, full-frame filters, generative face replacement or image-to-image regeneration for a simple clothing color change.

## Character-specific constraints
| Character | Canonical outfit/visual constraints | Color policy |
|---|---|---|
| GIPO | Steampunk inventor aesthetic; preserve the exact master silhouette, face and costume details | Derive garment palette from the approved master; do not recolor metallic props, sparks or skin |
| DONROPLI IVO | Preserve the approved master and its costume/identity; no costume redesign implied by this document | Garment-only masks; exact color options await review |
| ELENA ARUTTOB | Must remain blonde; preserve face, makeup, eyelashes and all approved feminine features | Garment-only masks; hair and skin are protected |
| ERMAO VONTRY | Canonical look includes flip-flops and swim briefs; sculpted/athletic physique; same height as Elena and Fernan | Recolor only the swimwear if requested; preserve footwear, body and face |
| FERNAN DALIO | Preserve the selected first-layout face; fully bald central/top scalp; abundant spiky hair only at the sides; normal/robust build with pronounced belly, not excessively obese; same height as Elena and ErMao | Garment-only masks; scalp, hair and body proportions are protected |
| GEORGE COLOMBO | Iconic beige trench coat is mandatory, including workshop scenes; mechanic variant may add overalls/tools/grease while preserving the trench identity | Beige trench remains canonical; optional workshop garments can have separately approved colors |
| STEFAN INHO | Short beard and greying hair; shortest character | Hair, beard and body are protected; clothing palette awaits approval |

## Color approval workflow
1. Inspect the seven source masters and list the visible garments for each.
2. Extract each garment's existing dominant colors as a baseline; do not infer an intended palette from the character's market or personality.
3. Prepare a contact sheet with the unchanged master and a small set of garment-only alternatives. Label every alternative with its color name and hex value.
4. Check face/hair/skin pixel regions against the source; they must remain unchanged apart from unavoidable file encoding differences.
5. Inspect garment edges, folds, seams, accessories and background for color spill.
6. Approve one colorway per character before generating additional wardrobe variants.
7. Archive the source, masks, previews, approved outputs and a manifest recording source filename/hash, tool, parameters, date and approval status.

## Naming
- `<CHARACTER>_MASTER_ORIGINAL.ext`
- `<CHARACTER>_GARMENT_MASK_<ITEM>.png`
- `<CHARACTER>_COLOR_<GARMENT>_<COLOR>_v01.png`
- `<CHARACTER>_COLOR_CONTACT_SHEET_v01.png`
- `<CHARACTER>_COLOR_QA_v01.md`

## Quality checklist
- [ ] Face and expression unchanged
- [ ] Hair, beard and makeup unchanged
- [ ] Skin and body proportions unchanged
- [ ] Only intended garment pixels recolored
- [ ] No spill onto accessories, props, newspapers or background
- [ ] Fabric folds, shadows and highlights preserved
- [ ] Resolution and crop match the source
- [ ] Master remains untouched
- [ ] Variant labelled and compared side by side
- [ ] User approval recorded

**Important:** this standard does not assign new exact garment colors. Where a color is not already canonically specified (the beige trench coat is), the existing master is the baseline and proposed alternatives must be visually reviewed before becoming canonical.
