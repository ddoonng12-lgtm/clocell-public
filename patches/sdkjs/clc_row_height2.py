# 클로셀: 파일에 저장된 행 높이를 엑셀처럼 유지 (2단계)
#  - 열 때/글꼴 다시 불러올 때 '자동 높이' 행을 다시 계산하지 않음 (엑셀은 저장된 높이를 씀)
#  - 사용자가 그 행을 고치면(되돌리기 기록이 생기면) 그때부터 원래처럼 자동 맞춤
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: file row mark' in s: print('already'); sys.exit()
a='				if (h > 0) tmp.row.setCalcHeight(true); // clc: keep stored row height'
assert s.count(a)==1
s=s.replace(a,a+'''
				if (h > 0 && tmp.ws) { if (!tmp.ws.clcFileRows) tmp.ws.clcFileRows = {}; tmp.ws.clcFileRows[tmp.row.index] = 1; } // clc: file row mark''')
b='''					if (t.model.getRowCustomHeight(r)) {
						t._calcHeightRow(0, r);
						continue;
					}'''
assert s.count(b)==1
s=s.replace(b,'''					if (t.model.getRowCustomHeight(r) || (t.model.clcFileRows && t.model.clcFileRows[r])) {
						t._calcHeightRow(0, r);
						continue;
					}''')
c='		var isCustomHeight = this.model.getRowCustomHeight(row);\n		// update row\'s height'
assert s.count(c)==1, s.count(c)
s=s.replace(c,'		var isCustomHeight = this.model.getRowCustomHeight(row) || !!(this.model.clcFileRows && this.model.clcFileRows[row]);\n		// update row\'s height')
d='''CHistory.prototype.Add = function(Class, Type, sheetid, range, Data, LocalChange, isRedoAdd)
{'''
assert s.count(d)==1
s=s.replace(d,d+'''
	try { // clc: edited rows go back to auto height
		if (sheetid && range && this.Is_On() && null != range.r1 && window["Asc"] && Asc.editor && Asc.editor.wbModel) {
			var _ws = Asc.editor.wbModel.getWorksheetById(sheetid);
			if (_ws && _ws.clcFileRows) {
				if (range.r2 - range.r1 > 5000) { _ws.clcFileRows = null; }
				else { for (var _r = range.r1; _r <= range.r2; _r++) delete _ws.clcFileRows[_r]; }
			}
		}
	} catch (e) {}''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
