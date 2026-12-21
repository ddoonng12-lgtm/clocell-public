# 클로셀 설치 파일 (v1.020~)

- NSIS(MUI2)로 만든 오프라인 설치 파일. 인터넷 내려받기·파워셸 창 없음.
- `full/` = 공식 ONLYOFFICE 10.0.0 포터블 zip을 푼 것 + 클로셀 파일(payload, web-apps 수정본) 덮어쓰기, `sdk-all.bin` 삭제.
- 설치 시 `HKCU\Software\ONLYOFFICE\DesktopEditors\editorWindowMode = "true"` → 엑셀처럼 파일마다 창 따로.
- 빌드: `makensis clocell.nsi` (art/welcome.bmp 164x314, art/header.bmp 150x57)
