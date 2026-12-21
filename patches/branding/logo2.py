import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
def text_path(fontfile,txt,x0,base,size,track=0):
    f=TTFont(fontfile); gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm
    s=size/upm; pen=SVGPathPen(gs, ntos=lambda v: str(int(round(v)))); x=x0
    for ch in txt:
        g=cmap[ord(ch)]; gs[g].draw(TransformPen(pen,(s,0,0,-s,x,base))); x+=gs[g].width*s+track
    return pen.getCommands(), x
def svg(fontfile,fill,size=160,base=152,track=0):
    d,xe=text_path(fontfile,'Clocell',215,base,size,track)
    s=('<svg xmlns="http://www.w3.org/2000/svg" width="85" height="20" viewBox="0 0 85 20">'
       '<rect x="0.5" y="1.5" width="17" height="17" rx="4" fill="#D97757"/>'
       '<path d="M12.6 6.3A5.2 5.2 0 1 0 12.6 13.7" fill="none" stroke="#F5F3EE" stroke-width="2.4" stroke-linecap="round"/>'
       '<rect x="11.2" y="8.4" width="3.2" height="3.2" rx="0.7" fill="#2B2A27"/>'
       f'<path transform="scale(.1)" fill="{fill}" d="{d}"/>')
    return s, xe
if __name__=='__main__':
    import subprocess
    from PIL import Image
    opts=[('newsreader','/tmp/ft/newsreader/package/files/newsreader-latin-500-normal.woff2',165,152,-3),
          ('cormorant','/tmp/ft/cormorant-garamond/package/files/cormorant-garamond-latin-600-normal.woff2',190,153,0),
          ('ebgaramond','/tmp/ft/eb-garamond/package/files/eb-garamond-latin-500-normal.woff2',172,152,-2),
          ('playfair','/tmp/ft/playfair-display/package/files/playfair-display-latin-500-normal.woff2',155,151,-2)]
    sheet=Image.new('RGBA',(520,130*len(opts)),'white')
    for i,(n,f,sz,b,t) in enumerate(opts):
        s,xe=svg(f,'#2B2A27',sz,b,t); open(f'/tmp/o_{n}.svg','w').write(s+'</svg>'); print(n,len(s),xe)
        subprocess.run(['rsvg-convert','-w','425',f'/tmp/o_{n}.svg','-o','/tmp/o.png']); im=Image.open('/tmp/o.png')
        sheet.paste(im,(0,i*130),im)
        subprocess.run(['rsvg-convert','-w','85',f'/tmp/o_{n}.svg','-o','/tmp/o1.png']); im=Image.open('/tmp/o1.png'); sheet.paste(im,(430,i*130+40),im)
    sheet.save('/home/claude/opts.png')
