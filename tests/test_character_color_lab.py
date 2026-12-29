import unittest
import numpy as np
from PIL import Image
from tools.character_color_lab import recolor_garments, exclude_protected_regions

class CharacterColorLabTests(unittest.TestCase):
 def test_pixels_outside_garment_mask_are_identical(self):
  source=Image.new("RGB",(12,8),(120,80,40)); mask=Image.new("L",(12,8),0)
  for x in range(3,9):
   for y in range(2,6): mask.putpixel((x,y),255)
  result=recolor_garments(source,mask,0.62)
  a,b=np.asarray(source),np.asarray(result); m=np.asarray(mask)>0
  self.assertTrue(np.array_equal(a[~m],b[~m]))
  self.assertFalse(np.array_equal(a[m],b[m]))
 def test_protected_regions_are_removed_from_garment_mask(self):
  garment=Image.new("L",(6,6),255)
  skin=Image.new("L",(6,6),0); skin.putpixel((2,2),255)
  hair=Image.new("L",(6,6),0); hair.putpixel((3,3),255)
  result=np.asarray(exclude_protected_regions(garment,[skin,hair]))
  self.assertEqual(int(result[2,2]),0)
  self.assertEqual(int(result[3,3]),0)
  self.assertEqual(int(result[0,0]),255)
 def test_empty_mask_leaves_image_unchanged(self):
  source=Image.new("RGB",(7,5),(10,90,180)); mask=Image.new("L",source.size,0)
  result=recolor_garments(source,mask,0.98)
  self.assertTrue(np.array_equal(np.asarray(source),np.asarray(result)))

if __name__=="__main__": unittest.main()
