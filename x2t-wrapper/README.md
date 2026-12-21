# x2t 래퍼 (converter/x2t.exe)

원래 변환기는 `x2t_core.exe`로 이름을 바꾸고, 이 래퍼가 `x2t.exe` 자리에 들어간다.

- **xls 저장** (`m_nFormatTo` = 258): x2t_core로 xlsx를 만든 뒤, PC에 엑셀이 있으면 엑셀(COM, 화면 없이)로 xls 저장.
  ONLYOFFICE xls 쓰기는 텍스트 상자·도형·열 너비가 깨져서. 엑셀이 없거나 실패하면 원래 x2t xls.
  암호가 걸린 저장은 원래 방식.
- **열기** (`m_nFormatTo` = 8194/8192): 변환 후 media 폴더의 사진 중 긴 변 1600px 넘는 것을 1600px로 줄임
  (EXIF 방향 정보가 있는 사진은 그대로). 사진 41장이 든 46MB 파일: 사진 41장 디코딩 크기 701MB → 307MB.
  저장하면 줄어든 사진으로 저장됨 (46MB → 11.5MB).
- 기록: `%TEMP%\clocell_x2t.log`
- 빌드: `mcs -target:winexe -platform:anycpu -optimize+ -r:System.Drawing.dll -out:x2t.exe x2t_wrapper.cs` (.NET Framework 4.x, 윈도우 10/11 기본 포함)
