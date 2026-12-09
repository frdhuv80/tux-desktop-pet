"""Prepare fitted wardrobe layers from licensed PNGs, preserving base sprites."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
ROOT=Path(__file__).resolve().parent
ART=ROOT/'art'
S=4
def load(name):
    im=Image.open(ART/(name+'.png')).convert('RGBA')
    return im.crop(im.getbbox())
def fit(im,w,h):return im.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS)
def place(dst,im,x,y,w,h):dst.alpha_composite(fit(im,w,h),(round(x*S),round(y*S)))
def layer():return Image.new('RGBA',(128*S,128*S))
def save(name,im):
    # Lower the already fitted clothes on the original 128 px sprite.
    offset = {'glasses':2,'headphones':3,'hat':3,'cap':3,'crown':3,'scarf':3,'bowtie':3}[name]
    shifted=layer()
    shifted.alpha_composite(im,(0,offset*S))
    shifted.save(ART/('worn-'+name+'.png'),optimize=True)
im=load('glasses');p=im.load()
for y in range(im.height):
    for x in range(im.width):
        r,g,b,a=p[x,y]
        blue=max(0,min(1,(g-r-8)/45))*max(0,min(1,(b-r-8)/45))
        p[x,y]=(r,g,b,round(a*(1-.85*blue)))
out=layer();place(out,im,45,31,29,12.5);save('glasses',out)
# Separate headband and ear cups. Keep the cups outside the eyes.
im=load('headphones');w,h=im.size
out=layer()
place(out,im.crop((0,0,w,round(h*.60))),39,10,46,23)
place(out,im.crop((0,round(h*.60),round(w*.45),h)),38,30,11,17)
place(out,im.crop((round(w*.55),round(h*.60),w,h)),77,30,11,17)
save('headphones',out)
for name,box in [('hat',(43,0,38,28)),('cap',(40,10,39,21)),('crown',(44,1,35,25))]:
    out=layer();place(out,load(name),*box);save(name,out)
im=load('scarf');w,h=im.size
out=layer()
band=im.crop((round(w*.24),round(h*.48),w,round(h*.78)))
tail=im.crop((0,round(h*.66),round(w*.62),h)).rotate(88,expand=True,resample=Image.Resampling.BICUBIC)
tail=tail.crop(tail.getbbox())
place(out,tail,68,56,10,23)
front=layer();place(front,band,45,50,36,15)
mask=Image.new('L',front.size);d=ImageDraw.Draw(mask)
points=[(46,50),(50,52),(56,54),(62,55),(68,55),(74,53),(78,50),(80,52),(80,58),(76,61),(70,63),(63,64),(56,63),(50,61),(46,58)]
d.polygon([(x*S,y*S) for x,y in points],fill=255)
front.putalpha(ImageChops.multiply(front.getchannel('A'),mask));out.alpha_composite(front)
pet=Image.open(ROOT/'frames/idle0.png').convert('RGBA').resize(out.size,Image.Resampling.LANCZOS)
a=out.getchannel('A');ap=a.load();pp=pet.load()
for y in range(36*S,57*S):
    for x in range(45*S,74*S):
        r,g,b,pa=pp[x,y]
        if r>g*.95 and g>b*1.5 and r>120 and pa>100:ap[x,y]=0
out.putalpha(a);save('scarf',out)
im=load('bowtie');im=im.crop((0,0,im.width,round(im.height*.62)))
out=layer();place(out,im,51,53,23,11);save('bowtie',out)
