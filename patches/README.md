# ONLYOFFICE 수정 패치

기준: ONLYOFFICE 10.0.0.169 (태그 v10.0.0.169)

| 패치 | 대상 | 내용 |
|---|---|---|
| sdkjs/0001-NUMBERSTRING.patch | sdkjs | NUMBERSTRING(값, 형식) 함수 추가. 1=일십사만육천삼백, 2=壹拾四萬六阡參百, 3=一四六三〇〇 |

## 빌드 (돈 안 듦)
```
git clone --depth 1 --branch v10.0.0.169 https://github.com/ONLYOFFICE/sdkjs
cd sdkjs && git apply ../clocell/patches/sdkjs/*.patch
cd build && python3 build.py --product cell --desktop
```
결과 `deploy/sdkjs/cell/sdk-all.js`, `sdk-all-min.js`를 클로셀 폴더 `editors/sdkjs/cell/`에 덮어쓰고 `sdk-all.bin`은 지운다.

## 테스트용 클로셀 위치 (집 PC)
`바탕화면\클로셀\Clocell_app\DesktopEditors.exe` — 설치된 ONLYOFFICE 10.0을 통째로 복사한 것. 원래 ONLYOFFICE는 그대로.
원래 파일 백업: `바탕화면\클로셀\Clocell_backup\`

## 브랜딩 (patches/branding/apply_branding.py)
- 시작 화면 `index.html`: 제목·글자 ONLYOFFICE → Clocell
- 스프레드시트 편집기 `app.css`: 초록(#3A8056/#336B49) → 테라코타(#D97757/#B85F42), 밝은 테마 헤더 크림(#F5F3EE)
- 원본은 같은 자리에 `.orig`로 백업, 다시 돌려도 원본 기준으로 적용
- 아직: 프로그램 아이콘(exe 안에 들어 있음), 창 이름 일부, 셀 선택 테두리 색(sdkjs 캔버스)
- 창 왼쪽 위 로고(editors.exe 안 Qt 리소스): `patch_logo.py`로 SVG 2개(밝은/어두운) + PNG 8개(배율별)를 C자 아이콘 + 세리프 "Clocell"로 교체. 원본은 `editors.exe.orig`
- 프로그램 아이콘: `icon_patch.py` + `clocell_icon.svg`로 editors.exe·DesktopEditors.exe 안 아이콘(16~256px, 16장)을 같은 크기 그대로 덮어씀. `app.ico`도 교체. 원본은 `.orig`
- 로고 글자: Source Serif 4 (클로드 느낌 세리프, OFL 무료 폰트) 글자 모양을 도형(path)으로 바꿔 넣음 → 폰트 없이도 선명. `logo_paths.py`

## web-apps (화면)
| 패치 | 내용 |
|---|---|
| web-apps/0001-excel-ribbon-home.patch | 홈 탭을 엑셀처럼: 클립보드·글꼴·맞춤·표시 형식·스타일·셀·편집 그룹 + 그룹 이름 표시, 큰 버튼(붙여넣기·조건부 서식·표 서식·삽입·삭제·찾기 및 선택) 글자 붙임, 왼쪽 고정 버튼 정리, 탭 이름 '페이지 레이아웃'·'검토' |

빌드: `cd web-apps/build && npm install && npx grunt deploy-spreadsheeteditor-component` (약 1분, 무료)
바뀌는 파일: `app/view/Toolbar.js`, `app/template/Toolbar.template`, `locale/ko.json`, `resources/css/app.css`

## desktop-apps (시작 화면)
| 패치 | 내용 |
|---|---|
| desktop-apps/0001-excel-start-page.patch | 시작 화면을 엑셀처럼: 안녕하세요 / 새로 만들기(새 통합 문서) / 최근 항목·즐겨찾기 / 이름 아래 경로(바탕 화면 » 클로셀) / 수정한 날짜. 왼쪽 메뉴 홈·새로 만들기·열기·옵션 |

빌드: `cd desktop-apps/common/loginpage && npm install && npm run build:all` → `deploy/index.html`을 Clocell_app 루트 `index.html`로 (ONLYOFFICE→Clocell 치환)

## v1.021 바이너리 패치 (editors.exe / DesktopEditors.exe)
- editors.exe Qt 리소스 `:/app.ico`(창·작업 표시줄 아이콘): 오프셋 898749의 zlib 압축 데이터를 클로셀 아이콘(BMP 8크기, 압축 14166B ≤ 원본 16094B)으로 교체, 앞 8바이트(길이·원본 크기) 갱신.
- 작업 표시줄 묶음 ID(AppUserModelID) UTF-16 `ASC.Documents.5` → `Clocell.Sheet.1` (editors.exe, DesktopEditors.exe 각 1곳). ONLYOFFICE 바로 가기 아이콘을 빌려 쓰지 않게.
