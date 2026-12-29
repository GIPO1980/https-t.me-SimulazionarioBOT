# Character graphic harmonization — shared style contract

## Common visual language

All eight SIMULazionario characters belong to one coherent **stylized, expressive editorial-cartoon universe**. The common treatment is a target for newly generated assets and compositing; it is not permission to redraw or overwrite approved masters.

- Cartoon/caricature, not photorealistic.
- Readable silhouette and facial expression at small video sizes.
- Consistent clean contour treatment and controlled line weight.
- Cohesive saturated-but-balanced palette; use highlights and shadows with the same editorial-cartoon logic.
- Facial exaggeration is allowed only within the character's approved identity and proportions.
- Preserve each character's distinct face, hairstyle, costume, palette, props and role.
- No face swapping, genericizing, automatic recoloring of masters, or silently replacing reference files.

## Character-specific identity locks

The exact master image and the identity description in `assets/animation/engine.py` are the source of truth for each character. A profile may later add calibrated mouth/eye anchors, masks, pivots, sprite scale and palette adaptation; those values must be measured and reviewed for that face, never guessed or shared as fixed coordinates.

## Fernan Dalio — first visual/Sync pilot

- The repository contains `assets/characters/FERNAN_DALIO/rayDalio.jpeg` only as a **provisional reference**, not the approved first-layout master. It shows hair on the crown and must not be used for a render or treated as canonical.
- The approved first layout with a completely bald crown and hair only at the sides is not currently archived in the character folder. Recover/upload that exact approved image before visual rendering.
- Central and upper scalp completely bald; abundant spiky/tousled hair only at the sides.
- Keep his approved sturdy body and pronounced belly; do not make him excessively obese.
- Maintain height compatibility with Elena and ErMao as recorded in his character bible.
- His nervous/anxious performance is an animation expression, not a change to the face design.
- Original approved `COMBO_ODDDIOO.mp3` remains the voice/audio reference; do not edit or replace it.
- Until the first-layout master is recovered, the Sync timeline/audio test may run, but image-to-video generation and camera-variant creation for Fernan are fail-closed.

## Harmonization workflow

1. Audit every canonical master path and record a SHA-256 digest before creating derivatives.
2. Create new working copies for masks, palette tests, mouth/eye overlays and storyboards; never overwrite masters.
3. Compare the eight references side-by-side for cartoon treatment, contour, lighting, saturation and scale. The audit script records file integrity and dimensions; it does not pretend to judge artistic similarity automatically.
4. Calibrate Fernan first, then test a visually different character before applying shared Sync.
5. Approve a derivative only after side-by-side visual review; keep the original and the derivative with versioned names.

## Status

The shared style contract and asset-integrity audit are implemented in this branch. No master image has been altered. Full visual harmonization is **not yet approved**: it requires generated derivative tests and human comparison of all eight references.
