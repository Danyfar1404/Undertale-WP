"""Adapt the original console-border screenshots to Lumia sidebars only."""
from pathlib import Path
import urllib.request
import concurrent.futures
from PIL import Image
root=Path(__file__).resolve().parents[1]
cache=root.parent/'tools/borders'
out=root/'windowsphone81/assets/borders'
out.mkdir(parents=True,exist_ok=True)
sources={'ruins':['Ruins'],'snowdin':['Snowdin'],'waterfall':['Waterfall'],
    'hotland':['Hotland'],'castle':['New_Home','Castle'],'truelab':['True_Lab']}
def prepare(item):
    name,choices=item
    path=cache/(name+'.png')
    url=None
    if not path.exists():
        errors=[]
        for choice in choices:
            url='https://undertale.wiki/images/Border_screenshot_'+choice+'.png'
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'UndertaleWPPrivatePort/0.2'})
                path.write_bytes(urllib.request.urlopen(req,timeout=30).read())
                break
            except Exception as error: errors.append(str(error))
        else: raise RuntimeError(name+': '+str(errors))
    im=Image.open(path).convert('RGBA')
    width,height=im.size
    assert width/height>1.7 and width>=800
    # Console screenshots place a 4:3 game in the centre. Keep only the
    # surrounding art, then centre-crop each side to the Lumia's 80:480 bars.
    side=(width-height*4/3)/2
    crop_width=height/6
    assert side>=crop_width
    inset=(side-crop_width)/2
    left=im.crop((round(inset),0,round(inset+crop_width),height)).resize((80,480),Image.Resampling.LANCZOS)
    right=im.crop((round(width-inset-crop_width),0,round(width-inset),height)).resize((80,480),Image.Resampling.LANCZOS)
    result=Image.new('RGBA',(160,480));result.paste(left,(0,0));result.paste(right,(80,0))
    result.save(out/(name+'.png'))
    return name,im.size,url
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for result in pool.map(prepare,sources.items()): print(result,flush=True)
(out/'SOURCES.txt').write_text('Original Undertale console border art: Temmie Chang / Undertale.\n'
    'Source screenshots: https://undertale.wiki/w/Border\n'
    'Cropped and resized only for this private Windows Phone port.\n'+
    '\n'.join('https://undertale.wiki/images/Border_screenshot_'+c[0]+'.png' for c in sources.values()))
