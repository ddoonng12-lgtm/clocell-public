Unicode true
ManifestDPIAware true
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
SetFont "맑은 고딕" 9

!define APPNAME "Clocell"
!ifndef COMPANY
  !define COMPANY "Clocell"
!endif
!define APPVER "1.024"
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Clocell"

Name "클로셀 (Clocell)"
Caption "클로셀 ${APPVER} 설치"
OutFile "Clocell_Setup_v${APPVER}.exe"
InstallDir "$LOCALAPPDATA\Programs\Clocell"
InstallDirRegKey HKCU "Software\Clocell" "InstallDir"
BrandingText "Clocell ${APPVER}  ·  ${COMPANY}"
ShowInstDetails nevershow
ShowUninstDetails nevershow
VIProductVersion "1.0.2.4"
VIAddVersionKey "ProductName" "Clocell"
VIAddVersionKey "FileDescription" "Clocell Setup"
VIAddVersionKey "CompanyName" "${COMPANY}"
VIAddVersionKey "FileVersion" "${APPVER}"
VIAddVersionKey "ProductVersion" "${APPVER}"
VIAddVersionKey "LegalCopyright" "AGPL-3.0 (based on ONLYOFFICE)"

!include "MUI2.nsh"
!define MUI_ICON "full\app.ico"
!define MUI_UNICON "full\app.ico"
!define MUI_ABORTWARNING
!define MUI_ABORTWARNING_TEXT "클로셀 설치를 그만둘까요?"
!define MUI_WELCOMEFINISHPAGE_BITMAP "art\welcome2x.bmp"
!define MUI_WELCOMEFINISHPAGE_BITMAP_STRETCH "AspectFitHeight"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "art\welcome2x.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP_STRETCH "AspectFitHeight"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP "art\header2x.bmp"
!define MUI_HEADERIMAGE_BITMAP_STRETCH "AspectFitHeight"
!define MUI_HEADERIMAGE_UNBITMAP "art\header2x.bmp"
!define MUI_HEADERIMAGE_UNBITMAP_STRETCH "AspectFitHeight"
!define MUI_BGCOLOR "FFFFFF"
!define MUI_INSTFILESPAGE_PROGRESSBAR "smooth"

!define MUI_WELCOMEPAGE_TITLE "클로셀 설치를 시작합니다"
!define MUI_WELCOMEPAGE_TEXT "엑셀과 같은 자리에 같은 기능이 있는 사내용 스프레드시트 프로그램입니다.$\r$\n$\r$\n· xls는 xls로, xlsx는 xlsx로 저장$\r$\n· 오른쪽 클로드 창으로 시트 작업 도움$\r$\n· 인터넷 없이 설치됩니다$\r$\n$\r$\n설치 전에 열려 있는 클로셀 창은 자동으로 닫힙니다.$\r$\n$\r$\n[다음]을 눌러 계속하세요."
!insertmacro MUI_PAGE_WELCOME
!define MUI_DIRECTORYPAGE_TEXT_TOP "클로셀을 설치할 폴더입니다. 보통은 그대로 두면 됩니다."
!insertmacro MUI_PAGE_DIRECTORY
!define MUI_PAGE_HEADER_TEXT "설치하는 중"
!define MUI_PAGE_HEADER_SUBTEXT "잠시만 기다려 주세요."
!define MUI_INSTFILESPAGE_FINISHHEADER_TEXT "설치 완료"
!define MUI_INSTFILESPAGE_FINISHHEADER_SUBTEXT "클로셀을 쓸 준비가 됐어요."
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "설치가 끝났습니다"
!define MUI_FINISHPAGE_TEXT "바탕 화면과 시작 메뉴에 클로셀 바로 가기를 만들었어요."
!define MUI_FINISHPAGE_RUN "$INSTDIR\DesktopEditors.exe"
!define MUI_FINISHPAGE_RUN_TEXT "지금 클로셀 실행"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Korean"

!macro ClcExt EXT
  WriteRegStr HKCU "Software\Classes\${EXT}\OpenWithProgids" "Clocell.Sheet" ""
  WriteRegStr HKCU "Software\Classes\Applications\DesktopEditors.exe\SupportedTypes" "${EXT}" ""
!macroend

