import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
p,x,y,w,h,s,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),sys.argv[7]
im=Image.open('work/pages/full/p-%02d.png'%p).convert('L').crop((x,y,x+w,y+h))
im=im.resize((int(w*s),int(h*s)),Image.BICUBIC)
im.save(out);print(out,im.size)
