#define MyAppVersion GetEnv("APP_VERSION")
#if MyAppVersion == ""
  #define MyAppVersion "0.0.0"
#endif

[Setup]
AppName=BiyoVes
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\BiyoVes
DefaultGroupName=BiyoVes
OutputDir=dist\installer
OutputBaseFilename=BiyoVesSetup
Compression=lzma
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin

[Files]
Source: "dist\BiyoVes.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\BiyoVes"; Filename: "{app}\BiyoVes.exe"
Name: "{commondesktop}\BiyoVes"; Filename: "{app}\BiyoVes.exe"

[Run]
Filename: "{app}\BiyoVes.exe"; Description: "BiyoVes'i başlat"; Flags: nowait postinstall skipifsilent