Section "Clocell" SecMain
  SetDetailsPrint textonly
  DetailPrint "실행 중인 클로셀을 닫는 중..."
  nsExec::Exec `taskkill /f /im editors.exe /fi "MODULES eq ascdocumentscore.dll"`
  Pop $0
  Sleep 800
  SetOutPath "$INSTDIR"
  DetailPrint "클로셀 프로그램을 설치하고 있어요..."
  SetDetailsPrint none
  File /r "full\*"
  SetDetailsPrint textonly
  DetailPrint "파일 연결 등록 중..."
  ; 엑셀 파일 우클릭 > 연결 프로그램에 클로셀 표시
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet" "" "Clocell 통합 문서"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet" "FriendlyTypeName" "Clocell 통합 문서"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\DefaultIcon" "" "$INSTDIR\app.ico,0"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\Application" "ApplicationName" "Clocell"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\Application" "ApplicationCompany" "${COMPANY}"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\shell" "" "open"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\shell\open" "FriendlyAppName" "Clocell"
  WriteRegStr HKCU "Software\Classes\Clocell.Sheet\shell\open\command" "" '"$INSTDIR\DesktopEditors.exe" "%1"'
  WriteRegStr HKCU "Software\Classes\Applications\DesktopEditors.exe" "FriendlyAppName" "Clocell"
  WriteRegStr HKCU "Software\Classes\Applications\DesktopEditors.exe\DefaultIcon" "" "$INSTDIR\app.ico,0"
  WriteRegStr HKCU "Software\Classes\Applications\DesktopEditors.exe\shell\open" "FriendlyAppName" "Clocell"
  WriteRegStr HKCU "Software\Classes\Applications\DesktopEditors.exe\shell\open\command" "" '"$INSTDIR\DesktopEditors.exe" "%1"'
  !insertmacro ClcExt ".xlsx"
  !insertmacro ClcExt ".xls"
  !insertmacro ClcExt ".xlsm"
  !insertmacro ClcExt ".xltx"
  !insertmacro ClcExt ".xlt"
  !insertmacro ClcExt ".csv"
  !insertmacro ClcExt ".ods"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'

  DetailPrint "바로 가기 만드는 중..."
  CreateShortcut "$SMPROGRAMS\Clocell.lnk" "$INSTDIR\DesktopEditors.exe" "" "$INSTDIR\app.ico" 0
  CreateShortcut "$DESKTOP\Clocell.lnk" "$INSTDIR\DesktopEditors.exe" "" "$INSTDIR\app.ico" 0
  ; 엑셀처럼 파일마다 창 따로 열기, 왼쪽 패널 숨김은 앱 기본값
  WriteRegStr HKCU "Software\ONLYOFFICE\DesktopEditors" "editorWindowMode" "true"
  WriteUninstaller "$INSTDIR\Uninstall_Clocell.exe"
  WriteRegStr HKCU "Software\Clocell" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "Software\Clocell" "Version" "${APPVER}"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayName" "Clocell"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayVersion" "${APPVER}"
  WriteRegStr HKCU "${UNINSTKEY}" "Publisher" "${COMPANY}"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINSTKEY}" "UninstallString" '"$INSTDIR\Uninstall_Clocell.exe"'
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoRepair" 1
  DetailPrint "설치 완료"
SectionEnd

Section "Uninstall"
  nsExec::Exec `taskkill /f /im editors.exe /fi "MODULES eq ascdocumentscore.dll"`
  Delete "$SMPROGRAMS\Clocell.lnk"
  Delete "$DESKTOP\Clocell.lnk"
  RMDir /r "$INSTDIR"
  DeleteRegKey HKCU "${UNINSTKEY}"
  DeleteRegKey HKCU "Software\Clocell"
  DeleteRegKey HKCU "Software\Classes\Clocell.Sheet"
  DeleteRegKey HKCU "Software\Classes\Applications\DesktopEditors.exe"
  DeleteRegValue HKCU "Software\Classes\.xlsx\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.xls\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.xlsm\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.xltx\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.xlt\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.csv\OpenWithProgids" "Clocell.Sheet"
  DeleteRegValue HKCU "Software\Classes\.ods\OpenWithProgids" "Clocell.Sheet"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
SectionEnd
