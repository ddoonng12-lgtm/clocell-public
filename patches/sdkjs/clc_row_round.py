# 클로셀: 엑셀처럼 파일의 행 높이를 0.25pt 단위로 반올림해서 읽기
# (엑셀 실측: 15.95→16, 21.95→22, 9.95→10, 20.1→20, 80.1→80 / 쪽 나눔 25개 시트 엑셀과 일치하는 규칙)
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: row round' in s: print('already'); sys.exit()
a='''		if (ht > 0 || this.getCustomHeight()) {
			this.setHeight(ht / 20);
		}'''
assert s.count(a)==1
s=s.replace(a,'''		if (ht > 0 || this.getCustomHeight()) {
			this.setHeight(Math.round(ht / 5) / 4); // clc: row round
		}''')
a='''				var h = this.stream.GetDoubleLE();
				tmp.row.setHeight(h);'''
assert s.count(a)==1
s=s.replace(a,'''				var h = this.stream.GetDoubleLE();
				if (h > 0) h = Math.round(h * 4) / 4; // clc: row round
				tmp.row.setHeight(h);''')
a='''                var oAllRow = oWorksheet.getAllRow();
                oAllRow.setHeight(this.stream.GetDoubleLE());'''
assert s.count(a)==1, s.count(a)
s=s.replace(a,'''                var oAllRow = oWorksheet.getAllRow();
                var _dh = this.stream.GetDoubleLE(); // clc: row round
                oAllRow.setHeight(_dh > 0 ? Math.round(_dh * 4) / 4 : _dh);''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
