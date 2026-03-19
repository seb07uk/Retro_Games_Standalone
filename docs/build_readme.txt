================================================================================
  RETRO GAMES PACK v4.0.0 — BUILD DOCUMENTATION
  polsoft.ITS(tm) Group  |  (c) 2026 Sebastian Januchowski
================================================================================

QUICK START
-----------
1. Place all files in the same folder:
     retro_games_standalone.py
     RetroGamesPack.spec
     version_info.txt
     ico.ico
     build.bat
     [optional: *_plugin.py or *_plugin.exe]

2. Double-click build.bat   (or run from CMD: build.bat)

3. Find your EXE at:  dist\RetroGamesPack.exe


REQUIREMENTS
------------
  - Windows 10 / 11  (64-bit)
  - Python 3.9 or newer          https://www.python.org/downloads/
    * Check "Add Python to PATH" during installation
  - Internet connection (first build only — to download PyQt6 + PyInstaller)
  - UPX (optional, reduces exe size ~30%)  https://upx.github.io/


FILE INVENTORY
--------------
  retro_games_standalone.py   Main application source
  RetroGamesPack.spec         PyInstaller build specification
  version_info.txt            Windows VERSIONINFO resource (auto-generated)
  ico.ico                     Application icon (14 sizes: 8x8 .. 256x256)
  build.bat                   Build automation script (this runner)
  build_readme.txt            This file

  [optional]
  *_plugin.py                 Python game plugins (auto-detected at runtime)
  *_plugin.exe                Native EXE game plugins (auto-detected at runtime)


OUTPUT STRUCTURE
----------------
  dist\
    RetroGamesPack.exe        Standalone portable executable
    ico.ico                   Icon (for desktop shortcut)
    *_plugin.py               Plugin files (copied from source dir)
    *_plugin.exe              Plugin files (copied from source dir)

  build\                      Intermediate build artifacts (safe to delete)


PORTABLE DEPLOYMENT
-------------------
Copy the entire  dist\  folder to any Windows machine.
No installation, no registry changes, no admin rights required.

The application stores user data (hi-scores, settings) in:
  %USERPROFILE%\.retro_games\
    highscores.json            Main game hi-scores
    highscores_race.json       Race Pack plugin hi-scores
    plugins\                   Additional user plugin folder
    ipc\                       EXE plugin IPC files (auto-created)


PLUGIN SYSTEM
-------------
Retro Games Pack supports two plugin formats:

  1. Python plugins (*_plugin.py)
     - Place next to RetroGamesPack.exe
     - Auto-loaded at startup
     - Must export: PLUGIN_META, PLUGIN_GAMES, PLUGIN_ICONS, PLUGIN_HINTS

  2. Native EXE plugins (*_plugin.exe)
     - Place next to RetroGamesPack.exe
     - Must respond to:  plugin.exe --meta   (returns JSON on stdout)
     - IPC protocol via files in %USERPROFILE%\.retro_games\ipc\
     - Score file: <ipc_dir>\<game_id>_score.json
       {"score": 1234, "done": false}
     - Pause file: <ipc_dir>\<game_id>_pause.json
       {"paused": true}


VERSION INFO FIELDS  (version_info.txt)
----------------------------------------
  Field              Value
  -----------------  ------------------------------------------
  FileVersion        4.0.0.0
  ProductVersion     4.0.0.0
  CompanyName        polsoft.ITS(tm) Group
  FileDescription    Retro Games Pack - 17 Classic Arcade Games
  OriginalFilename   RetroGamesPack.exe
  ProductName        Retro Games Pack
  LegalCopyright     (c) 2026 Sebastian Januchowski & polsoft.ITS(tm)
  InternalName       RetroGamesPack

  Language: 0x0409 (English US)  |  Codepage: 0x04B0 (Unicode UTF-16LE)


SPEC FILE OPTIONS  (RetroGamesPack.spec)
-----------------------------------------
  console=False         GUI app — no black CMD window
  onefile=True          Single portable .exe (via EXE with binaries+datas)
  upx=True              Enable UPX compression (install UPX to activate)
  icon=ico.ico          14-size icon embedded in the EXE resource
  version=...           Windows VERSIONINFO embedded in EXE properties
  manifest=...          DPI awareness v2 + modern visual styles

  UPX exclusions (must NOT be compressed or Qt crashes):
    qwindows.dll, qwindowsvistastyle.dll
    Qt6Core.dll, Qt6Gui.dll, Qt6Widgets.dll

  Excluded packages (reduce exe size):
    matplotlib, numpy, pandas, scipy, PIL, tkinter,
    unittest, email, html, http, urllib, xml, ...


TROUBLESHOOTING
---------------
Problem:  "Python not found in PATH"
Fix:      Reinstall Python and check "Add Python to PATH"
          Or add manually: System Properties > Environment Variables > PATH

Problem:  PyInstaller build fails with "ModuleNotFoundError"
Fix:      pip install PyQt6 PyQt6-Qt6 PyQt6-sip
          Then re-run build.bat

Problem:  EXE crashes on startup / "platform plugin not found"
Fix:      This is a Qt plugin path issue. Make sure you built on the same
          Python/PyQt6 version you test on. Try:
            pip install --force-reinstall PyQt6
          Then rebuild.

Problem:  Antivirus flags the EXE (false positive)
Fix:      This is common with PyInstaller executables.
          Add  dist\RetroGamesPack.exe  to your AV exclusions.
          UPX-compressed executables trigger more false positives —
          set upx=False in RetroGamesPack.spec and rebuild.

Problem:  EXE is too large
Fix:      Install UPX from https://upx.github.io/ and add to PATH.
          Expected sizes:
            Without UPX: ~55-75 MB
            With UPX:    ~30-45 MB

Problem:  build.bat fails at "Cleaning" step
Fix:      Close any open Explorer windows pointing to dist\ or build\
          Some AV tools lock files in these folders. Try --no-clean flag:
            build.bat --no-clean


BUILD COMMANDS REFERENCE
-------------------------
Full clean build:
  build.bat

Skip cleaning previous output:
  build.bat --no-clean

Manual PyInstaller (same as build.bat):
  pip install PyQt6 pyinstaller
  pyinstaller --clean --noconfirm RetroGamesPack.spec

Manual one-liner (no spec file):
  pyinstaller --onefile --windowed --icon=ico.ico ^
    --version-file=version_info.txt ^
    --name=RetroGamesPack ^
    retro_games_standalone.py


================================================================================
  polsoft.ITS(tm) Group  |  polsoft.its@fastservice.com
  https://github.com/seb07uk
================================================================================
