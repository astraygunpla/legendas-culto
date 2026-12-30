[Setup]
AppId=LegendasDoCulto
AppName=Legendas do Culto
AppVersion=0.1.0
VersionInfoVersion=0.1.0.0
DefaultDirName={localappdata}\Programs\Legendas do Culto
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
DisableProgramGroupPage=yes
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
OutputDir=..\dist
OutputBaseFilename=Legendas-do-Culto-0.1.0-Windows-x64
UninstallDisplayIcon={app}\LegendasDoCulto.exe

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "..\runtime\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Legendas do Culto"; Filename: "{app}\LegendasDoCulto.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Legendas do Culto"; Filename: "{app}\LegendasDoCulto.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\LegendasDoCulto.exe"; Description: "Abrir Legendas do Culto e preparar os modelos"; Flags: postinstall nowait skipifsilent
