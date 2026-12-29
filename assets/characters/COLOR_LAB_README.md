# Character color lab — first-pass review package

This tool prepares semantic masks and provisional clothing color proofs for the seven canonical SIMULazionario masters.

## Safety guarantees
- Source masters are read-only; outputs are written under build/character-color-review/.
- Only semantic garment labels (upper clothes, skirt, pants, dress) are recolored.
- Separate masks are saved for garments, skin, hair and accessories.
- The script asserts that every pixel outside the garment mask is byte-identical to the source.
- Colorways are proofs, not approved canonical outfits. Inspect mask edges and contact sheet before approval.

## Run
Python 3.11+: install pillow, numpy, torch and transformers, then run:
python tools/character_color_lab.py --input-root assets/characters --output-root build/character-color-review

The model mattmdjaga/segformer_b2_clothes is downloaded by Transformers on first run. Colab GPU is recommended. Output includes CONTACT_SHEET.jpg, manifest.json, untouched masters, masks and three provisional colorways (navy, burgundy, forest).

## Mask limitations
Semantic human-parsing models can confuse overlapping garments, skin, hair and props. Masks are first-pass proposals, not ground truth. Review every mask at 200–400% and manually correct spills before using a colorway in production. Never use image-to-image generation for these edits.

## Voice inventory
The repository currently contains audio files for GIPO, George Colombo and Stefan Inho only. The other four characters have written direction but no audio file in their character folders. This package does not synthesize or clone voices. Profiles must be based on listening to the three existing samples and remain pending approval; the remaining four need their intended samples supplied and associated.
