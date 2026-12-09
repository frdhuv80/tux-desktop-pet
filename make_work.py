"""Render a typing loop with the original Tux sprite and separately articulated flippers."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import math
ROOT=Path(__file__).resolve().parent
S=4
N=36

def xy(points):return [(round(x*S),round(y*S)) for x,y in points]
def box(b):return tuple(round(x*S) for x in b)
def render(root=ROOT):
    dest=root/'art';dest.mkdir(exist_ok=True)
    base=Image.open(root/'frames/idle0.png').convert('RGBA').resize((128*S,128*S),Image.Resampling.LANCZOS)
    blink=Image.open(root/'frames/idle3.png').convert('RGBA').resize(base.size,Image.Resampling.LANCZOS)
    def wing(points):
        mask=Image.new('L',base.size);ImageDraw.Draw(mask).polygon(xy(points),fill=255)
        mask=mask.filter(ImageFilter.GaussianBlur(.55*S))
        part=Image.new('RGBA',base.size);part.paste(base,(0,0),mask);return part
    left=wing([(49,58),(50,64),(46,76),(45,84),(40,85),(38,80),(41,70)])
    right=wing([(77,58),(81,62),(87,73),(90,82),(89,87),(82,86),(79,77),(77,68)])
    for n in range(N):
        t=n/N*2*math.pi
        out=(blink if 16<=n<=18 else base).copy();d=ImageDraw.Draw(out)
        # Keyboard deck, behind the raised screen. A short strip stays visible.
        d.polygon(xy([(49,79),(79,79),(91,99),(36,99)]),fill='#4b5363',outline='#202633',width=S)
        for row in range(2):
            for col in range(7):
                x=48+col*4.2-row;y=81+row*3.2
                d.rounded_rectangle(box((x,y,x+3.1,y+1.8)),radius=S//2,fill='#141923')
        # Rotate original flipper pixels at the shoulders, alternating taps.
        l=math.sin(t*3)*(.82+.18*math.cos(t));r=math.sin(t*3+math.pi)*(.82+.18*math.sin(t))
        for part,angle,pivot in [(left,28+9*l,(49,60)),(right,-26-9*r,(78,60))]:
            moved=part.rotate(angle,Image.Resampling.BICUBIC,center=(pivot[0]*S,pivot[1]*S))
            out.alpha_composite(moved)
        # Screen back faces the viewer. It hides the lower body and keyboard edge.
        d=ImageDraw.Draw(out)
        d.rounded_rectangle(box((35,89,93,112)),radius=4*S,fill='#161d28')
        d.rounded_rectangle(box((36,88,92,109)),radius=3*S,fill='#5c687d',outline='#202633',width=S)
        for y in range(90*S,107*S):
            k=(y-90*S)/(17*S);v=round(107-40*k)
            d.line((38*S,y,90*S,y),fill=(v,v+10,v+23,255))
        d.line(xy([(39,90),(89,90)]),fill='#9faaba',width=S)
        d.rounded_rectangle(box((59,96,69,102)),radius=2*S,fill='#30394a')
        d.line(xy([(61,99),(64,97),(67,99)]),fill='#bbc8d8',width=S)
        d.rounded_rectangle(box((33,109,95,112)),radius=S,fill='#333c4c')
        d.line(xy([(36,110),(92,110)]),fill='#8893a3',width=S)
        out.resize((128,128),Image.Resampling.LANCZOS).save(dest/f'work-{n:02}.png',optimize=True)
if __name__=='__main__':render()
