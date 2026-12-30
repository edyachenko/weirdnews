"""Thumbnail B: shared sunburst tool + 24 px of room around the cutout, so the white outline is not cut flat at the hair."""
import sys,json; sys.path.insert(0,'2_пайплайн/pipeline')
import thumb_sunburst as t
from PIL import Image
o=t.make_cutout
def mk(f,c):
    k=o(f,c); k=k.crop(k.getchannel("A").getbbox()); n=Image.new("RGBA",(k.width+24,k.height+24),(0,0,0,0)); n.paste(k,(24,24)); n.putpixel((0,0),(0,0,0,1)); return n
t.make_cutout=mk
sys.argv=['x','--spec','1_робочі/episodes/2025-12-trump-month/thumbs/spec_b.json']; t.main()
