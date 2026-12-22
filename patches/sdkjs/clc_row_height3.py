# 클로셀: 파일에 저장된 행 높이·기본 행 높이 그대로 쓰기 (XLSB 경로 + 기본 높이)
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: xlsb file row' in s: print('already'); sys.exit()
a='''		if (ht > 0 || this.getCustomHeight()) {
			this.setHeight(ht / 20);
		}'''
assert s.count(a)==1
s=s.replace(a,a+'''
		if (ht > 0 && !this.getCustomHeight() && this.ws) { // clc: xlsb file row
			this.setCalcHeight(true);
			if (!this.ws.clcFileRows) this.ws.clcFileRows = {};
			this.ws.clcFileRows[this.index] = 1;
		}''')
b='''		if(null != this.oSheetFormatPr.oAllRow && this.oSheetFormatPr.oAllRow.getCustomHeight())
			dRes = this.oSheetFormatPr.oAllRow.h;'''
assert s.count(b)==1
s=s.replace(b,'''		if(null != this.oSheetFormatPr.oAllRow && (this.oSheetFormatPr.oAllRow.getCustomHeight() || this.oSheetFormatPr.oAllRow.h > 0)) // clc: stored default height
			dRes = this.oSheetFormatPr.oAllRow.h;''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
