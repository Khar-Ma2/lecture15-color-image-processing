"""Демонстрації до лекції 15. Потрібні Python 3 та Pillow.

Вхідне зображення генерується програмно; реальних вимірювань тут немає.
Запуск: python3 lecture15_demo.py
"""
from pathlib import Path
from random import Random
from io import BytesIO
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps


def mse(left, right):
    return sum((a-b)**2 for p,q in zip(left.getdata(),right.getdata())
               for a,b in zip(p,q))/(left.width*left.height*3)


def generate(folder=None):
    folder = folder or Path(__file__).with_name('Кольорові_зображення')
    folder.mkdir(exist_ok=True)
    base = Image.new('RGB', (240,160))
    pix = base.load()
    for y in range(base.height):
        for x in range(base.width):
            pix[x,y] = (40+x//2, 45+y//2, 75)
    draw = ImageDraw.Draw(base)
    draw.rectangle((28,30,106,126), fill=(220,45,35))
    draw.ellipse((125,30,210,126), fill=(35,190,85))
    draw.line((12,142,225,142), fill=(235,235,235), width=3)
    random = Random(15)
    noisy = Image.new('RGB',base.size)
    noisy.putdata([tuple(max(0,min(255,round(c+random.gauss(0,18)))) for c in p)
                   for p in base.getdata()])
    smooth = noisy.filter(ImageFilter.BoxBlur(1))
    # g = f - 0.2*Laplacian(f), using the same 4-neighbour operator per channel.
    sharp = smooth.filter(ImageFilter.Kernel((3,3),
        (0,-0.2,0,-0.2,1.8,-0.2,0,-0.2,0),scale=1))
    negative = ImageOps.invert(base)
    # A deliberately simple, non-perceptual pseudocolour map for demonstration.
    grey = ImageOps.grayscale(base)
    pseudo = Image.new('RGB',base.size)
    pseudo.putdata([(v,255-abs(2*v-255),255-v) for v in grey.getdata()])
    preview = Image.new('RGB',(780,420),'white')
    draw = ImageDraw.Draw(preview)
    font = ImageFont.truetype('DejaVuSans.ttf',16)
    images = [('Еталон',base),('Завада',noisy),('Усереднення 3×3',smooth),
              ('Підвищення різкості',sharp),('Негатив',negative),('Псевдокольори',pseudo)]
    for i,(label,img) in enumerate(images):
        x,y = 10+(i%3)*260, 10+(i//3)*210
        draw.text((x,y),label,font=font,fill='black')
        preview.paste(img,(x,y+30))
        img.save(folder/f'{i+1}.png')
    preview.save(folder/'Демонстрація_лекції_15.png')
    compression = []
    for fmt,kwargs in [('PNG',{}),('JPEG',{'quality':70,'subsampling':0})]:
        buffer=BytesIO();base.save(buffer,format=fmt,**kwargs)
        restored=Image.open(BytesIO(buffer.getvalue())).convert('RGB')
        compression.append({'format':fmt,'bytes':len(buffer.getvalue()),'mse':mse(base,restored)})
    result={'seed':15,'size':list(base.size),
            'mse_noisy':mse(base,noisy),'mse_smooth':mse(base,smooth),
            'mse_sharp':mse(base,sharp),'compression':compression}
    (folder/'Результати.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result


if __name__=='__main__':
    print(json.dumps(generate(),ensure_ascii=False,indent=2))
