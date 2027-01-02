; Makes setup.exe from the packaged Windows game, with Inno Setup 6:
;   ISCC /DGame=<folder with KaveriMonsoonSpire.exe> Installer\KaveriSetup.iss
#ifndef Game
  #error Say where the packaged game is, with /DGame=<folder>
#endif
#define Version "1.0.0"

[Setup]
; Never change the AppId: Windows uses it to find an older copy to replace
AppId={{6B0E8B0C-52F4-4E0B-9F0B-3A5D0C1B7E41}
AppName=Kaveri: Monsoon Spire
AppVersion={#Version}
AppPublisher=Shaun Rich
; For this Windows user only, so that it doesn't ask for an administrator
PrivilegesRequired=lowest
DefaultDirName={autopf}\Kaveri Monsoon Spire
DefaultGroupName=Kaveri Monsoon Spire
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=setup
OutputDir=Output
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\KaveriMonsoonSpire.exe

[Tasks]
Name: desktopicon; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#Game}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Kaveri Monsoon Spire"; Filename: "{app}\KaveriMonsoonSpire.exe"
Name: "{autodesktop}\Kaveri Monsoon Spire"; Filename: "{app}\KaveriMonsoonSpire.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\KaveriMonsoonSpire.exe"; Description: "{cm:LaunchProgram,Kaveri Monsoon Spire}"; Flags: nowait postinstall skipifsilent
