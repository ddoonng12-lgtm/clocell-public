import pefile, struct, io, subprocess, sys
from PIL import Image
SVG='/home/claude/clocell_icon.svg'
def render(sz):
    subprocess.run(['rsvg-convert','-w',str(sz),'-h',str(sz),SVG,'-o','/tmp/ic.png'],check=True)
    return Image.open('/tmp/ic.png').convert('RGBA')
def dib(im):
    w,h=im.size
    hdr=struct.pack('<IiiHHIIiiII',40,w,h*2,1,32,0,0,0,0,0,0)
    px=im.load(); xor=bytearray()
    for y in range(h-1,-1,-1):
        for x in range(w):
            r,g,b,a=px[x,y]; xor+=bytes((b,g,r,a))
    rowb=((w+31)//32)*4; andm=bytearray(rowb*h)
    for yy,y in enumerate(range(h-1,-1,-1)):
        for x in range(w):
            if px[x,y][3]==0: andm[yy*rowb+x//8]|=0x80>>(x%8)
    return hdr+bytes(xor)+bytes(andm)
def patch(path,out,ids):
    pe=pefile.PE(path); data=bytearray(open(path,'rb').read())
    for t in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if t.id!=3: continue
        for e in t.directory.entries:
            if e.id not in ids: continue
            d=e.directory.entries[0].data.struct; off=pe.get_offset_from_rva(d.OffsetToData); ln=d.Size
            old=bytes(data[off:off+ln])
            if old[:8]==b'\x89PNG\r\n\x1a\n':
                w=struct.unpack('>I',old[16:20])[0]; im=render(w)
                for colors in (None,256,128,64,32):
                    q=im if colors is None else im.quantize(colors=colors,method=Image.FASTOCTREE)
                    b=io.BytesIO(); q.save(b,'PNG',optimize=True); nb=b.getvalue()
                    if len(nb)<=ln: break
                assert len(nb)<=ln, (e.id,len(nb),ln)
                nb=nb+b'\0'*(ln-len(nb))
            else:
                w=struct.unpack('<i',old[4:8])[0]; nb=dib(render(w)); assert len(nb)==ln,(e.id,len(nb),ln)
            data[off:off+ln]=nb; print('icon',e.id,'ok',ln)
    open(out,'wb').write(data)
patch(sys.argv[1],sys.argv[2],set(range(1,17)))
