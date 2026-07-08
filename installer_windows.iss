; Inno Setup Script for Ghép Nhãn Vận Chuyển
; Download Inno Setup 6 from: https://jrsoftware.org/isinfo.php
; Open this file in Inno Setup Compiler and click Build

[Setup]
AppName=Ghep Nhan Van Chuyen
AppVersion=1.0.0
AppPublisher=Label Merger
DefaultDirName={autopf}\GhepNhanVanChuyen
DefaultGroupName=Ghep Nhan Van Chuyen
OutputDir=dist\installer
OutputBaseFilename=GhepNhanVanChuyen-Setup-1.0.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayName=Ghep Nhan Van Chuyen

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "dist\GhepNhanVanChuyen.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Ghep Nhan Van Chuyen"; Filename: "{app}\GhepNhanVanChuyen.exe"
Name: "{group}\Uninstall Ghep Nhan Van Chuyen"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Ghep Nhan Van Chuyen"; Filename: "{app}\GhepNhanVanChuyen.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\GhepNhanVanChuyen.exe"; Description: "Launch Ghep Nhan Van Chuyen"; Flags: nowait postinstall skipifsilent
