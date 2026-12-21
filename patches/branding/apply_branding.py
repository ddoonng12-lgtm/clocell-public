#!/usr/bin/env python3
"""클로셀 브랜딩: 설치된 ONLYOFFICE 복사본(Clocell_app)에 이름·색을 입힌다.
사용: python3 apply_branding.py <Clocell_app 경로>
원본은 같은 폴더에 .orig로 한 번만 백업한다 (다시 돌려도 원본 기준으로 다시 적용).
"""
import os, re, sys, shutil

APP = sys.argv[1]

TERRA, TERRA_DARK, CREAM, INK = "#D97757", "#B85F42", "#F5F3EE", "#2B2A27"

def patch(rel, fn):
    p = os.path.join(APP, rel)
    orig = p + ".orig"
    if not os.path.exists(orig):
        shutil.copy2(p, orig)
    s = open(orig, encoding="utf-8").read()
    t = fn(s)
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)
    print("ok", rel, len(s), "->", len(t))

# 1) 시작 화면: 이름
def start_page(s):
    s = s.replace("<title>ONLYOFFICE Documents</title>", "<title>Clocell</title>")
    s = s.replace("ONLYOFFICE", "Clocell")
    return s

# 2) 스프레드시트 편집기: 초록 → 테라코타
def sse_css(s):
    s = re.sub(r"#3A8056", TERRA, s, flags=re.I)
    s = re.sub(r"#336B49", TERRA_DARK, s, flags=re.I)
    # 밝은 테마 헤더 배경을 크림색으로, 클로셀 전용 덧붙임
    s += (
        "\n/* Clocell theme */"
        ":root body.theme-type-light{"
        f"--toolbar-header-spreadsheet:{CREAM}!important;"
        f"--text-toolbar-header-on-background-spreadsheet:{TERRA_DARK}!important;"
        f"--highlight-toolbar-tab-underline-spreadsheet:{TERRA}!important;"
        f"--highlight-header-tab-underline-spreadsheet:{TERRA}!important;"
        "}"
    )
    return s

patch("index.html", start_page)
patch(os.path.join("editors", "web-apps", "apps", "spreadsheeteditor", "main", "resources", "css", "app.css"), sse_css)
