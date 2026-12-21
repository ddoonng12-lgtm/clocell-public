# 참고 자료

## 엑셀 파일 형식 공식 문서
- ECMA-376 (Office Open XML, xlsx 국제 표준) 1~4부
- MS-XLSX: 엑셀 전용 확장 (피벗 포함)
- MS-XLS: 예전 xls(BIFF8) 형식 — xls 그대로 저장하려면 필요
- MS-OI29500 / MS-OE376: 오피스가 표준을 실제로 어떻게 구현했는지(차이점)
- Open XML SDK 피벗 설명서

## 오픈소스 (보고 배우기)
| 프로젝트 | 라이선스 | 용도 |
|---|---|---|
| ONLYOFFICE (sdkjs, web-apps, desktop-apps, core, build_tools) | AGPLv3 | 클로셀 바탕 |
| LibreOffice Calc | MPL-2.0 | 피벗, xls 읽기·쓰기, NUMBERSTRING 같은 한국어 함수 구현 참고 |
| Gnumeric | GPL | 함수 계산 정확도 |
| IronCalc | MIT/Apache | 엑셀과 같은 결과인지 비교하는 시험 파일 |
| Luckysheet / Univer | MIT / Apache | 피벗 화면 참고 |

## ONLYOFFICE 플러그인
- 플러그인 = `config.json` + `index.html` + 스크립트, 압축해서 `.plugin`으로 설치
- 문서 API(`Api.GetActiveSheet()` 등)로 셀 읽기·쓰기
