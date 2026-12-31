@echo off
setlocal
rem Lines up a clip, or a folder of screenshots, in RealityScan and gets the second half ready.
if "%~1"=="" (
  echo Drag a clip, or a folder of screenshots, onto this file.
  pause
  exit /b 1
)
set "RS="
for /d %%d in ("%ProgramFiles%\Epic Games\RealityScan*") do if exist "%%d\RealityScan.exe" set "RS=%%d\RealityScan.exe"
if not defined RS (
  echo RealityScan isn't in "%ProgramFiles%\Epic Games". It's free in the Epic Games launcher.
  pause
  exit /b 1
)
set "NAME=%~n1"
echo Which building is it? The walkthrough says so when you look at our stand-in, like ky_34_house_01.
set /p "NAME=Name, or Enter for %NAME%: "
set "HERE=%~dp0"
set "WORK=%HERE%scans\%NAME%"
mkdir "%WORK%\pictures" 2>nul
mkdir "%HERE%models" 2>nul
(
  echo -calculateNormalModel
  echo -selectMarginalTriangles
  echo -removeSelectedTriangles
  echo -simplify 300000
  echo -unwrap
  echo -calculateTexture
  echo -exportSelectedModel "%HERE%models\%NAME%.glb"
  echo -save "%WORK%\%NAME%.rsproj"
) > "%WORK%\make_model.rscmd"
if exist "%~1\*" (
  start "" "%RS%" -newScene -addFolder "%~1" -align -selectMaximalComponent -setReconstructionRegionAuto
) else (
  start "" "%RS%" -newScene -importVideo "%~1" "%WORK%\pictures" 1 -align -selectMaximalComponent -setReconstructionRegionAuto
)
echo.
echo When RealityScan stops, you should see the house as a cloud of dots.
echo Fit the box round the house, then drag this file into the RealityScan window:
echo   %WORK%\make_model.rscmd
start "" explorer "%WORK%"
pause
