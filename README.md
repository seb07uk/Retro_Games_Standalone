# 🕹️ Retro Games Pack v4.0

> **A standalone desktop application featuring 17 classic retro games — built with PyQt6 and compiled to a native Windows executable.**

---

## 📋 Table of Contents

- [About the Application](#-about-the-application)
- [Games Included](#-games-included)
- [Installation & Running](#-installation--running)
- [Building the EXE](#-building-the-exe)
- [Cartridge Plugin System](#-cartridge-plugin-system)
  - [What is the Cartridge Slot?](#what-is-the-cartridge-slot)
  - [Plugin File Locations](#plugin-file-locations)
  - [Writing a Python Plugin](#writing-a-python-plugin)
  - [Writing an EXE Plugin](#writing-an-exe-plugin)
  - [Plugin Metadata Reference](#plugin-metadata-reference)
  - [High Score Storage for Plugins](#high-score-storage-for-plugins)
- [Application Structure](#-application-structure)
- [High Score System](#-high-score-system)
- [Theming](#-theming)
- [Author & License](#-author--license)

---

## 🎮 About the Application

**Retro Games Pack** is a fully self-contained desktop application that bundles 17 classic arcade and board games into a single window with a polished, retro-styled GUI. It is distributed as a compiled **Windows `.exe`** file — no Python installation, no dependencies, no setup required for end users. Just double-click and play.

The application is built in Python using **PyQt6** for the graphical interface, with every game rendered through custom `QPainter`-based drawing logic. The UI features a main menu with animated tile navigation, a built-in high score manager, and a dedicated **Cartridge Slot** page for loading external game plugins at runtime.

Key technical highlights:

- Single-file Python source (compiled to a standalone `.exe` via PyInstaller)
- Embedded application icon (base64-encoded ICO, no external files needed)
- HiDPI-aware rendering (`Qt.HighDpiScaleFactorRoundingPolicy.PassThrough`)
- Per-game high score persistence (`~/.retro_games/highscores.json`)
- Extensible plugin architecture — load new games without recompiling the main application

---

## 🎯 Games Included

The following 17 games are built directly into the executable:

| # | Game | ID | Description |
|---|------|----|-------------|
| 1 | **Snake** | `snake` | Classic snake — eat, grow, don't bite yourself |
| 2 | **Tetris** | `tetris` | Falling tetrominoes, clear lines to score |
| 3 | **Pong** | `pong` | Single-player Pong against an AI paddle |
| 4 | **Saper** | `mines` | Minesweeper — reveal tiles, avoid the mines |
| 5 | **Breakout** | `breakout` | Smash all the bricks with a ball and paddle |
| 6 | **2048** | `g2048` | Slide tiles and merge them to reach 2048 |
| 7 | **Space Invaders** | `space_inv` | Defend Earth from descending alien waves |
| 8 | **Frogger** | `frogger` | Guide your frog safely across traffic and river |
| 9 | **Flappy Bird** | `flappy` | Tap to fly, dodge the pipes |
| 10 | **Simon Says** | `simon` | Repeat the colour sequences from memory |
| 11 | **Asteroids** | `asteroids` | Shoot the tumbling rocks before they hit you |
| 12 | **Statki (Battleship)** | `battleship` | Sink the enemy fleet before they sink yours |
| 13 | **Memory** | `memory` | Flip cards and find all matching pairs |
| 14 | **Warcaby (Checkers)** | `checkers` | Traditional draughts on an 8×8 board |
| 15 | **Typing Speed** | `typing` | Race against the clock — how fast can you type? |
| 16 | **Pong 2P** | `pong2p` | Two-player Pong on one keyboard |
| 17 | **Sokoban** | `sokoban` | Push crates onto targets in this puzzle classic |

---

## 🚀 Installation & Running

### Running the compiled EXE (recommended for users)

Download `retro_games.exe` and double-click it. No installation required.

```
retro_games.exe
```

The application will create a user data directory on first launch:

```
Windows:  C:\Users\<you>\AppData\Roaming\retro_games\
Linux:    ~/.retro_games/
```

This directory stores high scores and will be scanned automatically for plugin files.

### Running from source (for developers)

**Requirements:** Python 3.10+ and PyQt6.

```bash
pip install PyQt6
python retro_games_standalone.py
```

---

## 🔧 Building the EXE

The application is designed to be compiled with **PyInstaller** into a single standalone executable. Use the `--onefile` flag to bundle everything:

```bash
pip install pyinstaller PyQt6
pyinstaller --onefile --windowed --name retro_games retro_games_standalone.py
```

The resulting `dist/retro_games.exe` contains the Python runtime, all Qt libraries, and all 17 games — no external files needed. The application icon is embedded directly in the source as a base64-encoded ICO string, so no icon file is required at compile time.

For a cleaner build with a custom version manifest (Windows only):

```bash
pyinstaller --onefile --windowed --name retro_games \
            --version-file version.txt \
            retro_games_standalone.py
```

---

## 🎰 Cartridge Plugin System

### What is the Cartridge Slot?

The **Cartridge Slot** (`🎮 CARTRIDGE` button on the main menu) is a runtime plugin system that lets you extend the application with entirely new games — without touching or recompiling the main EXE.

It works like a physical cartridge slot on a retro console: drop a plugin file into the right folder, launch the application, and the new games appear under their own named tab inside the Cartridge Slot screen. Each cartridge can contain one or more games, has its own separate high score file, and integrates fully with the existing game container and keyboard controls.

The number of loaded plugins is displayed live on the menu button: `Pluginy z grami (N załadowanych)`.

### Plugin File Locations

The application scans **two directories** at startup, in this order:

| Location | Path |
|----------|------|
| Next to the EXE | Same folder as `retro_games.exe` |
| User data folder | `~/.retro_games/plugins/` (created automatically) |

Place your plugin file in either location. File naming rules:

- Python plugins must end with `_plugin.py` — for example `arcade_plugin.py`
- EXE plugins must end with `_plugin.exe` — for example `arcade_plugin.exe`

Duplicate plugin IDs are ignored — the first one found wins.

### Writing a Python Plugin

A Python plugin is a standard `.py` file that exposes four module-level variables. The application imports it directly using `importlib`.

```python
# my_games_plugin.py

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPainter, QColor

# ── Required metadata ────────────────────────────────────────────────────────
PLUGIN_META = {
    "id":          "my_games",           # unique plugin identifier (str)
    "name":        "My Extra Games",     # display name shown in the tab
    "version":     "1.0",
    "author":      "Your Name",
    "hs_namespace": "my_games",          # used for the highscore filename
}

# ── Optional emoji icons per game ID ─────────────────────────────────────────
PLUGIN_ICONS = {
    "mygame1": "🚀",
    "mygame2": "🧩",
}

# ── Optional keyboard hint per game ID ───────────────────────────────────────
PLUGIN_HINTS = {
    "mygame1": "Arrow keys to move",
    "mygame2": "Mouse to click",
}

# ── Game classes — each must be a QWidget subclass ───────────────────────────
class MyGame1Widget(QWidget):
    GAME_ID   = "mygame1"
    GAME_NAME = "My Game 1"

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._running = False

    def start_game(self):
        self._running = True
        # start your QTimer, reset state, etc.

    def stop_game(self):
        self._running = False
        # pause timers, save state, etc.

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(self._theme["bg"]))
        # draw your game here

    def keyPressEvent(self, event):
        pass  # handle keyboard input


class MyGame2Widget(QWidget):
    GAME_ID   = "mygame2"
    GAME_NAME = "My Game 2"

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)

    def start_game(self): pass
    def stop_game(self):  pass


# ── Game list — order determines display order in the tab ─────────────────────
PLUGIN_GAMES = [
    ("mygame1", "My Game 1", MyGame1Widget),
    ("mygame2", "My Game 2", MyGame2Widget),
]
```

**Rules for game widget classes:**

- Must subclass `QWidget`
- Constructor signature: `__init__(self, theme: dict, parent=None)`
- Must implement `start_game(self)` — called when the user launches the game
- Must implement `stop_game(self)` — called when navigating away
- Class attributes `GAME_ID` (str) and `GAME_NAME` (str) are required

### Writing an EXE Plugin

An EXE plugin is a compiled executable that communicates with the main application via **JSON on stdout**. This allows plugins to be written in any language (C++, Rust, Go, C#, etc.) as long as they follow the protocol.

**Protocol:** When the main application starts, it calls your EXE with the `--meta` argument:

```
arcade_plugin.exe --meta
```

Your EXE must print a single JSON object to stdout (within 5 seconds) and exit:

```json
{
  "meta": {
    "id":           "arcade_pack",
    "name":         "Arcade Pack",
    "version":      "1.0",
    "author":       "Your Name",
    "hs_namespace": "arcade_pack"
  },
  "games": [
    { "id": "invaders2", "name": "Super Invaders" },
    { "id": "racer",     "name": "Pixel Racer" }
  ],
  "icons": {
    "invaders2": "👾",
    "racer":     "🏎️"
  },
  "hints": {
    "invaders2": "Arrow keys + Space to shoot",
    "racer":     "Left/Right to steer"
  }
}
```

**During gameplay:** When the user launches one of your EXE plugin's games, the main application starts your EXE again with the game ID as an argument and embeds its window inside the Qt game container:

```
arcade_plugin.exe invaders2
```

Your EXE should open a borderless, embeddable game window in response. The main application will reparent it using the Windows `SetParent` API (via the `ExeGameWidget` wrapper class).

**Minimum EXE plugin interface:**

| Invocation | Expected behaviour |
|------------|-------------------|
| `plugin.exe --meta` | Print JSON metadata to stdout, exit 0 |
| `plugin.exe <game_id>` | Launch the game window, stay running until killed |

### Plugin Metadata Reference

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `id` | str | ✅ | Unique plugin identifier — no spaces, lowercase |
| `name` | str | ✅ | Human-readable name shown in the Cartridge tab |
| `version` | str | ❌ | Version string (display only) |
| `author` | str | ❌ | Author name (display only) |
| `hs_namespace` | str | ❌ | Filename prefix for the high score JSON file. Defaults to `id` if omitted |

### High Score Storage for Plugins

Each plugin gets its own high score file, stored in the user data directory:

```
~/.retro_games/highscores_<hs_namespace>.json
```

The main application loads and saves this file automatically using the same migration-compatible format as the built-in games. Plugin game widgets receive `hs_loader` and `hs_saver` callbacks from the `GameContainer` wrapper — they do not need to manage file I/O directly.

To reset scores for a specific plugin, use the 🗑️ button in the High Score screen (accessible from the main menu).

---

## 🏗️ Application Structure

```
retro_games_standalone.py
│
├── APP_META              — application metadata (name, version, author, etc.)
├── DATA_DIR              — user data directory (~/.retro_games/)
│
├── Game classes          — one QWidget subclass per game (lines ~4500–8836)
│   ├── SnakeWidget
│   ├── TetrisWidget
│   ├── PongWidget
│   └── ... (17 total)
│
├── GAMES list            — master game registry [(id, name, cls), ...]
├── ICONS dict            — emoji icon per game ID
│
├── Plugin System         — runtime plugin loader (~line 4096)
│   ├── _load_py_plugin() — imports Python plugin files
│   ├── _load_exe_plugin()— launches EXE plugins with --meta
│   ├── _register_plugin()— adds plugin to global registries
│   └── _load_plugins()   — scans plugin directories at startup
│
├── UI Components
│   ├── MainWindow        — QMainWindow, QStackedWidget with 6 pages
│   ├── MenuPage          — animated tile grid (main menu)
│   ├── GameContainer     — wraps any game widget with controls & score
│   ├── CartridgeWindow   — plugin browser (tab per plugin, game buttons)
│   ├── HiScoreWindow     — high score viewer & reset UI
│   └── AboutDialog       — version info dialog
│
└── main()                — entry point (HiDPI setup → QApplication → show)
```

---

## 🏆 High Score System

High scores for the 17 built-in games are saved to:

```
~/.retro_games/highscores.json
```

The file stores a dictionary keyed by game ID, supporting multiple score formats (single value, list of top-N, etc.). A schema migration function ensures forward compatibility when scores are loaded from older versions of the application.

Plugin games use separate files: `highscores_<plugin_ns>.json` in the same directory.

---

## 🎨 Theming

The application ships with a built-in dark retro theme. The active theme dictionary is passed down to every game widget and UI component, ensuring a consistent colour palette across all games and plugin-loaded games alike.

Theme keys used by the framework include: `bg`, `fg`, `accent`, `panel`, `border`, and per-game accent colours. Plugin game widgets receive the current theme dict as the first constructor argument and should use it for all drawing operations.

---

## 👤 Author & License

| | |
|-|--|
| **Developer** | Sebastian Januchowski |
| **Company** | polsoft.ITS™ Group |
| **E-mail** | polsoft.its@fastservice.com |
| **GitHub** | https://github.com/seb07uk |
| **Copyright** | © 2026 Sebastian Januchowski & polsoft.ITS™ |
| **License** | All rights reserved |

> Redistribution or commercial use of this software or its source code without explicit written permission from the author is prohibited.
