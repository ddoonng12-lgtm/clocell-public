from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import re
f=TTFont('/tmp/ft/package/files/source-serif-4-latin-500-normal.woff2')
gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm
def text_path(txt,x0,base,size):
    s=size/upm; pen=SVGPathPen(gs, ntos=lambda v: str(int(round(v))))
    x=x0
    for ch in txt:
        g=cmap[ord(ch)]; tp=TransformPen(pen,(s,0,0,-s,x,base)); gs[g].draw(tp); x+=gs[g].width*s
    return pen.getCommands(), x
def svg(fill):
    d,xe=text_path('Clocell',215,154,155)
    s=('<svg xmlns="http://www.w3.org/2000/svg" width="85" height="20" viewBox="0 0 85 20">'
       '<rect x="0.5" y="1.5" width="17" height="17" rx="4" fill="#D97757"/>'
       '<path d="M12.6 6.3A5.2 5.2 0 1 0 12.6 13.7" fill="none" stroke="#F5F3EE" stroke-width="2.4" stroke-linecap="round"/>'
       '<rect x="11.2" y="8.4" width="3.2" height="3.2" rx="0.7" fill="#2B2A27"/>'
       f'<path transform="scale(.1)" fill="{fill}" d="{d}"/>')
    print('text end x',xe,'len',len(s))
    pad=3034-len(s)-6; assert pad>=0
    return (s+' '*pad+'</svg>').encode()
open('logo_light_new.svg','wb').write(svg('#2B2A27'))
open('logo_dark_new.svg','wb').write(svg('#F5F3EE'))
