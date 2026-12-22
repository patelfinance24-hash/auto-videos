from PIL import Image,ImageDraw,ImageFont,ImageFilter,features
import random
print('raqm',features.check('raqm'))
f=lambda s:ImageFont.truetype('Baloo2.ttf',s)
def paper(lines,out):
    im=Image.new('RGB',(600,780),(214,188,138)); d=ImageDraw.Draw(im); r=random.Random(3)
    for _ in range(260): x,y=r.randint(0,600),r.randint(0,780); q=r.randint(4,60); c=r.randint(-14,8); d.ellipse((x,y,x+q,y+q),fill=(206+c,180+c,130+c))
    im=im.filter(ImageFilter.GaussianBlur(7)); d=ImageDraw.Draw(im); y=70
    for t,s,c in lines:
        w=d.textlength(t,font=f(s)); d.text(((600-w)/2,y),t,font=f(s),fill=c); y+=int(s*1.35)
    im.save(out)
k=(48,22,12);R=(130,14,14)
paper([('रात को',120,k),('सीढ़ियाँ',150,k),('गिनना!',150,R),('— दादी',80,k)],'note1.png')
paper([('उल्टी गिनती!',100,R),('१३ १२ ११',105,k),('१० ९ ८ ७',105,k),('६ ५ ४',105,k),('३ २ १',120,R)],'note2.png')
