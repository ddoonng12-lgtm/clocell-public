$ErrorActionPreference = 'Stop'
$repo = (Get-Location).Path
$W = 'C:\w'; New-Item -ItemType Directory -Force $W, "$W\out" | Out-Null
function Run($exe, $argsList) { & $exe @argsList; if ($LASTEXITCODE -ne 0) { throw "$exe failed ($LASTEXITCODE)" } }

Write-Host '== core'
Run git @('clone','--depth','1','--branch','v10.0.0.169','https://github.com/ONLYOFFICE/core.git',"$W\core")
Push-Location "$W\core"
Get-ChildItem "$repo\patches\core\*.patch" | ForEach-Object { Write-Host "apply $($_.Name)"; Run git @('apply','--ignore-whitespace',$_.FullName) }
Pop-Location
$core = "$W\core"

Write-Host '== boost'
Invoke-WebRequest 'https://archives.boost.io/release/1.72.0/source/boost_1_72_0.zip' -OutFile "$W\boost.zip"
Expand-Archive "$W\boost.zip" $W
Push-Location "$W\boost_1_72_0"
cmd /c bootstrap.bat vc142; if ($LASTEXITCODE -ne 0) { throw 'bootstrap' }
Run .\b2.exe @('--with-system','--with-filesystem','--with-regex','--with-date_time','link=static','runtime-link=shared','threading=multi','variant=release','address-model=64','toolset=msvc-14.2','--layout=versioned','--stagedir=stage','-j4','-d0')
$bdst = "$core\Common\3dParty\boost\build\win_64"
New-Item -ItemType Directory -Force "$bdst\lib", "$bdst\include" | Out-Null
Copy-Item stage\lib\*.lib "$bdst\lib\"
Copy-Item -Recurse boost "$bdst\include\boost"
Pop-Location
Get-ChildItem "$bdst\lib" | Select-Object -First 8 | ForEach-Object { $_.Name }

Write-Host '== icu'
Invoke-WebRequest 'https://github.com/unicode-org/icu/releases/download/release-74-2/icu4c-74_2-Win64-MSVC2019.zip' -OutFile "$W\icu.zip"
Expand-Archive "$W\icu.zip" "$W\icu"
$idst = "$core\Common\3dParty\icu\win_64"
New-Item -ItemType Directory -Force "$idst\icu", "$idst\build" | Out-Null
$inc = Get-ChildItem -Recurse -Directory "$W\icu" -Filter include | Select-Object -First 1
Copy-Item -Recurse $inc.FullName "$idst\icu\include"
$lib = Get-ChildItem -Recurse "$W\icu" -Filter icuuc.lib | Select-Object -First 1
Copy-Item $lib.FullName "$idst\build\icuuc.lib"

Write-Host '== import libs'
$libdir = "$core\build\lib\win_64"; New-Item -ItemType Directory -Force $libdir | Out-Null
Get-ChildItem "$repo\ci\def\*.def" | ForEach-Object {
  Run lib.exe @('/nologo',"/def:$($_.FullName)",'/machine:x64',"/out:$libdir\$($_.BaseName).lib")
}

$qmake = (Get-Command qmake.exe).Source
Write-Host "== qmake $qmake"
function QBuild($pro) {
  $d = Join-Path $W ('b_' + [IO.Path]::GetFileNameWithoutExtension($pro)); New-Item -ItemType Directory -Force $d | Out-Null
  Push-Location $d
  Run $qmake @('-nocache', $pro, 'CONFIG+=core_release', 'CONFIG+=core_win_64')
  Run nmake @('/nologo')
  Pop-Location
}
QBuild "$core\Common\3dParty\cryptopp\project\cryptopp.pro"
QBuild "$core\X2tConverter\build\Qt\X2tSLN.pro"

Get-ChildItem -Recurse "$core\build" -Filter x2t.exe | ForEach-Object { Copy-Item $_.FullName "$W\out\x2t.exe"; Write-Host "OK $($_.FullName) $($_.Length)" }
if (!(Test-Path "$W\out\x2t.exe")) { throw 'x2t.exe not built' }
