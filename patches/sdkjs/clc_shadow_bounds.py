# 클로셀: 도형 그림자가 잘리는 문제 — 다시 그릴 범위 계산에 그림자 영역 포함
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: shadow bounds' in s: print('already'); sys.exit()
a='''		const graphicObjectBounds = this.graphicObject.bounds;
		const oUR = graphics.updatedRect;'''
assert s.count(a)==1
s=s.replace(a,'''		const graphicObjectBounds = (this.graphicObject.shdwSp && this.graphicObject.getBoundsByDrawing) ? this.graphicObject.getBoundsByDrawing() : this.graphicObject.bounds; // clc: shadow bounds
		const oUR = graphics.updatedRect;''')
b='''            var bounds = _t.graphicObject.bounds;


            var isRtl = this.worksheet.getRightToLeft();'''
assert s.count(b)==1
s=s.replace(b,'''            var bounds = (_t.graphicObject.shdwSp && _t.graphicObject.getBoundsByDrawing) ? _t.graphicObject.getBoundsByDrawing() : _t.graphicObject.bounds; // clc: shadow bounds


            var isRtl = this.worksheet.getRightToLeft();''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
