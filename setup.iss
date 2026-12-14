[Setup]
AppId=DocTrail-e42712236-ux
AppName=DocTrail
AppVersion=1.0.0
AppPublisher=DocTrail contributors
AppPublisherURL=https://github.com/e42712236-ux/DocTrail
DefaultDirName={localappdata}\Programs\DocTrail
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputBaseFilename=DocTrail-1.0.0-Windows-x64-Setup
WizardStyle=modern
UninstallDisplayIcon={app}\DocTrail.exe
Compression=lzma2
[Files]
Source: "dist\DocTrail\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "LICENSE"; DestDir: "{app}"
[Icons]
Name: "{userprograms}\DocTrail"; Filename: "{app}\DocTrail.exe"
Name: "{userprograms}\DocTrail (RU)"; Filename: "{app}\DocTrail.exe"; Parameters: "--ru"
[Run]
Filename: "{app}\DocTrail.exe"; Description: "Launch DocTrail"; Flags: postinstall nowait skipifsilent
