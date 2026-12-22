# 클로셀: 파일에 저장된 행 높이를 엑셀처럼 그대로 사용 (자동 높이 행도 열 때 다시 계산하지 않음)
#  - 엑셀은 '자동 높이' 행도 파일에 저장된 높이(ht)를 그대로 쓰고, 셀을 고칠 때만 다시 맞춤.
#  - ONLYOFFICE는 열 때 자체 글꼴 크기 계산으로 다시 맞춰서 행 높이가 조금씩 달라지고,
#    여러 페이지에 걸쳐 쌓여 뒤쪽 페이지 나뉨 위치가 엑셀과 달라졌음 (사진대지 437행 등).
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: keep stored row height' in s: print('already'); sys.exit()
a='''				var h = this.stream.GetDoubleLE();
				tmp.row.setHeight(h);
				if(AscCommon.CurFileVersion < 2)
					tmp.row.setCustomHeight(true);'''
assert s.count(a)==1, s.count(a)
s=s.replace(a,a+'''
				if (h > 0) tmp.row.setCalcHeight(true); // clc: keep stored row height''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
