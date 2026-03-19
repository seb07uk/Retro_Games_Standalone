# -*- mode: python ; coding: utf-8 -*-
#
# PyInstaller spec — Retro Games Pack v4.0.0
# Generates a single-file portable Windows executable.
#
# Usage:
#   pyinstaller RetroGamesPack.spec
#
# Output:
#   dist\RetroGamesPack.exe   (standalone portable, no installer needed)
#
# Author  : Sebastian Januchowski
# Company : polsoft.ITS™ Group
# © 2026  All rights reserved.

import sys
import os
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
HERE      = Path(SPECPATH)          # directory containing this .spec file
MAIN_PY   = HERE / 'retro_games_standalone.py'
ICO_FILE  = HERE / 'ico.ico'

# ── Hidden imports required by PyQt6 ──────────────────────────────────────────
# PyInstaller sometimes misses these Qt platform / style plugins.
HIDDEN = [
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.sip',
    # Qt platform plugin loader (Windows: qwindows.dll)
    'PyQt6.Qt6.plugins.platforms',
    # Image format plugins (PNG / ICO needed for icons)
    'PyQt6.Qt6.plugins.imageformats',
    # Style plugin
    'PyQt6.Qt6.plugins.styles',
]

# ── Data files bundled into the exe ───────────────────────────────────────────
# Format: (source_glob_or_path, dest_folder_inside_exe)
DATAS = []

# Bundle the application icon so it is accessible at runtime via __file__
if ICO_FILE.exists():
    DATAS.append((str(ICO_FILE), '.'))

# Bundle any plugin files found next to the script
for plug in HERE.glob('*_plugin.py'):
    DATAS.append((str(plug), '.'))

# ── Analysis ──────────────────────────────────────────────────────────────────
a = Analysis(
    [str(MAIN_PY)],
    pathex=[str(HERE)],
    binaries=[],
    datas=DATAS,
    hiddenimports=HIDDEN,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Trim unused heavy packages to reduce exe size
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'tkinter',
        'unittest',
        'email',
        'html',
        'http',
        'urllib',
        'xml',
        'xmlrpc',
        'pydoc',
        'doctest',
        'difflib',
        'ftplib',
        'imaplib',
        'poplib',
        'smtplib',
        'telnetlib',
        'turtle',
        'curses',
        'test',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# ── PYZ archive (compressed Python bytecode) ──────────────────────────────────
pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=None,
)

# ── EXE — one-file portable build ─────────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],

    # ── Identity ────────────────────────────────────────────────────────────
    name='RetroGamesPack',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,

    # ── Windows-specific ────────────────────────────────────────────────────
    # icon: multi-resolution .ico file (8×8 … 256×256)
    icon=str(ICO_FILE) if ICO_FILE.exists() else None,

    # version_info: Windows VERSIONINFO resource (FileVersion, ProductName…)
    version='version_info.txt',

    # console=False → no black CMD window (GUI app)
    console=False,

    # upx=True → compress with UPX if available (reduces size ~30%)
    upx=True,
    upx_exclude=[
        # Never compress Qt platform plugins — they crash when UPX-packed
        'qwindows.dll',
        'qwindowsvistastyle.dll',
        'Qt6Core.dll',
        'Qt6Gui.dll',
        'Qt6Widgets.dll',
    ],

    # onefile portable executable
    runtime_tmpdir=None,

    # manifest: request DPI-aware, modern visual styles
    uac_admin=False,
    uac_uiaccess=False,

    # Embed a Windows application manifest (DPI awareness + common controls v6)
    manifest="""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
  <assemblyIdentity
    name="RetroGamesPack"
    processorArchitecture="amd64"
    version="4.0.0.0"
    type="win32"/>
  <description>Retro Games Pack by polsoft.ITS</description>
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v3">
    <security>
      <requestedPrivileges>
        <requestedExecutionLevel level="asInvoker" uiAccess="false"/>
      </requestedPrivileges>
    </security>
  </trustInfo>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1">
    <application>
      <!-- Windows 10 / 11 -->
      <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/>
      <!-- Windows 8.1 -->
      <supportedOS Id="{1f676c76-80e1-4239-95bb-83d0f6d0da78}"/>
      <!-- Windows 8 -->
      <supportedOS Id="{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}"/>
      <!-- Windows 7 -->
      <supportedOS Id="{35138b9a-5d96-4fbd-8e2d-a2440225f93a}"/>
    </application>
  </compatibility>
  <application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
      <!-- Per-monitor DPI awareness v2 (Windows 10 1703+) -->
      <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">
        PerMonitorV2
      </dpiAwareness>
      <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">
        True/PM
      </dpiAware>
    </windowsSettings>
  </application>
  <dependency>
    <dependentAssembly>
      <!-- Enable modern visual styles (themed controls) -->
      <assemblyIdentity
        type="win32"
        name="Microsoft.Windows.Common-Controls"
        version="6.0.0.0"
        processorArchitecture="*"
        publicKeyToken="6595b64144ccf1df"
        language="*"/>
    </dependentAssembly>
  </dependency>
</assembly>""",
)
