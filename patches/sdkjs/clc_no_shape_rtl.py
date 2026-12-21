# 클로셀: 엑셀처럼 도형 글상자의 rtl(오른쪽→왼쪽) 문단 방향을 무시 (한국어 환경에서 엑셀도 무시함). cell sdk-all.js 전용
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
a='para_pr.Bidi = s.GetBool();'
if 'clc: ignore rtl' in s: print('already'); sys.exit()
assert s.count(a)==1
s=s.replace(a,'s.GetBool(); para_pr.Bidi = false; // clc: ignore rtl')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
