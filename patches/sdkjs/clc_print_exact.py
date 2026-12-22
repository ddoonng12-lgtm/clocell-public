# 클로셀: 인쇄 쪽 나눔을 엑셀처럼 — 행 높이를 픽셀로 버림하지 않고 pt 그대로, 쪽 높이 = 용지 - 위·아래 여백 (엑셀 실측 25개 시트 규칙)
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: print exact' in s: print('already'); sys.exit()
a='''		let realretinaPixelRatio = this.getRetinaPixelRatio();
		AscBrowser.retinaPixelRatio = 1;
		height = AscCommonExcel.convertPtToPx(height);
		AscBrowser.retinaPixelRatio = realretinaPixelRatio;
		return height * this.getZoom();'''
assert s.count(a)==1
s=s.replace(a,'''		height = height * 96 / 72; // clc: print exact (엑셀은 인쇄 때 행 높이를 픽셀로 버림하지 않음)
		return height * this.getZoom();''')
b='''		let pageHeightWithFieldsHeadings = ((pageHeight - pageBottomField) / vector_koef - topFieldInPx);'''
assert s.count(b)==1
s=s.replace(b,'''		let pageHeightWithFieldsHeadings = ((pageHeight - pageBottomField) / vector_koef - topFieldInPx) + 1; // clc: print exact (쪽 높이에서 1px 빼지 않음)''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
