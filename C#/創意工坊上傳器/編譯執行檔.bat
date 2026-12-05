@echo off
chcp 65001 >nul
set CSC=C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe

if not exist "%CSC%" (
    echo 找不到 .NET Framework 4.x 編譯器：%CSC%
    pause
    exit /b 1
)

if not exist "Steamworks.NET.dll" (
    echo 找不到 Steamworks.NET.dll，請先將它放在此資料夾中。
    pause
    exit /b 1
)

echo 正在編譯 創意工坊上傳器.exe (x86)...
"%CSC%" /target:winexe /platform:x86 /optimize+ ^
  /out:"創意工坊上傳器.exe" ^
  /reference:System.dll ^
  /reference:System.Core.dll ^
  /reference:System.Drawing.dll ^
  /reference:System.Windows.Forms.dll ^
  /reference:Steamworks.NET.dll ^
  Program.cs SteamGameLookup.cs SteamWorkshopItem.cs SteamWorkshopManager.cs WorkshopForm.cs ModDetailsForm.cs

if %errorlevel% neq 0 (
    echo 編譯失敗！
    pause
    exit /b 1
)

echo 編譯成功！已產生 創意工坊上傳器.exe
pause
