import os, struct, shutil, sys, glob
app=sys.argv[1]; src=os.path.dirname(os.path.abspath(__file__))
exe=os.path.join(app,'editors.exe'); orig=exe+'.orig'
if not os.path.exists(orig): shutil.copy2(exe,orig)
d=bytearray(open(orig,'rb').read())
def put_svg(off,name):
    b=open(os.path.join(src,name),'rb').read(); assert len(b)==3034 and d[off:off+4]==b'<svg'
    d[off:off+3034]=b
put_svg(860474,'logo_light_new.svg'); put_svg(879553,'logo_dark_new.svg')
for f in glob.glob(os.path.join(src,'new_p*.png')):
    k=os.path.basename(f)[4:-4]; off=int(k.split('_')[0][1:]); oldlen=int(k.split('_')[2])
    assert d[off:off+8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>I',d[off-4:off])[0]==oldlen
    b=open(f,'rb').read(); assert len(b)<=oldlen
    d[off-4:off]=struct.pack('>I',len(b)); d[off:off+oldlen]=b+b'\0'*(oldlen-len(b))
open(exe,'wb').write(d); print('patched',len(d))
