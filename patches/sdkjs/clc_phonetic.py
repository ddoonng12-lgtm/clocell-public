# 클로셀: 윗주 표시(ph) 셀 — 엑셀은 위쪽 맞춤일 때 윗주 줄(돋움 8pt 기준 12px) 만큼 글자를 내려 그림 (엑셀 실측: 견적서 B12)
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: phonetic' in s: print('already'); sys.exit()
a='''		this.setRowCol(row, stream.GetULongLE() & 0x3FFF);
		var nFlags2 = stream.GetULongLE();'''
assert s.count(a)==1
s=s.replace(a,a+'''
		if ((nFlags2 & 0x1000000) && this.ws) { if (!this.ws.clcPh) this.ws.clcPh = {}; this.ws.clcPh[row + ',' + this.nCol] = 1; } // clc: phonetic''')
b='''		var textY = this._calcTextVertPos(y1, h, bl, ct.metrics, ct.cellVA, this._calcVisibleTextHeight(ct, h));
		var textW = this._calcTextWidth(x1ct, x2ct, ct.metrics, ct.cellHA);'''
assert s.count(b)==1
s=s.replace(b,'''		var textY = this._calcTextVertPos(y1, h, bl, ct.metrics, ct.cellVA, this._calcVisibleTextHeight(ct, h));
		if (this.model.clcPh && !ct.angle && this.model.clcPh[rowT + ',' + (isMerged ? range.c1 : col)]) { // clc: phonetic
			// 엑셀 실측: 윗주 줄(한글 기본 돋움 8pt = 12px) 위쪽 맞춤 +12px, 가운데 맞춤 +6px, 아래 맞춤 0
			if (ct.cellVA === Asc.c_oAscVAlign.Top) { textY += Asc.round(12 * this.getZoom()); }
			else if (ct.cellVA === Asc.c_oAscVAlign.Center) { textY += Asc.round(6 * this.getZoom()); }
		}
		var textW = this._calcTextWidth(x1ct, x2ct, ct.metrics, ct.cellHA);''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
