# 클로셀: 테마 글꼴(scheme=minor/major)을 파일에 적힌 글꼴 이름 그대로 사용
#  - 한글 엑셀은 '본문 글꼴'을 맑은 고딕(Hang)으로 쓰고 파일에도 name=맑은 고딕으로 저장함.
#  - ONLYOFFICE는 테마의 라틴 글꼴(Calibri)로 바꿔 버려서 열 너비(숫자 폭 7 vs 8)·글자 모양·인쇄 배율이 엑셀과 달라졌음.
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: keep file font name' in s: print('already'); sys.exit()
a='''			if (null != sFontName && "" != sFontName) {
				this.fn = sFontName;
			}'''
assert s.count(a)==1, s.count(a)
s=s.replace(a,'''			if (null != sFontName && "" != sFontName && !this.fn) { // clc: keep file font name
				this.fn = sFontName;
			}''')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
