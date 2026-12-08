"""Render every supported outfit family directly from the packaged sprite layers."""
import sys,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
root=Path(sys.argv[1])
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
art=root/'art'
keys=['glasses','headphones','hat','cap','crown','scarf','bowtie']
def frame(name,items):
    base=(art if name.startswith(('work-','dance-')) else root/'frames')/f'{name}.png'
    im=Image.open(base).convert('RGBA')
    for key in items:
        im.alpha_composite(Image.open(art/f'layer-{key}-{name}.png').convert('RGBA'))
    return im
def stage(im,scale=2):
    bg=Image.new('RGBA',im.size,'#44494e');bg.alpha_composite(im)
    return bg.convert('RGB').resize((128*scale,128*scale),Image.Resampling.NEAREST)
def contact(title,names,items,path):
    w,h=6*152,((len(names)+5)//6)*156+30
    sheet=Image.new('RGB',(w,h),'#272c30');d=ImageDraw.Draw(sheet);d.text((12,9),title,fill='white')
    for i,n in enumerate(names):
        x=i%6*152+12;y=i//6*156+32
        sheet.paste(stage(frame(n,items),1),(x,y));d.text((x,y+130),n,fill='white')
    sheet.save(path)
for k in keys:
    contact(k+' - front, walk, run, jump, fall, flight, sleep, work, dance',
            ['idle0','blink2','walk0','walk1','walk2','walk3','walk4','walk5','walk6','run0','run1','run2','run3','run4','run5','run6','jump0','jump1','jump2','jump3','jump4','jump5','fall0','fall1','fall2','fall3','fly0','fly1','fly2','fly3','fly4','fly5','fly6','fly7','sleep0','sleep1','v29_carry6','v29_chew6','v29_sulk6','v29_stretch6','petlove0','work-12','dance-12','dance-30'],[k],out/(k+'.png'))
combo=['scarf','glasses','headphones','crown']
for family,names,duration in [('walk',[f'walk{i}' for i in range(7)],100),('run',[f'run{i}' for i in (0,1,2,4,5,6)],83),('jump',[f'jump{i}' for i in range(6)],100),('fly',[f'fly{i}' for i in range(8)],90),('dance',[f'dance-{i:02}' for i in range(48)],42),('work',[f'work-{i:02}' for i in range(36)],42)]:
    images=[stage(frame(n,combo)) for n in names]
    images[0].save(out/(family+'.gif'),save_all=True,append_images=images[1:],loop=0,duration=duration,disposal=2)
contact('Four accessories together',['idle0']+[f'walk{i}' for i in range(7)]+[f'run{i}' for i in range(7)]+['jump0','jump3','fall2','fly0','fly6','dance-12','work-12','v29_carry6','v29_stretch6'],combo,out/'combined.png')
