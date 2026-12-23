"""sheet.py DIR [COLS] [OUT]: contact sheet of DIR/f*.png with frame numbers."""
import sys,glob,os
from PIL import Image,ImageDraw
d=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 4
fs=sorted(glob.glob(d+'/f*.png')); ims=[Image.open(f).convert('RGB') for f in fs]
w,h=ims[0].size; rows=-(-len(ims)//cols); S=Image.new('RGB',(cols*w,rows*h))
for i,(f,im) in enumerate(zip(fs,ims)):
    S.paste(im,(i%cols*w,i//cols*h)); ImageDraw.Draw(S).text((i%cols*w+2,i//cols*h+2),os.path.basename(f)[1:7].lstrip('0'),fill=(255,255,0))
o=sys.argv[3] if len(sys.argv)>3 else d+'/sheet.png'; S.save(o); print(o,S.size)
