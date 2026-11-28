; Inno Setup script - builds MACAddressFetcher_Setup.exe
; Requires: dist\MACAddressFetcher.exe (built by build.bat / PyInstaller)

#define MyAppName      "MAC Address Fetcher"
#define MyAppVersion   "1.0.0"
#define MyAppPublisher "Micro Integrated Semiconductor Systems Pvt. Ltd."
#define MyAppURL       "https://www.3dbharat.com"
#define MyAppExeName   "MACAddressFetcher.exe"
#define MyRegKey       "SOFTWARE\Micro Integrated Semiconductor Systems\MAC Address Fetcher"

[Setup]
AppId={{8F3A2C71-4B6D-4E59-A1C3-7D52E9B04F18}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppCopyright=Copyright (c) 2026 {#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE.txt
OutputDir=..\installer_output
OutputBaseFilename=MACAddressFetcher_Setup
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Setup
VersionInfoVersion={#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "..\dist\{#MyAppExeName}";               DestDir: "{app}"; Flags: ignoreversion
Source: "..\config.ini";                          DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist
Source: "..\LICENSE.txt";                         DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md";                           DestDir: "{app}"; Flags: ignoreversion
Source: "..\registry\MACAddressFetcher.reg";      DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}";       Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKLM; Subkey: "{#MyRegKey}"; Flags: uninsdeletekey
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "Company";     ValueData: "{#MyAppPublisher}"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "ProductName"; ValueData: "{#MyAppName}"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "Version";     ValueData: "{#MyAppVersion}"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "ConfigFile";  ValueData: "{app}\config.ini"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "LicenseFile"; ValueData: "{app}\LICENSE.txt"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "Website";     ValueData: "{#MyAppURL}"
Root: HKLM; Subkey: "{#MyRegKey}"; ValueType: string; ValueName: "CookieName";   ValueData: "mac_address"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
