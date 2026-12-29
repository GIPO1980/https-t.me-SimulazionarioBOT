#!/usr/bin/env python3
"""Non-destructive clothing segmentation and color proof for SIMULazionario."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

CHARACTERS = {
 "DONROPLI_IVO":["IMG_20261128_055355.jpg"],
 "ELENA_ARUTTOB":["elena.jpeg"],
 "ERMAO_VONTRY":["Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg"],
 "FERNAN_DALIO":["F.Dalio.jpeg"], "GEORGE_COLOMBO":["colomboG.jpeg"],
 "GIPO":["Gipo (steam).jpeg"], "STEFAN_INHO":["inho.jpeg"]}
GARMENT_LABELS={"Upper-clothes","Skirt","Pants","Dress"}
PROTECTED_GROUPS={
 "skin":{"Face","Left-arm","Right-arm","Left-leg","Right-leg"},
 "hair":{"Hair"},
 "accessories":{"Hat","Sunglasses","Belt","Left-shoe","Right-shoe","Bag","Scarf"}}
COLORWAYS={"NAVY":0.62,"BURGUNDY":0.98,"FOREST":0.36}
MODEL_ID="mattmdjaga/segformer_b2_clothes"
# Conservative manual protection zones, normalized to each source image.
# These cover the face/head/neck (and hands where relevant) because semantic
# parsing alone is not reliable enough for immutable identity regions.
MANUAL_PROTECTED_ELLIPSES={
 "DONROPLI_IVO":[(0.06,0.08,0.80,0.68),(0.34,0.55,0.68,0.79)],
 "ELENA_ARUTTOB":[(0.23,0.18,0.78,0.79),(0.37,0.70,0.65,0.88)],
 "FERNAN_DALIO":[(0.31,0.00,0.73,0.78),(0.28,0.56,0.46,0.98),(0.58,0.56,0.81,0.98)],
 "STEFAN_INHO":[(0.28,0.06,0.70,0.70),(0.34,0.58,0.66,0.76)],
}
# ErMao's approved outfit rule permits recoloring swimwear only.
MANUAL_GARMENT_POLYGONS={
 "ERMAO_VONTRY":[(0.34,0.50),(0.43,0.51),(0.53,0.50),(0.64,0.49),(0.63,0.60),(0.56,0.62),(0.44,0.61),(0.36,0.59)]
}
# The canonical trench coat must remain beige; GIPO's costume needs a manually
# annotated mask because the model's automatic garment coverage is too small.
NO_RECOLOR_REASONS={
 "GEORGE_COLOMBO":"Canonical beige trench coat is locked.",
 "GIPO":"Automatic garment mask is insufficient; manual costume annotation required."
}

def recolor_garments(image: Image.Image, garment_mask: Image.Image, hue: float) -> Image.Image:
 """Change hue only inside mask; preserve value/lightness and all outside pixels."""
 rgb=np.asarray(image.convert("RGB"),dtype=np.uint8)
 mask=np.asarray(garment_mask.convert("L"),dtype=np.uint8)>0
 hsv=np.asarray(image.convert("RGB").convert("HSV"),dtype=np.uint8).copy()
 hsv[...,0][mask]=int(round((hue%1.0)*255))%256
 sat=hsv[...,1].astype(np.float32)
 hsv[...,1][mask]=np.maximum(sat[mask],105).clip(0,255).astype(np.uint8)
 recolored=np.asarray(Image.fromarray(hsv,mode="HSV").convert("RGB"),dtype=np.uint8)
 result=rgb.copy(); result[mask]=recolored[mask]
 return Image.fromarray(result,mode="RGB")

def save_mask(seg, ids, path, size):
 mask=Image.fromarray(np.where(np.isin(seg,list(ids)),255,0).astype(np.uint8),mode="L")
 if mask.size!=size: mask=mask.resize(size,Image.Resampling.NEAREST)
 mask.save(path); return mask

def exclude_protected_regions(garment_mask: Image.Image, protected_masks: list[Image.Image]) -> Image.Image:
 """Remove every pixel classified or manually marked as protected."""
 garment=np.asarray(garment_mask.convert("L"))>0
 protected=np.zeros(garment.shape,dtype=bool)
 for item in protected_masks:
  protected |= np.asarray(item.convert("L"))>0
 return Image.fromarray(np.where(garment & ~protected,255,0).astype(np.uint8),mode="L")

def manual_protection_mask(character: str, size: tuple[int,int]) -> Image.Image:
 from PIL import ImageDraw
 w,h=size
 mask=Image.new("L",size,0); draw=ImageDraw.Draw(mask)
 for x1,y1,x2,y2 in MANUAL_PROTECTED_ELLIPSES.get(character,[]):
  draw.ellipse((round(x1*w),round(y1*h),round(x2*w),round(y2*h)),fill=255)
 return mask

def manual_garment_mask(character: str, size: tuple[int,int]) -> Image.Image | None:
 from PIL import ImageDraw
 points=MANUAL_GARMENT_POLYGONS.get(character)
 if not points: return None
 w,h=size; mask=Image.new("L",size,0); draw=ImageDraw.Draw(mask)
 draw.polygon([(round(x*w),round(y*h)) for x,y in points],fill=255)
 return mask

def build_contact_sheet(entries,path):
 tw,th,lh=360,270,34; cols=4; rows=(len(entries)+cols-1)//cols
 sheet=Image.new("RGB",(cols*tw,rows*(th+lh)),"#e7e7e7"); draw=ImageDraw.Draw(sheet)
 for i,(label,image) in enumerate(entries):
  thumb=image.convert("RGB").copy(); thumb.thumbnail((tw-12,th-12))
  x=(i%cols)*tw; y=(i//cols)*(th+lh)
  sheet.paste(thumb,(x+(tw-thumb.width)//2,y+(th-thumb.height)//2))
  draw.text((x+8,y+th+5),label[:54],fill="#111111")
 path.parent.mkdir(parents=True,exist_ok=True); sheet.save(path,quality=92)

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument("--input-root",default="assets/characters")
 parser.add_argument("--output-root",default="build/character-color-review")
 parser.add_argument("--model",default=MODEL_ID); args=parser.parse_args()
 import torch
 from transformers import AutoImageProcessor,SegformerForSemanticSegmentation
 input_root,output_root=Path(args.input_root),Path(args.output_root)
 processor=AutoImageProcessor.from_pretrained(args.model)
 model=SegformerForSemanticSegmentation.from_pretrained(args.model); model.eval()
 id2label={int(k):str(v) for k,v in model.config.id2label.items()}
 label2id={v:k for k,v in id2label.items()}
 required=GARMENT_LABELS|set().union(*PROTECTED_GROUPS.values())
 missing=required-set(label2id)
 if missing: raise RuntimeError(f"Segmentation model missing labels: {sorted(missing)}")
 manifest={"model":args.model,"warning":"First-pass masks require visual review; colorways are NOT approved.","characters":{}}
 sheet_entries=[]
 for character,candidates in CHARACTERS.items():
  source_path=next((input_root/character/n for n in candidates if (input_root/character/n).is_file()),None)
  if source_path is None: raise FileNotFoundError(f"Master not found for {character}: {candidates}")
  source=Image.open(source_path).convert("RGB"); width,height=source.size
  inputs=processor(images=source,return_tensors="pt")
  with torch.no_grad(): outputs=model(**inputs)
  seg=processor.post_process_semantic_segmentation(outputs,target_sizes=[(height,width)])[0].cpu().numpy()
  folder=output_root/character; masks_dir=folder/"masks"; variants_dir=folder/"color_proofs"
  masks_dir.mkdir(parents=True,exist_ok=True); variants_dir.mkdir(parents=True,exist_ok=True)
  garment_ids={label2id[name] for name in GARMENT_LABELS}
  raw_garment=save_mask(seg,garment_ids,masks_dir/"garments_raw_model.png",source.size)
  saved_masks=["garments_raw_model.png"]
  protected_masks=[]
  for group,labels in PROTECTED_GROUPS.items():
   protected_masks.append(save_mask(seg,{label2id[name] for name in labels},masks_dir/f"{group}.png",source.size))
   saved_masks.append(f"{group}.png")
  manual_protect=manual_protection_mask(character,source.size)
  manual_protect.save(masks_dir/"manual_protected.png")
  saved_masks.append("manual_protected.png")
  protected_masks.append(manual_protect)
  manual_clothes=manual_garment_mask(character,source.size)
  if manual_clothes is not None:
   raw_garment=manual_clothes
   raw_garment.save(masks_dir/"garments_manual.png")
   saved_masks.append("garments_manual.png")
  garment_mask=exclude_protected_regions(raw_garment,protected_masks)
  garment_mask.save(masks_dir/"garments.png")
  saved_masks.append("garments.png")
  mask_array=np.asarray(garment_mask)>0
  coverage=float(mask_array.mean())
  overlay=source.convert("RGBA")
  tint=Image.new("RGBA",source.size,(255,0,0,105))
  overlay=Image.composite(tint,overlay,garment_mask).convert("RGB")
  overlay.save(masks_dir/"mask_overlay.jpg",quality=92)
  saved_masks.append("mask_overlay.jpg")
  source.save(folder/"MASTER_UNTOUCHED.png"); sheet_entries.append((f"{character} / MASTER",source))
  sheet_entries.append((f"{character} / GARMENT MASK {coverage:.1%}",overlay))
  variant_names=[]
  reason=NO_RECOLOR_REASONS.get(character)
  if not reason and coverage >= 0.02:
   for name,hue in COLORWAYS.items():
    variant=recolor_garments(source,garment_mask,hue)
    out=variants_dir/f"{character}_{name}_PROOF.png"; variant.save(out)
    a=np.asarray(source); b=np.asarray(variant); m=np.asarray(garment_mask)>0
    if not np.array_equal(a[~m],b[~m]): raise AssertionError(f"Protected pixels changed: {character}/{name}")
    variant_names.append(str(out.relative_to(output_root)))
    sheet_entries.append((f"{character} / {name} PROOF",variant))
  elif not reason:
   reason="Garment mask below 2%; manual annotation required."
  manifest["characters"][character]={"source":str(source_path),"dimensions":[width,height],
   "masks":saved_masks,"garment_mask_coverage":round(coverage,5),"variants":variant_names,
   "protected_pixels_verified_unchanged":True,"processing_note":reason,
   "visual_review":"PENDING","approval":"NOT_APPROVED",
   "processing_status":"PROOF_GENERATED" if variant_names else "MANUAL_MASK_REQUIRED"}
 build_contact_sheet(sheet_entries,output_root/"CONTACT_SHEET.jpg")
 (output_root/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
 print(f"PASS: masks generated for {len(CHARACTERS)} characters; inspect manifest for manual-mask exceptions.")

if __name__=="__main__": main()
