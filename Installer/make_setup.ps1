# Builds the game for Windows with Unreal Engine 5.9 and wraps it in setup.exe. "Make setup.bat" starts it.
# It can be run again after a failure: what is already built or imported is kept.
param([string]$Unreal)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Project = Join-Path $Root 'KaveriMonsoonSpire.uproject'
$Work = Join-Path $Root 'Saved\MakeSetup'
$Packaged = Join-Path $Work 'Game'

function Stop-Here($Message) {
    Write-Host ''
    Write-Host "NOT FINISHED: $Message" -ForegroundColor Red
    exit 1
}

function Step($Number, $Message) {
    Write-Host ''
    Write-Host "[$Number of 4] $Message" -ForegroundColor Cyan
}

# Shows a program's output and keeps it in a log
function Invoke-Logged($Log, $Program, $Arguments) {
    # Windows PowerShell takes anything a program writes to its error output for a failure
    $ErrorActionPreference = 'Continue'
    & $Program @Arguments 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath (Join-Path $Work $Log) | Out-Host
    return $LASTEXITCODE
}

function Find-Unreal {
    $Keys = 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9', 'HKLM:\SOFTWARE\WOW6432Node\EpicGames\Unreal Engine\5.9'
    foreach ($Key in $Keys) {
        $Found = (Get-ItemProperty $Key -ErrorAction SilentlyContinue).InstalledDirectory
        if ($Found) { return $Found }
    }
    $List = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path $List) {
        $Entry = (Get-Content $List -Raw | ConvertFrom-Json).InstallationList | Where-Object { $_.AppName -eq 'UE_5.9' } | Select-Object -First 1
        if ($Entry) { return $Entry.InstallLocation }
    }
}

function Find-Inno {
    $Places = ${env:ProgramFiles(x86)}, $env:ProgramFiles, (Join-Path $env:LOCALAPPDATA 'Programs')
    foreach ($Place in $Places) {
        $Found = Get-ChildItem (Join-Path $Place 'Inno Setup *\ISCC.exe') -ErrorAction SilentlyContinue | Select-Object -Last 1
        if ($Found) { return $Found.FullName }
    }
}

Write-Host 'This makes setup.exe, the installer of Kaveri: Monsoon Spire.'
Write-Host 'The first time it can take an hour or more. Close Unreal before you go on.'

if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { Stop-Here 'Unreal is open. Close it and start again.' }

if (-not $Unreal) { $Unreal = Find-Unreal }
if (-not $Unreal) { Stop-Here 'Unreal Engine 5.9 was not found. Install it from the Epic Games Launcher.' }
$Batch = Join-Path $Unreal 'Engine\Build\BatchFiles'
if (-not (Test-Path (Join-Path $Batch 'RunUAT.bat'))) { Stop-Here "There is no Unreal Engine in $Unreal." }
Write-Host "Unreal: $Unreal"

$VsWhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$Compiler = if (Test-Path $VsWhere) { & $VsWhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath }
if (-not $Compiler) { Stop-Here 'Visual Studio with "Desktop development with C++" is needed. It is free: https://visualstudio.microsoft.com/downloads/' }

$Free = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Root))).AvailableFreeSpace / 1GB
if ($Free -lt 20) { Stop-Here ('Only {0:N0} GB is free on this drive. 20 GB is needed.' -f $Free) }

$Inno = Find-Inno
if (-not $Inno) {
    Write-Host 'Inno Setup, the free program that makes installers, is missing and will be installed from winget.'
}
if (-not $env:CI) { Read-Host 'Press Enter to start, or close this window' | Out-Null }

New-Item -ItemType Directory -Force $Work | Out-Null

if (-not $Inno) {
    $Code = try { Invoke-Logged 'inno.log' 'winget' @('install', '--id', 'JRSoftware.InnoSetup', '--exact', '--source', 'winget', '--silent', '--accept-source-agreements', '--accept-package-agreements') } catch { "$_" }
    $Inno = Find-Inno
    if (-not $Inno) { Stop-Here "Inno Setup could not be installed ($Code). Install it from https://jrsoftware.org/isdl.php and start again." }
}

Step 1 'Building the project'
$Code = Invoke-Logged 'build.log' (Join-Path $Batch 'Build.bat') @('KaveriMonsoonSpireEditor', 'Win64', 'Development', "-Project=$Project", '-WaitMutex')
if ($Code -ne 0) { Stop-Here "The project did not build. Send $Work\build.log to Shaun." }

Step 2 'Importing the pictures and sounds. An Unreal window may open and look stuck: leave it, it closes by itself. Up to half an hour'
$Ready = Join-Path $Work 'art_ready'
Remove-Item $Ready -ErrorAction SilentlyContinue
$Script = Join-Path $PSScriptRoot 'import_art.py'
$Arguments = "`"$Project`" -ExecutePythonScript=`"$Script`" -unattended -nosplash -abslog=`"$Work\art.log`""
Start-Process (Join-Path $Unreal 'Engine\Binaries\Win64\UnrealEditor.exe') $Arguments -Wait
if (-not (Test-Path $Ready)) { Stop-Here "The pictures and sounds were not all imported. Send $Work\art.log to Shaun." }

Step 3 'Packaging the game'
if (Test-Path $Packaged) { Remove-Item $Packaged -Recurse -Force }
$Code = Invoke-Logged 'package.log' (Join-Path $Batch 'RunUAT.bat') @('BuildCookRun', "-project=$Project", '-noP4', '-utf8output', '-platform=Win64', '-clientconfig=Shipping', '-build', '-cook', '-stage', '-pak', '-compressed', '-prereqs', '-nodebuginfo', '-archive', "-archivedirectory=$Packaged")
$Game = Get-ChildItem $Packaged -Recurse -Filter 'KaveriMonsoonSpire.exe' -ErrorAction SilentlyContinue | Sort-Object { $_.FullName.Length } | Select-Object -First 1
if ($Code -ne 0 -or -not $Game) { Stop-Here "The game was not packaged. Send $Work\package.log to Shaun." }

Step 4 'Making setup.exe'
$Code = Invoke-Logged 'setup.log' $Inno @("/DGame=$($Game.DirectoryName)", "/O$Root", (Join-Path $PSScriptRoot 'KaveriSetup.iss'))
$Setup = Join-Path $Root 'setup.exe'
if ($Code -ne 0 -or -not (Test-Path $Setup)) { Stop-Here "setup.exe was not made. Send $Work\setup.log to Shaun." }

Write-Host ''
Write-Host ('DONE: {0} ({1:N0} MB)' -f $Setup, ((Get-Item $Setup).Length / 1MB)) -ForegroundColor Green
if (-not $env:CI) { explorer.exe "/select,`"$Setup`"" }
exit 0
