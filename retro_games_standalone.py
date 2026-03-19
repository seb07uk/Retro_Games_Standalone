"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        RETRO GAMES PACK  v4.0                              ║
║                     Standalone GUI — PyQt6 Edition                         ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Gry: Snake, Tetris, Pong, Saper, Breakout, 2048, Space Invaders,          ║
║       Frogger, Flappy Bird, Simon Says, Asteroids, Statki (Battleship),    ║
║       Memory, Warcaby, Typing Speed, Pong 2P, Sokoban                      ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Programista   : Sebastian Januchowski                                      ║
║  Firma         : polsoft.ITS™ Group                                         ║
║  E-mail        : polsoft.its@fastservice.com                                ║
║  GitHub        : https://github.com/seb07uk                                 ║
║  © 2026 Sebastian Januchowski & polsoft.ITS™. All rights reserved.         ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Uruchomienie  : pip install PyQt6                                          ║
║                  python retro_games_standalone.py                           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ── Metadane aplikacji ────────────────────────────────────────────────────────
APP_META = {
    "name":        "Retro Games Pack",
    "version":     "4.0.0",
    "author":      "Sebastian Januchowski",
    "company":     "polsoft.ITS™ Group",
    "email":       "polsoft.its@fastservice.com",
    "github":      "https://github.com/seb07uk",
    "copyright":   "© 2026 Sebastian Januchowski & polsoft.ITS™",
    "description": "Pakiet 17 gier retro — standalone GUI (PyQt6)",
    "license":     "All rights reserved.",
}

import sys
import random
import json
import math as m
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QMessageBox,
    QStackedWidget, QDialog, QListWidget, QListWidgetItem, QSizePolicy,
    QTabWidget,
)
from PyQt6.QtCore import Qt, QTimer, QRect, QPoint, pyqtSignal
from PyQt6.QtGui import (
    QPainter, QColor, QFont, QPen, QBrush, QKeyEvent,
    QLinearGradient, QPainterPath, QRadialGradient, QIcon, QPixmap,
)
from PyQt6.QtCore import QSize

# ════════════════════════════════════════════════════════════════════════════
#  I18N — internacjonalizacja (EN/PL)
# ════════════════════════════════════════════════════════════════════════════
_LANG = "en"   # domyślny język: angielski

def set_lang(lang: str):
    global _LANG
    _LANG = lang if lang in ("en", "pl") else "en"

def get_lang() -> str:
    return _LANG

def tr(key: str) -> str:
    """Zwróć przetłumaczony ciąg znaków dla aktualnego języka."""
    return _TRANSLATIONS.get(_LANG, {}).get(key, _TRANSLATIONS["en"].get(key, key))

_TRANSLATIONS = {
    "en": {
        # ── Menu główne ──────────────────────────────────────────────────
        "menu_games":           "GAMES",
        "menu_games_sub":       "Choose from {n} retro games",
        "menu_hiscore":         "HI-SCORE",
        "menu_hiscore_sub":     "Best scores across all games",
        "menu_cartridge":       "CARTRIDGE",
        "menu_cartridge_sub":   "Game plugins ({n} loaded)",
        "menu_about":           "ABOUT",
        "menu_about_sub":       "About  ▪  {company}",
        "menu_help":            "HELP",
        "menu_help_sub":        "Program description and game instructions",
        # ── Nagłówki ekranów ─────────────────────────────────────────────
        "hdr_pick_btn":         "🎮  Select game  ▾",
        "hdr_hiscore":          "🏆  HALL OF FAME",
        "hdr_help":             "❓  HELP",
        "hdr_cartridge":        "🎮  CARTRIDGE SLOT",
        "hdr_about":            "About",
        # ── Przyciski nawigacji ──────────────────────────────────────────
        "btn_back":             "◀  Back",
        "btn_close":            "✕  Close",
        "btn_start":            "▶  START",
        "btn_restart":          "↺  RESTART",
        "btn_pause":            "⏸  PAUSE",
        "btn_resume":           "▶  RESUME",
        "btn_reset_scores":     "🗑  Reset scores (current tab)",
        "btn_pick_game":        "▸ SELECT GAME",
        # ── Panel boczny / status ────────────────────────────────────────
        "status_playing":       "Playing...",
        "status_paused":        "Paused",
        "side_best":            "Best",
        "side_top3":            "Top 3",
        # ── NameEntry dialog ─────────────────────────────────────────────
        "name_entry_title":     "{medal}  YOU MADE THE TOP 10!",
        "name_entry_score":     "Score: {score}   Rank: {rank}",
        "name_entry_hint":      "Enter your name (max 16 chars)...",
        "name_entry_skip":      "Skip",
        "name_entry_save":      "✓  Save",
        "name_default":         "Player",
        # ── HiScore ──────────────────────────────────────────────────────
        "hs_players":           "{n}/10 players",
        "hs_no_records":        "  No records yet — be the first!",
        "hs_tab_base":          "🎮  Retro Games",
        # ── Cartridge ────────────────────────────────────────────────────
        "cart_loaded":          "Loaded plugins: {n}",
        "cart_no_plugins":      "🔌  No plugins loaded\n\nPlace a *_plugin.py file in the app directory\nor in ~/.retro_games/plugins/",
        "cart_play":            "▶  Play",
        # ── About ────────────────────────────────────────────────────────
        "about_developer":      "Developer:",
        "about_company":        "Company:",
        "about_email":          "E-mail:",
        "about_github":         "GitHub:",
        "about_version":        "Version:",
        "about_games":          "Games count:",
        # ── Help ─────────────────────────────────────────────────────────
        "help_tab_program":     "📋 Program",
        "help_prog_title":      "▸ RETRO GAMES PACK  v4.0",
        "help_prog_desc":       "A pack of classic retro games in one app.",
        "help_prog_pyqt":       "Written in Python 3 using the PyQt6 library.",
        "help_sysreq":          "SYSTEM REQUIREMENTS",
        "help_controls_gen":    "GENERAL CONTROLS",
        "help_ctrl_p":          "  P = Pause / Resume",
        "help_ctrl_r":          "  R = Restart (after game over)",
        "help_ctrl_esc":        "  ESC = Back / Cancel (some games)",
        "help_scoring":         "SCORING & RECORDS",
        "help_scoring1":        "  Each game has its own scoring system.",
        "help_scoring2":        "  High score is saved automatically.",
        "help_scoring3":        "  Scores stored in: ~/.retro_games/highscores.json",
        "help_navigation":      "NAVIGATION",
        "help_nav1":            "  'GAMES' button — select and launch a game",
        "help_nav2":            "  'HI-SCORE' button — records table",
        "help_nav3":            "  'ABOUT' button — author information",
        "help_nav4":            "  'HELP' button — this screen",
        "help_nav5":            "  During game: ◈ button (top left) → main menu",
        # ── Opcje gier ───────────────────────────────────────────────────
        "opt_ai_level":         "AI Level:",
        "opt_difficulty":       "Difficulty:",
        "opt_easy":             "Easy",
        "opt_medium":           "Medium",
        "opt_hard":             "Hard",
        # ── Nazwy gier ───────────────────────────────────────────────────
        "game_pong2p":          "Pong 2P",
        "game_mines":           "Minesweeper",
        "game_battleship":      "Battleship",
        "game_checkers":        "Checkers",
        # ── Sterowanie gier (hints) ───────────────────────────────────────
        "hint_snake":       "WASD/Arrows\nP=pause  R=restart",
        "hint_tetris":      "Arrows/WASD\nSpace=drop  P=pause",
        "hint_pong":        "W/S or Arrows\nP=pause  R=restart",
        "hint_pong2p":      "P1:W/S  P2:↑/↓\nP=pause  R=restart",
        "hint_mines":       "LMB=reveal  RMB=flag\nArrows+Space",
        "hint_breakout":    "A/D or Arrows\nSpace=launch  P=pause",
        "hint_g2048":       "Arrows/WASD\nP=pause  R=restart",
        "hint_space":       "A/D=move  Space=shoot\nP=pause  R=restart",
        "hint_frogger":     "WASD/Arrows=jump\nP=pause  R=restart",
        "hint_flappy":      "Space/W=flap\nP=pause  R=restart",
        "hint_simon":       "Q/W/E/R or click\nP=pause  R=restart",
        "hint_asteroids":   "A/D=rotate  W=thrust\nSpace=shoot  R=restart",
        "hint_battleship":  "LMB=fire/place\nRMB=rotate  R=restart",
        "hint_memory":      "LMB=flip card\nR=restart",
        "hint_checkers":    "LMB=select/move\nEsc=cancel  R=restart",
        "hint_typing":      "Type words + Space\nP=pause  R=restart",
        "hint_sokoban":     "WASD/Arrows=move\nP=pause  R=restart",
        "hint_pacman":      "WASD/Arrows=move\nP=pause  R=restart",
        "hint_blackjack":   "H=hit  S=stand  D=double\n↑↓=bet  Enter=deal",
        "hint_connect4":    "LMB=drop token\nArrows+Space  R=restart",
        # ── Przełącznik języka ───────────────────────────────────────────
        "lang_switch":          "PL",
        "lang_tooltip":         "Switch to Polish",
        # ── Nakładki w grach ─────────────────────────────────────────────
        "ov_score":             "Score: ",
        "ov_round":             "Round: ",
        "ov_pause":             "PAUSE",
        "ov_pause_hint":        "P = resume",
        "ov_game_over":         "GAME OVER",
        "ov_restart":           "R = restart",
        "ov_result_restart":    "Score: {s}  |  R=restart",
        "ov_result_lvl":        "Score: {s}  LVL: {l}  |  R=restart",
        "ov_start_snake":       "START  |  WASD/Arrows  |  Eat apples!",
        "ov_start_tetris":      "TETRIS  |  START  |  Arrows/WASD  |  Space=drop",
        "ov_start_pong":        "PONG  |  START  |  W/S or Arrows  |  vs AI",
        "ov_start_mines":       "MINESWEEPER  |  START  |  LMB reveal  RMB flag",
        "ov_start_breakout":    "BREAKOUT  |  START  |  A/D or Arrows  |  Space=launch",
        "ov_start_2048":        "2048  |  START  |  Arrows/WASD  |  Goal: 2048!",
        "ov_start_space":       "SPACE INVADERS  |  START  |  A/D=move  |  Space=shoot",
        "ov_start_frogger":     "FROGGER  |  START  |  WASD/Arrows  |  Reach the top!",
        "ov_start_flappy":      "FLAPPY BIRD  |  START  |  Space/W=flap  |  Dodge pipes!",
        "ov_start_simon":       "SIMON SAYS  |  START  |  Q/W/E/R or click  |  Repeat!",
        "ov_start_asteroids":   "ASTEROIDS  |  START  |  A/D=rotate  W=thrust  Space=shoot",
        "ov_start_memory":      "MEMORY  |  START  |  Find all pairs!",
        "ov_start_checkers":    "CHECKERS  |  START  |  LMB=select/move  |  vs AI",
        "ov_start_typing":      "TYPING SPEED  |  START  |  Type words + Space",
        "ov_start_sokoban":     "SOKOBAN  |  START  |  WASD/Arrows  |  Push crates!",
        "ov_start_pacman":      "PAC-MAN  |  START  |  WASD / Arrows",
        "ov_start_blackjack":   "BLACKJACK  |  START  |  Goal: get close to 21",
        "ov_mines_result":      "Time: {t}s  Score: {s}  |  R=restart",
        "ov_mines_hit":         "Hit a mine!",
        "ov_simon_round":       "Round: {r}  |  Score: {s}",
        "ov_simon_over":        "Round: {r}  Score: {s}  |  R=restart",
        "ov_memory_win":        "BRAVO! 🎉",
        "ov_memory_result":     "Score: {s}  Moves: {m}  |  R=restart",
        "ov_sokoban_win":       "ALL LEVELS! 🎉",
        "ov_bankrupt":          "BUST! 💸",
    },
    "pl": {
        # ── Menu główne ──────────────────────────────────────────────────
        "menu_games":           "GRY",
        "menu_games_sub":       "Wybierz spośród {n} gier retro",
        "menu_hiscore":         "HI-SCORE",
        "menu_hiscore_sub":     "Najlepsze wyniki we wszystkich grach",
        "menu_cartridge":       "CARTRIDGE",
        "menu_cartridge_sub":   "Pluginy z grami ({n} załadowanych)",
        "menu_about":           "O PROGRAMIE",
        "menu_about_sub":       "O programie  ▪  {company}",
        "menu_help":            "POMOC",
        "menu_help_sub":        "Opis programu i instrukcja każdej gry",
        # ── Nagłówki ekranów ─────────────────────────────────────────────
        "hdr_pick_btn":         "🎮  Wybierz grę  ▾",
        "hdr_hiscore":          "🏆  HALL OF FAME",
        "hdr_help":             "❓  POMOC",
        "hdr_cartridge":        "🎮  CARTRIDGE SLOT",
        "hdr_about":            "O programie",
        # ── Przyciski nawigacji ──────────────────────────────────────────
        "btn_back":             "◀  Wróć",
        "btn_close":            "✕  Zamknij",
        "btn_start":            "▶  START",
        "btn_restart":          "↺  RESTART",
        "btn_pause":            "⏸  PAUZA",
        "btn_resume":           "▶  WZNÓW",
        "btn_reset_scores":     "🗑  Resetuj rekordy (bieżąca zakładka)",
        "btn_pick_game":        "▸ WYBIERZ GRĘ",
        # ── Panel boczny / status ────────────────────────────────────────
        "status_playing":       "Granie...",
        "status_paused":        "Pauza",
        "side_best":            "Rekord",
        "side_top3":            "Top 3",
        # ── NameEntry dialog ─────────────────────────────────────────────
        "name_entry_title":     "{medal}  WCHODZISZ DO TOP 10!",
        "name_entry_score":     "Wynik: {score}   Miejsce: {rank}",
        "name_entry_hint":      "Wpisz swoje imię (max 16 znaków)...",
        "name_entry_skip":      "Pomiń",
        "name_entry_save":      "✓  Zapisz",
        "name_default":         "Gracz",
        # ── HiScore ──────────────────────────────────────────────────────
        "hs_players":           "{n}/10 graczy",
        "hs_no_records":        "  Brak rekordów — zagraj jako pierwszy!",
        "hs_tab_base":          "🎮  Retro Games",
        # ── Cartridge ────────────────────────────────────────────────────
        "cart_loaded":          "Załadowane pluginy: {n}",
        "cart_no_plugins":      "🔌  Brak załadowanych pluginów\n\nUmieść plik *_plugin.py w katalogu aplikacji\nlub w ~/.retro_games/plugins/",
        "cart_play":            "▶  Graj",
        # ── About ────────────────────────────────────────────────────────
        "about_developer":      "Programista:",
        "about_company":        "Firma:",
        "about_email":          "E-mail:",
        "about_github":         "GitHub:",
        "about_version":        "Wersja:",
        "about_games":          "Liczba gier:",
        # ── Help ─────────────────────────────────────────────────────────
        "help_tab_program":     "📋 Program",
        "help_prog_title":      "▸ RETRO GAMES PACK  v4.0",
        "help_prog_desc":       "Pakiet 17 klasycznych gier retro w jednej aplikacji.",
        "help_prog_pyqt":       "Napisany w Python 3 z użyciem biblioteki PyQt6.",
        "help_sysreq":          "WYMAGANIA SYSTEMOWE",
        "help_controls_gen":    "OGÓLNE STEROWANIE",
        "help_ctrl_p":          "  P = Pauza / Wznów grę",
        "help_ctrl_r":          "  R = Restart (po zakończeniu gry)",
        "help_ctrl_esc":        "  ESC = Powrót / Anuluj (w niektórych grach)",
        "help_scoring":         "PUNKTACJA I REKORDY",
        "help_scoring1":        "  Każda gra ma własny system punktacji.",
        "help_scoring2":        "  Rekord jest zapisywany automatycznie po zakończeniu.",
        "help_scoring3":        "  Wyniki przechowywane w: ~/.retro_games/highscores.json",
        "help_navigation":      "NAWIGACJA",
        "help_nav1":            "  Przycisk 'GRY' — wybierz i uruchom grę",
        "help_nav2":            "  Przycisk 'HI-SCORE' — tabela rekordów",
        "help_nav3":            "  Przycisk 'O PROGRAMIE' — informacje o autorze",
        "help_nav4":            "  Przycisk 'POMOC' — ten ekran",
        "help_nav5":            "  W trakcie gry: przycisk ◈ (lewy górny) → menu startowe",
        # ── Opcje gier ───────────────────────────────────────────────────
        "opt_ai_level":         "Poziom AI:",
        "opt_difficulty":       "Trudność:",
        "opt_easy":             "Łatwy",
        "opt_medium":           "Średni",
        "opt_hard":             "Trudny",
        # ── Nazwy gier ───────────────────────────────────────────────────
        "game_pong2p":          "Pong 2 Graczy",
        "game_mines":           "Saper",
        "game_battleship":      "Statki",
        "game_checkers":        "Warcaby",
        # ── Sterowanie gier (hints) ───────────────────────────────────────
        "hint_snake":       "WASD/Strzałki\nP=pauza  R=restart",
        "hint_tetris":      "Strzałki/WASD\nSpacja=drop  P=pauza",
        "hint_pong":        "W/S lub Strzałki\nP=pauza  R=restart",
        "hint_pong2p":      "G1:W/S  G2:↑/↓\nP=pauza  R=restart",
        "hint_mines":       "LPM=odkryj  PPM=flaga\nStrzałki+Spacja",
        "hint_breakout":    "A/D lub Strzałki\nSpacja=launch  P=pauza",
        "hint_g2048":       "Strzałki/WASD\nP=pauza  R=restart",
        "hint_space":       "A/D=ruch  Spacja=strzał\nP=pauza  R=restart",
        "hint_frogger":     "WASD/Strzałki=skok\nP=pauza  R=restart",
        "hint_flappy":      "Spacja/W=skrzydła\nP=pauza  R=restart",
        "hint_simon":       "Q/W/E/R lub klik\nP=pauza  R=restart",
        "hint_asteroids":   "A/D=obrót  W=silnik\nSpacja=strzał  R=restart",
        "hint_battleship":  "LPM=strzał/postaw\nPPM=obróć  R=restart",
        "hint_memory":      "LPM=odkryj kartę\nR=restart",
        "hint_checkers":    "LPM=wybierz/ruch\nEsc=anuluj  R=restart",
        "hint_typing":      "Pisz słowa + Spacja\nP=pauza  R=restart",
        "hint_sokoban":     "WASD/Strzałki=ruch\nP=pauza  R=restart",
        "hint_pacman":      "WASD/Strzałki=ruch\nP=pauza  R=restart",
        "hint_blackjack":   "H=hit  S=stand  D=double\n↑↓=zakład  Enter=deal",
        "hint_connect4":    "LPM=wrzuć żeton\nStrzałki+Spacja  R=restart",
        # ── Przełącznik języka ───────────────────────────────────────────
        "lang_switch":          "EN",
        "lang_tooltip":         "Przełącz na angielski",
        # ── Nakładki w grach ─────────────────────────────────────────────
        "ov_score":             "Wynik: ",
        "ov_round":             "Runda: ",
        "ov_pause":             "PAUZA",
        "ov_pause_hint":        "P = wznów",
        "ov_game_over":         "GAME OVER",
        "ov_restart":           "R = restart",
        "ov_result_restart":    "Wynik: {s}  |  R=restart",
        "ov_result_lvl":        "Wynik: {s}  LVL: {l}  |  R=restart",
        "ov_start_snake":       "START  |  WASD/Strzałki  |  Jedz jabłka!",
        "ov_start_tetris":      "TETRIS  |  START  |  Strzałki/WASD  |  Spacja=drop",
        "ov_start_pong":        "PONG  |  START  |  W/S lub Strzałki  |  vs AI",
        "ov_start_mines":       "SAPER  |  START  |  LPM odkryj  PPM flaga",
        "ov_start_breakout":    "BREAKOUT  |  START  |  A/D lub Strzałki  |  Spacja=launch",
        "ov_start_2048":        "2048  |  START  |  Strzałki/WASD  |  Cel: kafelek 2048!",
        "ov_start_space":       "SPACE INVADERS  |  START  |  A/D=ruch  |  Spacja=strzał",
        "ov_start_frogger":     "FROGGER  |  START  |  WASD/Strzałki  |  Dotrzej na górę!",
        "ov_start_flappy":      "FLAPPY BIRD  |  START  |  Spacja/W=skrzydła  |  Omij rury!",
        "ov_start_simon":       "SIMON SAYS  |  START  |  Q/W/E/R lub klik  |  Powtarzaj!",
        "ov_start_asteroids":   "ASTEROIDS  |  START  |  A/D=obrót  W=silnik  Spacja=strzał",
        "ov_start_memory":      "MEMORY  |  START  |  Znajdź wszystkie pary!",
        "ov_start_checkers":    "WARCABY  |  START  |  LPM=wybierz/ruch  |  vs AI",
        "ov_start_typing":      "TYPING SPEED  |  START  |  Pisz słowa i wciskaj Spację",
        "ov_start_sokoban":     "SOKOBAN  |  START  |  WASD/Strzałki  |  Pchnij skrzynie!",
        "ov_start_pacman":      "PAC-MAN  |  START  |  WASD / Strzałki",
        "ov_start_blackjack":   "BLACKJACK  |  START  |  Cel: zbliż się do 21",
        "ov_mines_result":      "Czas: {t}s  Wynik: {s}  |  R=restart",
        "ov_mines_hit":         "Trafiłeś na minę!",
        "ov_simon_round":       "Runda: {r}  |  Wynik: {s}",
        "ov_simon_over":        "Runda: {r}  Wynik: {s}  |  R=restart",
        "ov_memory_win":        "BRAWO! 🎉",
        "ov_memory_result":     "Wynik: {s}  Ruchy: {m}  |  R=restart",
        "ov_sokoban_win":       "WSZYSTKIE POZIOMY! 🎉",
        "ov_bankrupt":          "BANKRUT! 💸",
    },
}

# ── Wbudowana ikona ICO (base64) — polsoft.ITS™ ─────────────────────────────
_ICO_B64 = (
    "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"
    "n333dOXXj56tvP/98/efrfj+8bP+H374pffuN086/vjJg5yrH9+xHO7xb3P9+k2r6x/f3/bm7qEn"
    "S3rWMnVqE9mZJSQl5JKcWkp6+hTS0p6nnMnpVWRMriIpqZyU5AoyJ1eRlV5JVmo5uWkVZE8qZfvG"
    "HRwpK2d7USG9JeW0FFVTlTeV3Iwq0lIqSEmpJCt3Oq2zl7Ft5+knZ87f3nz48CmL4V6/is+/uhd6"
    "54uH39Y3zGf0aAMkSUKSRqAujWGyuYeQJCMkSYaishOSZI+quidqqj5EjJ+Al0M4+mMCken4Y67m"
    "joOKE77mQWxqbhU/akngrAMBFjyMd+d2ZiB/KI7lUHkqr8nj6a6soKi0ATOZO9Mbezlz/ta9dy9c"
    "Cx7u9y85ePyi1dD5Ww8zssv/Ka6GoooxKqpm6Bu58d7pIdHe3iNS06sYYxROSd4MjPVD0TeNpziz"
    "hAkhmVjIEgnyyiLCMYEgHU9KY3PoTEvlgLLETYsxPPQ0hxhXyAuG1lRYNgWWF8P7J1m46hBe/nmo"
    "qVsiz5/BhSufP7x69eNf/5M6MfTxnta2FS/k5WWzRVjCFCEp6GLu6M/rm3aKsopGdu7cLw6eOi+2"
    "VjSIy8uWCUfriejbydGzziM2ZzERcQ0EOyWT4hBFjqU3DW4+TAiMeHFMHSVF7NTUCNIZTYbMkAZv"
    "e1anh7C/JJY7x94RcZNbsbKfRGBoIerq5izq3cTFq5/vHO75P/Lddz9Ynjn3x59MzZxffPPuQVmM"
    "tY2kdcYs0ZyQKfbsOSj6+teJM6eHRN2U6bTlV4mkCTnCLrAKfZ8GjIPbKZ61nfjUdrJ9Uun0C2LA"
    "y46dfjK6yoqFupY2qiqjUFBQY5SyKsqKyihKI1Aa8XylJVLG+4vSyXUY2sZjYRuLtaUf5hYebN19"
    "9ueDB89aDfd9iQePfs7fueckkqSKpGiKpGyBJJnSKy8W++d0iPxJOcQ5+IicopmiITqMyz2TsHbK"
    "wDSwFc/SbTRvu4ZPRAvTJ8pZGJHIuSw7Hs5W4O8DXkybUiaUlMegpWdNbqaHCPQfL8KCxhPm546T"
    "hRUyfU387M1Z276YOLswHE38cLANQpLUmd+zhbcOXMgb7vsSH37617lNs3pfFPB29hJWluOQ1Fww"
    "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"
    "YrrWLqBr//lU9ptLZd/31LnP7EZS5bv0U9Ecujamc+nafx7d+s+jaz9VOp9utSqa15hW1S6gaoCK"
    "FlI9cOGH/AKqP6Sq33btP/dD/XlUDZj/vk7tPKoHzqfbAFXZe6oetIDqgarfzKVd9TTKuk0lrXgk"
    "4am9CWrSg9iMPrRsV/djde3c6VOnrv/7xpZ/GtMXbLXrN3JZaceeM+cXd558Jrts9IOctmP/yms/"
    "4Xle+YQXKsppV/8iu+24F1llY19klI5+kVE6pjFNLx31Ir1kVGM+s/X7sv9Kma0/1G39/nxW2Zjn"
    "WWWN6YvstmOfZ7cd9zyn7bgXKlJdP7vN2BfZbd6nqnu9P35PWY005j2pfv8/UlX56BcZreuepxUP"
    "+zO37ZhfW5aPvVXUccL+ih7TJ1cPmptbX7/S4uPn/v8sFi48bNJ/2BwXlWFi+KRlXnX1K70H1630"
    "Hly/0nvMpLWNx/93Wt9Iqjr/tVxVX0XDP6T/z7Tl/3Y8acYWr7qp673r/ws1XnPqh2tPXfl/La9f"
    "6T18zHyvuokLnfvVLbTct2+fzsfP9S/+xb/4F//iX/yLf/Ev/sW/+Bf/4l/8i3/x/1P8H4Gl7god"
    "tFsNAAAAAElFTkSuQmCCiVBORw0KGgoAAAANSUhEUgAAAIAAAACACAYAAADDPmHLAAAABGdBTUEA"
    "ALGPC/xhBQAAAAlwSFlzAAAOwwAADsMBx2+oZAAAh6RJREFUeF7s/WVwHEkT7422mJmZmZlZtiSL"
    "LLDMzMzMzMzMzMzMzOy1vbZ312tmVv7emPEeuBv34+Nz3nvjyYiM6u7paY06/5WVlZmVpSj/pf/S"
    "f+m/9F/6L/2X/kv/pf/Sf+m/9F/6L/2X/kv/pf/Sf+m/9F/6L/0aGjt2rNHhnTsdzp274v/kwZPw"
    "P//8M+bu3buJv93+LeXB3QfpDx48Tn/84K+Mxw8e/+THjzMfP/zJfz3+K/PJwydZKn74T/v0ydOs"
    "J78/yX7y5Gn20/8v/P9x/emL7BdPn2a/ePoi++kfT6uoWHWsPn/yNPv50+dZKlYd/8/rT39e//m9"
    "n895/vTpP/c8zX7+/HnW8ydPf/LP61lPHz7JUv9u9f/wIOPBgwfp9+/fT1X9n38+ehRz586diIun"
    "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"
    "ge8vad59sq5t37rW7qG8FSvW+k2/dv8v0ds7KG7p2quu79ip7+jYE9vde9jQs+mIkXHNpiFjZ+9I"
    "/KR+hNfX9R6NX9MzalrXOxLPbFNpmZ2RpWF2Fj+Vj8nuLY/z5bLwmp4hY++Wxw2Tccf5eBbu2Tap"
    "85LXj/P5vor7b7jpa/q6PtYOVvdkuLfvaDxjz7aHbdk22Z6O7j2x7b2DYSt69yurqtb6nD07z3n6"
    "tXHAAQcccMABBxxwwAEHHHDAAQcccMABBxxwwAEHHHDAAQcccMCB/wX+DsSln+TE9gGmAAAAAElF"
    "TkSuQmCCiVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAYAAABccqhmAAAABGdBTUEAALGPC/xhBQAA"
    "AAlwSFlzAAAOwwAADsMBx2+oZAAA/7JJREFUeF7s/QV0HFfTLgrPaBg1LI1GODMaMTMzsy0zMzOj"
    "zMwYMzuJEye249hO7MQxM8YMsswMsi3juJ67uuUk7+dzz13n/v/9Id9RrfWs3dw9013Prl27dm0O"
    "p07qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7q"
    "pE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7q"
    "pE7qpE7qpE7qpE7qpE7qpE7qpE7qpE7q5P9xEc+dMEG7bds2123btgXv3bs35cqVK1mXz1/Ov3z5"
    "Wr1z5y40OXv2fPMTR0+0PXH0VMczJ890PXvqXPezp8/1OHf2XI+L5y/3vHLhSu+LF6/0unThSp+L"
    "55nyUu9L5y71vXzuYr/LFy/3u3rxcr9L5y70vXjucr/L5y/3v3r5ar/P6H/54uX+ly9e7Xfx/OUB"
    "lxlcvMrs73/t8rUBLK5cG3jtSuXA2pLFoOtXrg++dqVy0PUrNwYzy5XXKgdduXSFXWZw48qNwZVX"
    "KgdVXqsaeOnC9cFXLtWC3X/95uDrV28MqaqsGnTj+o3BN6/fHHzzxs3Btcs3hjC4cfX6UHb5Ru2+"
    "2zdu/LV/cNW1qkFV1yoHVVVWDayqrBrAlLeYZWbbtapBd2/dHXi36vag2vNuDr5VdWvArcoqBgPv"
    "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"
    "V/iGXmvvF2eaes68s6d14qkiR2PlF75gWrP0AJP4fOGuXGvtDneNv7m+/eSTjd1n3mjuOffTpv3n"
    "rrX1PznfHriA9sBFdAUvoWv4GfQcuIyekSvoOXAF3cOXuew58CyXXcHL6Aw+g67hy+geViTlg3QA"
    "ES/zNNlRXVUvdKrNJVGu2pAPJRbF5zZDl9ChkNIqF3XChnwROwKX0Enk8S+jPfA0OgJP31GPJMVQ"
    "20Wx1HaJvGgL13O7K6JdCvl43EGl3TReND7KmKl2NI4L5VQ2otj8Ad7ua3FMRD1RRjEuo3fkCnoP"
    "XBHyIPkjner/Crp5Wv38lM8oSGNxAW0D59E5dOFWx/BTU029567tbT31m/qOU/+yp/Xhb9Q2Hjnl"
    "qR1sL3G05plM6XLC/z+AMSHBfnf5vqH1ZVXN20tdbTvKa3pyauuD2XWtB/KaOsfNLe0TlvrGg7Z9"
    "vlFrc+c4Z0PLmGV340Fbg2/c3tg6ZmvrPWZu6zxmrm8dsxFJR2z2jdvr28YKGnyj9obmUXtj60Fb"
    "fSv5Ej4aO8ZsjR0TtgW/vnG76pP76hjjtpQm2dg6YWv2HbM2tI9ZGtonLJTe5ztmbemesLR0n7A0"
    "dR4zEylNrG8bNze1jZtF+QQvb+46kd/We4rbtCtU63b2nzK39Z9eqM/71XvK7Os9aW3ve8TSrVD1"
    "xcu6TuS39wl7kuSDbAWVGH2PWMhHR/dxG0lf7zHOzoGT1s7ek9bOgdNcqmUifcza2j1h4+yY4OOk"
    "1iM/ahmNsaqnMaTPSSXlaSzrGoIWz579uY5K305r0Z60kvLW2KqqwQdTc6vvpRMDfau09MCQkJCQ"
    "kJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQ"
    "kJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQ"
    "kJCQkJCQ+AP4DwKp6Sg6/dqzAAAAAElFTkSuQmCC"
)

# ── Generator ikony programowej ──────────────────────────────────────────────
def make_app_icon() -> QIcon:
    """
    Zwraca ikonę aplikacji polsoft.ITS™ wbudowaną w kod (base64).
    Jeśli plik ico.ico istnieje obok skryptu — ładuje go (wyższa jakość).
    """
    import base64
    from PyQt6.QtCore import QByteArray, QBuffer, QIODevice

    # Preferuj zewnętrzny plik ico.ico (pozwala na podmianę ikony bez recompilacji)
    ico_path = Path(__file__).parent / "ico.ico"
    if ico_path.exists():
        icon = QIcon(str(ico_path))
        if not icon.isNull():
            return icon

    # Fallback: użyj wbudowanego b64
    try:
        raw = base64.b64decode(_ICO_B64)
        px  = QPixmap()
        px.loadFromData(raw, "ICO")
        if not px.isNull():
            return QIcon(px)
    except Exception:
        pass

    # Ostateczny fallback: programowa ikona neonowa
    size = 64
    px = QPixmap(size, size)
    px.fill(QColor(0, 0, 0, 0))
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    bg = QLinearGradient(0, 0, size, size)
    bg.setColorAt(0, QColor("#1a0a2e")); bg.setColorAt(1, QColor("#0d0d1a"))
    p.setBrush(QBrush(bg)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(0, 0, size, size, 10, 10)
    for w2, a2 in [(4,40),(2,120),(1,220)]:
        bc = QColor("#c084fc"); bc.setAlpha(a2)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(bc, w2))
        p.drawRoundedRect(w2, w2, size-w2*2, size-w2*2, 10, 10)
    fs = size // 3
    p.setFont(QFont("Courier New", fs, QFont.Weight.Bold))
    p.setPen(QColor("#e8e8ff"))
    p.drawText(QRect(0, size//2-fs, size, fs*2), Qt.AlignmentFlag.AlignCenter, "RG")
    p.end()
    return QIcon(px)


# ── Okno "O programie" ────────────────────────────────────────────────────────
class AboutDialog(QDialog):
    """Neonowe okno informacji o programie i autorze."""

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("hdr_about"))
        self.setWindowIcon(make_app_icon())
        self.setFixedSize(800, 670)
        self.setStyleSheet(f"background:{theme['bg']};color:{theme['fg']};")
        self._theme = theme
        self._tick  = 0
        self._timer = QTimer(self); self._timer.timeout.connect(self._pulse)
        self._timer.start(60)
        self._build()

    def _pulse(self):
        self._tick += 1; self.update()

    def _build(self):
        th = self._theme
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # canvas — rysowany header z logo
        self._canvas = _AboutCanvas(th, self)
        self._canvas.setFixedHeight(200)
        root.addWidget(self._canvas)

        # treść tekstowa
        info = QWidget(); info.setStyleSheet(f"background:{th['card']};")
        il = QVBoxLayout(info); il.setContentsMargins(30, 20, 30, 20); il.setSpacing(8)

        def row(label: str, value: str, url: bool = False):
            w = QWidget(); rl = QHBoxLayout(w)
            rl.setContentsMargins(0, 0, 0, 0); rl.setSpacing(10)
            lbl = QLabel(label)
            lbl.setFixedWidth(110)
            lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                              f"font-size:9pt;background:transparent;")
            val = QLabel(f'<a href="{value}" style="color:{th["acc"]}">{value}</a>'
                         if url else value)
            val.setStyleSheet(f"color:{th['fg']};font-family:'Courier New';"
                              f"font-size:9pt;font-weight:bold;background:transparent;")
            if url:
                val.setOpenExternalLinks(True)
            rl.addWidget(lbl); rl.addWidget(val, stretch=1)
            il.addWidget(w)

        row(tr("about_developer"), APP_META["author"])
        row(tr("about_company"),   APP_META["company"])
        row(tr("about_email"),     APP_META["email"],  url=True)
        row(tr("about_github"),    APP_META["github"], url=True)
        row(tr("about_version"),   APP_META["version"])
        row(tr("about_games"),     str(len(GAMES)))

        il.addSpacing(6)
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{th['brd']};max-height:1px;")
        il.addWidget(sep)
        il.addSpacing(4)

        copy_lbl = QLabel(APP_META["copyright"] + ".  " + APP_META["license"])
        copy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copy_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                               f"font-size:8pt;background:transparent;")
        il.addWidget(copy_lbl)

        root.addWidget(info, stretch=1)

        # przycisk zamknij
        btn_row = QWidget(); btn_row.setStyleSheet(f"background:{th['bg']};")
        bl = QHBoxLayout(btn_row); bl.setContentsMargins(20, 10, 20, 14)
        close_btn = QPushButton(tr("btn_close"))
        close_btn.setStyleSheet(
            f"QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {th['acc']},stop:1 {th['lav']});"
            f"color:{th['bg']};border:none;padding:8px 30px;"
            f"border-radius:7px;font-family:'Courier New';"
            f"font-size:10pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:{th['lav']};}}"
        )
        close_btn.clicked.connect(self.close)
        bl.addStretch(); bl.addWidget(close_btn); bl.addStretch()
        root.addWidget(btn_row)


class _AboutCanvas(QWidget):
    """Rysowany panel z logo i tytułem w oknie About."""
    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._tick  = 0
        self._timer = QTimer(self); self._timer.timeout.connect(self._on_tick)
        self._timer.start(60)

    def _on_tick(self): self._tick += 1; self.update()

    def paintEvent(self, ev):
        import math as _m
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self._theme; W = self.width(); H = self.height()

        # gradient tła
        g = QLinearGradient(0, 0, W, H)
        g.setColorAt(0, QColor("#1a0a2e")); g.setColorAt(0.6, QColor("#0d0d2a"))
        g.setColorAt(1, QColor("#0a1a2a"))
        p.fillRect(0, 0, W, H, QBrush(g))
        draw_grid_bg(p, W, H, 22, "#16163e")
        draw_scanlines(p, W, H, 22)

        # ikona — koło z "RG"
        cx, cy, ir = W//2, H//2 - 10, 44
        pulse = _m.sin(self._tick * 0.07)
        glow_a = int(50 + 25 * pulse)
        for r_extra in [16, 10, 5]:
            gc = QColor(th['acc']); gc.setAlpha(glow_a // (r_extra // 4 + 1))
            p.setBrush(QBrush(gc)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(cx-(ir+r_extra), cy-(ir+r_extra), (ir+r_extra)*2, (ir+r_extra)*2)

        # koło logo z aero glass efektem
        # drop shadow pod kołem
        sc_a = int(80 + 40 * pulse)
        for rad_exp in [20, 14, 8, 3]:
            sc2 = QColor(th['acc']); sc2.setAlpha(sc_a // (rad_exp // 3 + 2))
            p.setBrush(QBrush(sc2)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(cx-(ir+rad_exp)+4, cy-(ir+rad_exp)+6, (ir+rad_exp)*2, (ir+rad_exp)*2)

        bg_c = QLinearGradient(cx-ir, cy-ir, cx+ir, cy+ir)
        bg_c.setColorAt(0.0, QColor(42, 12, 80, 240))
        bg_c.setColorAt(0.5, QColor(20, 8,  50, 245))
        bg_c.setColorAt(1.0, QColor(10, 5,  30, 240))
        p.setBrush(QBrush(bg_c)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(cx-ir, cy-ir, ir*2, ir*2)

        # górny połysk (aero shine na kole)
        shine_path = QPainterPath()
        shine_path.addEllipse(cx-ir+2, cy-ir+2, ir*2-4, ir-4)
        shine_g = QLinearGradient(cx-ir, cy-ir, cx-ir, cy)
        shine_g.setColorAt(0, QColor(255, 255, 255, 45))
        shine_g.setColorAt(1, QColor(255, 255, 255, 0))
        p.fillPath(shine_path, QBrush(shine_g))

        # ramka pulsująca
        border_c = QColor(th['acc']); border_c.setAlpha(int(180 + 60*pulse))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(border_c, 2))
        p.drawEllipse(cx-ir, cy-ir, ir*2, ir*2)
        # inner glow ramki
        inner_c = QColor(th['acc']); inner_c.setAlpha(int(50 + 30*pulse))
        p.setPen(QPen(inner_c, 4))
        p.drawEllipse(cx-ir+3, cy-ir+3, ir*2-6, ir*2-6)

        # tekst "RG" z glow
        gc_rg = QColor(th['acc']); gc_rg.setAlpha(60)
        p.setFont(QFont("Courier New", 22, QFont.Weight.Bold))
        p.setPen(gc_rg)
        for oo in [(-1,0),(1,0),(0,-1),(0,1)]:
            p.drawText(QRect(cx-ir+oo[0], cy-ir+oo[1], ir*2, ir*2), Qt.AlignmentFlag.AlignCenter, "RG")
        p.setPen(QColor(th['fg']))
        p.drawText(QRect(cx-ir, cy-ir, ir*2, ir*2), Qt.AlignmentFlag.AlignCenter, "RG")

        # tytuł
        draw_neon_text(p, "RETRO GAMES PACK",
                       QRect(0, H-46, W, 28), th['acc'], 14, th.get('glow', th['acc']))
        p.setFont(QFont("Courier New", 8)); p.setPen(QColor(th['dim']))
        p.drawText(QRect(0, H-22, W, 18), Qt.AlignmentFlag.AlignCenter,
                   f"v{APP_META['version']}  ▪  {APP_META['company']}")

        draw_vignette(p, W, H)


# ── Motyw: Neon Arcade ───────────────────────────────────────────────────────
THEME = {
    "bg":    "#0d0d1a",
    "card":  "#12122a",
    "card2": "#1e1e3f",
    "fg":    "#e8e8ff",
    "dim":   "#5a5a8a",
    "acc":   "#c084fc",
    "acc2":  "#06b6d4",
    "brd":   "#2d2d5e",
    "grn":   "#4ade80",
    "red":   "#f87171",
    "ylw":   "#fde047",
    "mnt":   "#22d3ee",
    "lav":   "#818cf8",
    "org":   "#fb923c",
    "glow":  "#7c3aed",
}

# ── Helpery graficzne ─────────────────────────────────────────────────────────
def neon_pen(color: str, width: int = 2) -> QPen:
    c = QColor(color)
    pen = QPen(c, width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen

def draw_neon_text(p: QPainter, text: str, rect: QRect,
                   color: str, size: int, glow_color: str = None,
                   align=Qt.AlignmentFlag.AlignCenter):
    """Neonowy tekst z wielowarstwowym glow + chromatic aberration."""
    if glow_color is None:
        glow_color = color
    # outer bloom — duże rozmycie
    for radius, alpha in [(6, 12), (4, 22), (3, 35), (2, 55), (1, 80)]:
        glow = QColor(glow_color); glow.setAlpha(alpha)
        p.setFont(QFont("Courier New", size + radius, QFont.Weight.Bold))
        for ox, oy in [(-radius,0),(radius,0),(0,-radius),(0,radius),
                       (-radius,-radius),(radius,radius),(-radius,radius),(radius,-radius)]:
            r2 = QRect(rect.x()+ox, rect.y()+oy, rect.width(), rect.height())
            p.setPen(glow); p.drawText(r2, align, text)
    # chromatic aberration — lekkie przesunięcie R/B
    ca = QColor(255, 60, 60, 28)
    p.setFont(QFont("Courier New", size, QFont.Weight.Bold))
    p.setPen(ca)
    r_red = QRect(rect.x()-2, rect.y(), rect.width(), rect.height())
    p.drawText(r_red, align, text)
    ca2 = QColor(60, 60, 255, 28)
    p.setPen(ca2)
    r_blue = QRect(rect.x()+2, rect.y(), rect.width(), rect.height())
    p.drawText(r_blue, align, text)
    # główny tekst
    p.setFont(QFont("Courier New", size, QFont.Weight.Bold))
    p.setPen(QColor(color)); p.drawText(rect, align, text)

def draw_scanlines(p: QPainter, w: int, h: int, alpha: int = 14):
    """Linie skanowania — efekt CRT z delikatną zmiennością."""
    for y in range(0, h, 3):
        c = QColor(0, 0, 0, alpha + (4 if (y // 3) % 2 == 0 else 0))
        p.fillRect(0, y, w, 1, c)
    # dodatkowa pozioma linia co 6px (subtelniejsza)
    c2 = QColor(0, 0, 0, alpha // 3)
    for y in range(0, h, 6):
        p.fillRect(0, y, w, 1, c2)

def draw_vignette(p: QPainter, w: int, h: int):
    """Winietowanie z delikatnym kolorowym tintingiem na krawędziach."""
    grad = QRadialGradient(w/2, h/2, max(w,h)*0.72)
    grad.setColorAt(0.35, QColor(0,0,0,0))
    grad.setColorAt(0.70, QColor(0,0,0,60))
    grad.setColorAt(1.0,  QColor(0,0,0,190))
    p.fillRect(0, 0, w, h, QBrush(grad))
    # delikatny niebieski tint na rogach
    corner = QRadialGradient(0, 0, max(w,h)*0.5)
    corner.setColorAt(0.0, QColor(10,10,60,40))
    corner.setColorAt(1.0, QColor(0,0,0,0))
    p.fillRect(0, 0, w, h, QBrush(corner))

def draw_grid_bg(p: QPainter, w: int, h: int, cell: int = 28, col: str = "#16163a"):
    """Siatka z perspektywicznym zanikaniem — jaśniejsze linie bliżej środka."""
    base = QColor(col)
    for i, x in enumerate(range(0, w, cell)):
        dist = abs(x - w//2) / (w//2 + 1)
        a = int(base.alpha() * (1.0 - dist * 0.5)) if base.alpha() > 0 else 255
        c = QColor(base.red(), base.green(), base.blue(), min(255, a + 20))
        p.setPen(QPen(c, 1))
        p.drawLine(x, 0, x, h)
    for i, y in enumerate(range(0, h, cell)):
        dist = abs(y - h//2) / (h//2 + 1)
        a = int(255 * (1.0 - dist * 0.5))
        c = QColor(base.red(), base.green(), base.blue(), min(255, a))
        p.setPen(QPen(c, 1))
        p.drawLine(0, y, w, y)

def draw_perspective_grid(p: QPainter, w: int, h: int, tick: int, col: str = "#14143a"):
    """Perspektywiczna siatka zbiegająca do punktu znikającego (dół środka)."""
    vx, vy = w // 2, h        # vanishing point
    n_lines = 18
    c = QColor(col)
    for i in range(n_lines + 1):
        t = i / n_lines
        sx = int(t * w)
        alpha = int(30 + 80 * (1 - abs(t - 0.5) * 2))
        c.setAlpha(alpha)
        p.setPen(QPen(c, 1))
        p.drawLine(sx, 0, vx, vy)
    # poziome linie z perspektywicznym skrótem
    for j in range(1, 12):
        frac = (j / 12) ** 1.6          # j >= 1, zawsze dodatnie — bezpieczne
        y = int(frac * h)
        alpha = int(20 + 60 * frac)
        c.setAlpha(alpha)
        p.setPen(QPen(c, 1))
        lx = int(w * 0.5 * (1 - frac) * 0.7)
        p.drawLine(lx, y, w - lx, y)
    # animacja — przesuwanie linii w dół (tylko j >= 0 żeby uniknąć liczb zespolonych)
    scroll_offset = (tick * 3) % max(1, h // 8)
    c.setAlpha(15)
    p.setPen(QPen(c, 1))
    for j in range(0, 14):
        frac = max(0.0, j / 12)         # zawsze >= 0
        y = int(frac ** 1.6 * h) + scroll_offset
        if 0 <= y <= h:
            lx = int(w * 0.5 * (1 - frac) * 0.7) if frac < 1.0 else 0
            p.drawLine(max(0, lx), y, min(w, w - lx), y)

def draw_bloom_rect(p: QPainter, x, y, w, h, r, color: str, layers: int = 4):
    """Zaokrąglony prostokąt z efektem bloom/glow."""
    for i in range(layers, 0, -1):
        c = QColor(color)
        c.setAlpha(int(30 / i))
        exp = i * 3
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(int(x-exp), int(y-exp), int(w+exp*2), int(h+exp*2), r+exp, r+exp)

def pill_rect(p: QPainter, x, y, w, h, r, fill: str, border: str = None, bw: int = 1):
    """Zaokrąglony prostokąt z opcjonalną ramką."""
    p.setBrush(QBrush(QColor(fill)))
    if border:
        p.setPen(QPen(QColor(border), bw))
    else:
        p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(int(x), int(y), int(w), int(h), r, r)

def glow_ellipse(p: QPainter, cx, cy, r, color: str, layers: int = 4):
    """Świecące kółko z wieloma warstwami bloom."""
    for i in range(layers, 0, -1):
        c = QColor(color); c.setAlpha(int(50 / i))
        p.setBrush(QBrush(c)); p.setPen(Qt.PenStyle.NoPen)
        er = r + i * 5
        p.drawEllipse(int(cx-er), int(cy-er), int(er*2), int(er*2))
    # środkowy highlight
    p.setBrush(QBrush(QColor(color))); p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(int(cx-r), int(cy-r), int(r*2), int(r*2))
    # biały highlight na górze
    hi = QColor(255, 255, 255, 80)
    p.setBrush(QBrush(hi))
    hr = max(2, r // 3)
    p.drawEllipse(int(cx - hr//2), int(cy - r + 2), hr, hr)


def draw_drop_shadow(p, x, y, w, h, r, blur=12, color="#000000", alpha=140):
    """Cień odrzucony (drop shadow) pod zaokrąglonym prostokątem."""
    sc = QColor(color)
    for i in range(blur, 0, -2):
        sc.setAlpha(int(alpha * (1 - i / (blur + 1)) ** 2))
        p.setBrush(QBrush(sc)); p.setPen(Qt.PenStyle.NoPen)
        exp = i // 2
        p.drawRoundedRect(int(x - exp + blur//3), int(y + exp//2 + blur//3),
                          int(w + exp*2), int(h + exp), r + exp, r + exp)

def draw_aero_glass(p, x, y, w, h, r=14,
                    base_color="#ffffff", opacity=0.08,
                    border_color="#ffffff", border_alpha=60):
    """Efekt Aero Glass — półprzezroczyste tło z gradientem, ramką i wewnętrznym połyskiem."""
    ix, iy, iw, ih = int(x), int(y), int(w), int(h)
    glass_g = QLinearGradient(ix, iy, ix, iy + ih)
    bc = QColor(base_color)
    glass_g.setColorAt(0.0, QColor(bc.red(), bc.green(), bc.blue(), int(255*(opacity+0.06))))
    glass_g.setColorAt(0.45, QColor(bc.red(), bc.green(), bc.blue(), int(255*opacity*0.7)))
    glass_g.setColorAt(1.0,  QColor(bc.red(), bc.green(), bc.blue(), int(255*(opacity+0.04))))
    p.setBrush(QBrush(glass_g)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(ix, iy, iw, ih, r, r)
    border_g = QLinearGradient(ix, iy, ix, iy + ih)
    b1 = QColor(border_color); b1.setAlpha(border_alpha)
    b2 = QColor(border_color); b2.setAlpha(border_alpha // 3)
    border_g.setColorAt(0.0, b1); border_g.setColorAt(1.0, b2)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QBrush(border_g), 1))
    p.drawRoundedRect(ix+1, iy+1, iw-2, ih-2, r-1, r-1)
    path = QPainterPath()
    path.addRoundedRect(ix+2, iy+2, iw-4, int(ih*0.38), r-2, r-2)
    shine_g = QLinearGradient(ix, iy, ix, iy+int(ih*0.38))
    shine_g.setColorAt(0.0, QColor(255,255,255,55))
    shine_g.setColorAt(1.0, QColor(255,255,255,0))
    p.fillPath(path, QBrush(shine_g))

def draw_inner_glow(p, x, y, w, h, r, color, alpha=60):
    """Wewnętrzna poświata wzdłuż ramki (inner glow)."""
    ic = QColor(color)
    for i in range(4, 0, -1):
        ic.setAlpha(int(alpha * (1 - i / 5)))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(ic, i))
        exp = i // 2
        p.drawRoundedRect(int(x)+exp, int(y)+exp, int(w)-exp*2, int(h)-exp*2, r, r)

def draw_frosted_panel(p, x, y, w, h, r=12, tint="#8080ff", tint_alpha=12, shadow=True):
    """Frosted glass panel — połączenie aero glass z subtelnym tintingiem."""
    ix, iy, iw, ih = int(x), int(y), int(w), int(h)
    if shadow:
        draw_drop_shadow(p, ix, iy, iw, ih, r, blur=14, color="#000000", alpha=130)
    bg_g = QLinearGradient(ix, iy, ix, iy+ih)
    bg_g.setColorAt(0.0, QColor(16, 10, 36, 215))
    bg_g.setColorAt(0.5, QColor(12,  7, 28, 225))
    bg_g.setColorAt(1.0, QColor(8,   4, 20, 218))
    p.setBrush(QBrush(bg_g)); p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(ix, iy, iw, ih, r, r)
    tc = QColor(tint); tc.setAlpha(tint_alpha)
    p.setBrush(QBrush(tc)); p.drawRoundedRect(ix, iy, iw, ih, r, r)
    draw_aero_glass(p, ix, iy, iw, ih, r,
                    base_color="#c0c0ff", opacity=0.055,
                    border_color=tint, border_alpha=80)

# ── Ścieżka do highscore ──────────────────────────────────────────────────────
DATA_DIR = Path.home() / ".retro_games"
DATA_DIR.mkdir(parents=True, exist_ok=True)
HS_FILE  = DATA_DIR / "highscores.json"


# ── Hi-Score helpers — nowy format: {gid: [{name, score, date}, ...]} ────────

def _hs_migrate(data: dict) -> dict:
    """Migruje stary format {gid: int} do nowego {gid: [entry,...]}."""
    out = {}
    for k, v in data.items():
        if isinstance(v, list):
            out[k] = v
        elif isinstance(v, int) and v > 0:
            out[k] = [{"name": "---", "score": v, "date": ""}]
    return out

def load_hs() -> dict:
    try:
        raw = json.loads(HS_FILE.read_text(encoding="utf-8"))
        return _hs_migrate(raw)
    except Exception:
        return {}

def save_hs(data: dict):
    try:
        HS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass

def hs_get_best(data: dict, gid: str) -> int:
    """Zwraca najlepszy wynik (int) dla danej gry."""
    entries = data.get(gid, [])
    if not entries: return 0
    return max(e["score"] for e in entries)

def hs_qualifies(data: dict, gid: str, score: int, top: int = 10) -> bool:
    """Czy wynik wchodzi do top N?"""
    if score <= 0: return False
    entries = data.get(gid, [])
    if len(entries) < top: return True
    return score > min(e["score"] for e in entries)

def hs_insert(data: dict, gid: str, name: str, score: int, top: int = 10) -> dict:
    """Wstaw wynik, posortuj, przytnij do top N. Zwraca nowe data."""
    from datetime import date
    entries = data.get(gid, [])
    entries.append({"name": name[:16].strip() or tr("name_default"), "score": score,
                    "date": date.today().isoformat()})
    entries.sort(key=lambda e: e["score"], reverse=True)
    data[gid] = entries[:top]
    return data


# ══════════════════════════════════════════════════════════════════════════════
#  SYSTEM PLUGINÓW
# ══════════════════════════════════════════════════════════════════════════════
import importlib.util, os

PLUGINS: list = []          # lista załadowanych metadanych pluginów
PLUGIN_GAME_LISTS: dict = {}  # plugin_id -> list of (gid, name, cls)
PLUGIN_ICON_MAPS:  dict = {}  # plugin_id -> {gid: icon}
PLUGIN_HINT_MAPS:  dict = {}  # plugin_id -> {gid: hint}
PLUGIN_HS_FILES:   dict = {}  # plugin_id -> Path  (osobny plik highscore)

_PLUGIN_DIRS = [
    Path(__file__).parent,          # folder aplikacji
    DATA_DIR / "plugins",           # folder użytkownika
]


import subprocess, tempfile

def _load_py_plugin(fname: Path):
    """Załaduj plugin Python (.py)."""
    spec = importlib.util.spec_from_file_location(fname.stem, fname)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return (getattr(mod, "PLUGIN_META",  None),
            getattr(mod, "PLUGIN_GAMES", None),
            getattr(mod, "PLUGIN_ICONS", {}),
            getattr(mod, "PLUGIN_HINTS", {}))

def _load_exe_plugin(fname: Path):
    """
    Załaduj plugin .exe — uruchamia plik z argumentem --meta
    i oczekuje JSON na stdout z kluczami:
      meta, games: [{id, name}], icons: {id: emoji}, hints: {id: str}
    Gry z .exe są uruchamiane przez ExeGameWidget.
    """
    try:
        result = subprocess.run(
            [str(fname), "--meta"],
            capture_output=True, text=True, timeout=5
        )
        data = json.loads(result.stdout)
        meta  = data.get("meta")
        raw_games = data.get("games", [])
        icons = data.get("icons", {})
        hints = data.get("hints", {})
        if not meta or not raw_games:
            return None, None, {}, {}
        # Każda gra z .exe dostaje ExeGameWidget który uruchamia proces
        games = []
        for g in raw_games:
            gid   = g["id"]
            gname = g["name"]
            # Tworzymy klasę dynamicznie z domknięciem na fname i gid
            def _make_cls(exe_path, game_id, game_name):
                class _ExeGame(ExeGameWidget):
                    GAME_ID   = game_id
                    GAME_NAME = game_name
                    EXE_PATH  = exe_path
                return _ExeGame
            games.append((gid, gname, _make_cls(fname, gid, gname)))
        return meta, games, icons, hints
    except Exception as e:
        print(f"[Plugin .exe] Błąd: {fname}: {e}")
        return None, None, {}, {}

def _register_plugin(meta, games, icons, hints):
    pid     = meta["id"]
    ns      = meta.get("hs_namespace", pid)
    hs_path = DATA_DIR / f"highscores_{ns}.json"
    PLUGINS.append(meta)
    PLUGIN_GAME_LISTS[pid] = games
    PLUGIN_ICON_MAPS[pid]  = icons
    PLUGIN_HINT_MAPS[pid]  = hints
    PLUGIN_HS_FILES[pid]   = hs_path

def _load_plugins():
    seen_ids: set = set()
    for pdir in _PLUGIN_DIRS:
        if not pdir.exists():
            continue
        for fname in sorted(pdir.iterdir()):
            if fname.name.endswith("_plugin.py"):
                try:
                    meta, games, icons, hints = _load_py_plugin(fname)
                    if meta and games and meta["id"] not in seen_ids:
                        _register_plugin(meta, games, icons, hints)
                        seen_ids.add(meta["id"])
                except Exception as e:
                    print(f"[Plugin .py] Błąd ładowania {fname}: {e}")
            elif fname.name.endswith("_plugin.exe"):
                try:
                    meta, games, icons, hints = _load_exe_plugin(fname)
                    if meta and games and meta["id"] not in seen_ids:
                        _register_plugin(meta, games, icons, hints)
                        seen_ids.add(meta["id"])
                except Exception as e:
                    print(f"[Plugin .exe] Błąd ładowania {fname}: {e}")

_load_plugins()


def load_plugin_hs(plugin_id: str) -> dict:
    path = PLUGIN_HS_FILES.get(plugin_id)
    if not path: return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return _hs_migrate(raw)
    except Exception:
        return {}

def save_plugin_hs(plugin_id: str, data: dict):
    path = PLUGIN_HS_FILES.get(plugin_id)
    if not path: return
    try:
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


# ════════════════════════════════════════════════════════════════════════════
#  KLASA BAZOWA GRY
# ════════════════════════════════════════════════════════════════════════════
# Globalny licznik animacji dla efektów graficznych (overlay, itp.)
_ANIM_TICK = 0
def _anim_tick() -> int:
    return _ANIM_TICK

class BaseGame(QWidget):
    score_changed = pyqtSignal(int)
    game_over_sig = pyqtSignal(int)

    GAME_ID   = "base"
    GAME_NAME = "Base"

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self.theme      = theme
        self._score     = 0
        self._running   = False
        self._game_over = False
        self._timer     = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        # Update W/H from actual widget size for games that use them
        if hasattr(self.__class__, 'W') and isinstance(self.__class__.__dict__.get('W'), int):
            self.W = self.width()
            self.H = self.height()
        self._on_resize()
        self.update()

    def _on_resize(self): pass

    def start_game(self):
        self._score     = 0
        self._game_over = False
        self._running   = True
        # Sync W/H/CELL to actual widget size before _init_game
        if hasattr(self.__class__, 'W') and isinstance(self.__class__.__dict__.get('W'), int):
            self.W = self.width() if self.width() > 0 else self.__class__.W
            self.H = self.height() if self.height() > 0 else self.__class__.H
        self._on_resize()
        self._init_game()
        self._timer.start(self._tick_ms())
        self.setFocus()
        self.update()

    def pause_resume(self):
        if not self._game_over:
            self._running = not self._running
            if self._running:
                self._timer.start(self._tick_ms())
                self.setFocus()
            else:
                self._timer.stop()
        self.update()

    def stop_game(self):
        self._timer.stop()
        self._running = False

    @property
    def score(self):
        return self._score

    def _tick_ms(self):  return 100
    def _init_game(self): pass
    def _tick(self):      pass

    def _set_score(self, s: int):
        self._score = s
        self.score_changed.emit(s)

    def _end_game(self):
        self._running   = False
        self._game_over = True
        self._timer.stop()
        self.game_over_sig.emit(self._score)
        self.update()

    def _draw_overlay(self, p: QPainter, text: str, sub: str = ""):
        W, H = self.width(), self.height()
        th = self.theme

        # ── tło: głęboki ciemny gradient z kolorowym tintingiem ──────────
        g = QLinearGradient(0, 0, 0, H)
        g.setColorAt(0.0, QColor(0, 0, 0, 210))
        g.setColorAt(0.4, QColor(8, 4, 22, 230))
        g.setColorAt(0.6, QColor(8, 4, 22, 230))
        g.setColorAt(1.0, QColor(0, 0, 0, 210))
        p.fillRect(0, 0, W, H, QBrush(g))

        # boczny gradient kolorowy (lewy + prawy)
        side_g = QLinearGradient(0, 0, W, 0)
        acc = QColor(th['acc']); acc.setAlpha(18)
        side_g.setColorAt(0.0, acc)
        side_g.setColorAt(0.35, QColor(0,0,0,0))
        side_g.setColorAt(0.65, QColor(0,0,0,0))
        side_g.setColorAt(1.0, acc)
        p.fillRect(0, 0, W, H, QBrush(side_g))

        # ── perspektywiczna siatka ────────────────────────────────────────
        # bezpieczny tick — tylko jeśli istnieje jako int, nie metoda
        _safe_tick = 0
        _t = getattr(self, '_tick', 0)
        if isinstance(_t, int):
            _safe_tick = _t
        else:
            global _ANIM_TICK
            _ANIM_TICK = (_ANIM_TICK + 1) % 100000
            _safe_tick = _ANIM_TICK
        draw_perspective_grid(p, W, H, _safe_tick, "#1a1840")
        draw_scanlines(p, W, H, 18)

        # ── card z drop shadow + aero glass ──────────────────────────────
        card_w, card_h = min(520, W - 60), 148
        cx = (W - card_w) // 2
        cy = H // 2 - card_h // 2

        # drop shadow (kolorowy + czarny)
        draw_drop_shadow(p, cx, cy, card_w, card_h, 18, blur=22,
                         color=th['acc'], alpha=50)
        draw_drop_shadow(p, cx, cy, card_w, card_h, 18, blur=10,
                         color="#000000", alpha=170)

        # frosted glass panel
        draw_frosted_panel(p, cx, cy, card_w, card_h, r=18,
                           tint=th['acc'], tint_alpha=14, shadow=False)

        # inner glow wzdłuż ramki
        draw_inner_glow(p, cx, cy, card_w, card_h, 18, th['acc'], alpha=75)

        # ── główny tekst z glow ────────────────────────────────────────────
        draw_neon_text(p, text,
                       QRect(cx, cy + 14, card_w, 60),
                       th['acc'], 24, th.get('glow', th['acc']))

        # ── subtext ───────────────────────────────────────────────────────
        if sub:
            sep_g = QLinearGradient(cx + 20, 0, cx + card_w - 20, 0)
            sep_c = QColor(th['acc']); sep_c.setAlpha(50)
            sep_g.setColorAt(0, QColor(0,0,0,0)); sep_g.setColorAt(0.5, sep_c)
            sep_g.setColorAt(1, QColor(0,0,0,0))
            p.setPen(QPen(QBrush(sep_g), 1))
            p.drawLine(cx + 30, cy + 82, cx + card_w - 30, cy + 82)

            p.setFont(QFont("Courier New", 9))
            sub_c = QColor(th['fg']); sub_c.setAlpha(200)
            p.setPen(sub_c)
            p.drawText(QRect(cx, cy + 88, card_w, 48),
                       Qt.AlignmentFlag.AlignCenter, sub)

        draw_vignette(p, W, H)

    def _draw_score_hud(self, p: QPainter, extra: str = ""):
        th = self.theme
        hud_w = 180
        hud_h = 28 if not extra else 50

        # drop shadow
        draw_drop_shadow(p, 4, 4, hud_w, hud_h, 8, blur=8,
                         color=th['acc'], alpha=40)
        # frosted glass panel
        draw_frosted_panel(p, 4, 4, hud_w, hud_h, r=8,
                           tint=th['acc'], tint_alpha=16, shadow=False)
        # inner glow
        draw_inner_glow(p, 4, 4, hud_w, hud_h, 8, th['acc'], alpha=55)
        # lewa krawędź akcentu
        p.setBrush(QBrush(QColor(th['acc']))); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(4, 4, 3, hud_h, 3, 3)
        # tekst wyniku z glow
        glow_hud = QColor(th['acc']); glow_hud.setAlpha(40)
        p.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        p.setPen(glow_hud)
        p.drawText(14, 22, f"◈ {self._score:,}")
        p.setPen(QColor(th['acc']))
        p.drawText(13, 21, f"◈ {self._score:,}")
        if extra:
            # separator w hudzie
            sep_hud = QColor(th['acc']); sep_hud.setAlpha(30)
            p.setPen(QPen(sep_hud, 1))
            p.drawLine(8, 30, hud_w, 30)
            p.setFont(QFont("Courier New", 7))
            p.setPen(QColor(th['dim']))
            p.drawText(10, 44, extra)

    def keyPressEvent(self, e: QKeyEvent):
        if e.key() == Qt.Key.Key_P:
            self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over:
            self.start_game()
        else:
            self._key(e)
        e.accept()

    def _key(self, e: QKeyEvent): pass

# ════════════════════════════════════════════════════════════════════════════
#  EXE GAME WIDGET — uruchamia grę .exe w osobnym procesie
# ════════════════════════════════════════════════════════════════════════════
class ExeGameWidget(BaseGame):
    """
    Widget dla gier dostarczanych jako .exe.
    Protokół komunikacji (przez pliki JSON w ~/.retro_games/ipc/):
      start: uruchom EXE_PATH --game GAME_ID --ipc <dir>
      EXE zapisuje do <dir>/score.json: {"score": int, "done": bool}
      My co 500ms odczytujemy score.json.
    """
    EXE_PATH  = None   # nadpisywane przez podklasę
    GAME_ID   = "exe_game"
    GAME_NAME = "EXE Game"

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._proc      = None
        self._ipc_dir   = DATA_DIR / "ipc"
        self._ipc_dir.mkdir(parents=True, exist_ok=True)
        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._poll_score)
        self._score_file = self._ipc_dir / f"{self.GAME_ID}_score.json"

    def _tick_ms(self): return 500   # poll interval

    def _init_game(self):
        # Wyczyść poprzedni plik score
        try:
            self._score_file.write_text('{"score":0,"done":false}')
        except Exception:
            pass

    def start_game(self):
        self._score = 0; self._game_over = False; self._running = True
        self._init_game()
        # Uruchom proces EXE
        if self.EXE_PATH and Path(self.EXE_PATH).exists():
            try:
                self._proc = subprocess.Popen(
                    [str(self.EXE_PATH), "--game", self.GAME_ID,
                     "--ipc", str(self._ipc_dir)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            except Exception as e:
                print(f"[ExeGame] Nie można uruchomić {self.EXE_PATH}: {e}")
        self._poll_timer.start(500)
        self.score_changed.emit(0)
        self.update()

    def stop_game(self):
        self._poll_timer.stop()
        if self._proc and self._proc.poll() is None:
            try: self._proc.terminate()
            except Exception: pass
        self._proc = None
        self._running = False

    def pause_resume(self):
        # Wysyłamy sygnał do EXE przez plik
        pause_file = self._ipc_dir / f"{self.GAME_ID}_pause.json"
        try:
            self._running = not self._running
            pause_file.write_text(json.dumps({"paused": not self._running}))
        except Exception:
            pass
        self.update()

    def _poll_score(self):
        """Odczytuje wynik z pliku IPC."""
        try:
            data = json.loads(self._score_file.read_text())
            new_score = data.get("score", 0)
            if new_score != self._score:
                self._score = new_score
                self.score_changed.emit(new_score)
            if data.get("done", False):
                self._poll_timer.stop()
                self._running = False
                self._game_over = True
                self.game_over_sig.emit(self._score)
        except Exception:
            pass
        self.update()

    def _tick(self): pass  # polling handled by _poll_timer

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        th = self.theme
        p.fillRect(0, 0, W, H, QColor(th['bg']))

        # Rysuj status gry zewnętrznej
        if not self._running and not self._game_over:
            self._draw_overlay(p, self.GAME_NAME.upper(),
                               f"Gra zewnętrzna (.exe)  |  Kliknij START")
        elif self._running:
            # Pokaż że gra działa w osobnym oknie
            draw_grid_bg(p, W, H, 32, "#12123a")
            p.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
            p.setPen(QColor(th['acc']))
            p.drawText(QRect(0, H//2-40, W, 40), Qt.AlignmentFlag.AlignCenter,
                       f"⚙  {self.GAME_NAME}")
            p.setFont(QFont("Courier New", 10))
            p.setPen(QColor(th['dim']))
            p.drawText(QRect(0, H//2+4, W, 28), Qt.AlignmentFlag.AlignCenter,
                       "Gra uruchomiona w osobnym oknie")
            p.drawText(QRect(0, H//2+30, W, 24), Qt.AlignmentFlag.AlignCenter,
                       f'{tr("ov_score")}{self._score}')
            # Animowany spinner
            tick = int(self._score * 0.1) % 8
            spinner = "◐◓◑◒"[tick % 4]
            p.setFont(QFont("Courier New", 24)); p.setPen(QColor(th['mnt']))
            p.drawText(QRect(0, H//2+60, W, 40), Qt.AlignmentFlag.AlignCenter, spinner)
        elif self._game_over:
            self._draw_overlay(p, "KONIEC GRY",
                               tr("ov_result_restart").format(s=self._score))

        draw_scanlines(p, W, H)
        draw_vignette(p, W, H)



# ════════════════════════════════════════════════════════════════════════════
#  1. SNAKE
# ════════════════════════════════════════════════════════════════════════════
class SnakeWidget(BaseGame):
    GAME_ID   = "snake"
    GAME_NAME = "Snake"
    COLS, ROWS, CELL = 38, 27, 30

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._speed_level = 1

    def _tick_ms(self):  return max(60, 200 - self._speed_level * 28)

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            self.CELL = max(8, min(W // self.COLS, H // self.ROWS))

    def _init_game(self):
        mid = (self.ROWS // 2, self.COLS // 2)
        self._snake    = [mid, (mid[0], mid[1] - 1), (mid[0], mid[1] - 2)]
        self._dir      = (0, 1)
        self._next_dir = (0, 1)
        self._food     = self._spawn_food()
        self._power    = None
        self._power_tmr = 0
        self._grow     = 0
        self._speed_level = 1
        self._set_score(0)

    def _spawn_food(self):
        occupied = set(self._snake)
        free = [(r, c) for r in range(self.ROWS) for c in range(self.COLS) if (r, c) not in occupied]
        return random.choice(free) if free else (0, 0)

    def _spawn_power(self):
        occupied = set(self._snake) | {self._food}
        free = [(r, c) for r in range(self.ROWS) for c in range(self.COLS) if (r, c) not in occupied]
        if free:
            self._power     = random.choice(free)
            self._power_tmr = 60

    def _tick(self):
        if not self._running: return
        self._dir = self._next_dir
        if self._power:
            self._power_tmr -= 1
            if self._power_tmr <= 0:
                self._power = None
        if self._score > 0 and self._score % 20 == 0 and not self._power:
            self._spawn_power()

        r, c   = self._snake[0]
        nr, nc = r + self._dir[0], c + self._dir[1]

        if nr < 0 or nr >= self.ROWS or nc < 0 or nc >= self.COLS or (nr, nc) in self._snake[1:]:
            self._end_game(); return

        self._snake.insert(0, (nr, nc))
        if (nr, nc) == self._food:
            self._set_score(self._score + 1 + self._speed_level)
            self._food  = self._spawn_food()
            self._grow += 2
        elif self._power and (nr, nc) == self._power:
            self._set_score(self._score + 5)
            self._power  = None
            self._grow  += 3
        else:
            if self._grow > 0: self._grow -= 1
            else:              self._snake.pop()

        new_spd = min(5, 1 + self._score // 10)
        if new_spd != self._speed_level:
            self._speed_level = new_spd
            self._timer.setInterval(self._tick_ms())
        self.update()

    def _key(self, e: QKeyEvent):
        d = {Qt.Key.Key_Up: (-1, 0), Qt.Key.Key_Down: (1, 0),
             Qt.Key.Key_Left: (0, -1), Qt.Key.Key_Right: (0, 1),
             Qt.Key.Key_W: (-1, 0), Qt.Key.Key_S: (1, 0),
             Qt.Key.Key_A: (0, -1), Qt.Key.Key_D: (0, 1)}
        if e.key() in d:
            nd = d[e.key()]
            if nd != (-self._dir[0], -self._dir[1]):
                self._next_dir = nd

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; C = self.CELL; W = self.width(); H = self.height()
        p.fillRect(self.rect(), QColor(th['bg']))
        draw_grid_bg(p, W, H, C, "#12123a")

        if not self._running and not self._game_over:
            self._draw_overlay(p, "SNAKE", "Nacisnij START  |  WASD / Strzalki")
            return

        # jedzenie z glow
        fr, fc = self._food
        glow_ellipse(p, fc*C+C//2, fr*C+C//2, C//2-3, th['red'], 2)

        # power-up
        if self._power:
            pr, pc = self._power
            pulse = abs((self._power_tmr % 20) - 10) / 10
            pw = QColor(th['ylw']); pw.setAlphaF(0.4 + 0.5*pulse)
            p.setBrush(QBrush(pw)); p.setPen(QPen(QColor(th['ylw']), 1))
            p.drawRoundedRect(pc*C+2, pr*C+2, C-4, C-4, 4, 4)
            p.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
            p.setPen(QColor(th['bg']))
            p.drawText(QRect(pc*C, pr*C, C, C), Qt.AlignmentFlag.AlignCenter, "+5")

        # wąż
        slen = len(self._snake)
        for i, (sr, sc) in enumerate(self._snake):
            if i == 0:
                # głowa z neonowym gradientem
                g = QLinearGradient(sc*C, sr*C, sc*C+C, sr*C+C)
                g.setColorAt(0, QColor(th['grn'])); g.setColorAt(1, QColor(th['mnt']))
                # blask głowy
                gc = QColor(th['grn']); gc.setAlpha(50)
                p.setBrush(QBrush(gc)); p.setPen(Qt.PenStyle.NoPen)
                p.drawRoundedRect(sc*C-2, sr*C-2, C+4, C+4, 6, 6)
                p.setBrush(QBrush(g)); p.setPen(QPen(QColor(th['grn']), 1))
                p.drawRoundedRect(sc*C+1, sr*C+1, C-2, C-2, 5, 5)
                # oczy
                p.setBrush(QBrush(QColor(th['bg']))); p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(sc*C+4, sr*C+4, 4, 4); p.drawEllipse(sc*C+C-8, sr*C+4, 4, 4)
                ec = QColor(th['red'])
                p.setBrush(QBrush(ec)); p.drawEllipse(sc*C+5, sr*C+5, 2, 2)
                p.drawEllipse(sc*C+C-7, sr*C+5, 2, 2)
            else:
                ratio = i / max(slen-1, 1)
                c1 = QColor(th['grn']); c2 = QColor(th['acc'])
                mix = QColor(int(c1.red()*(1-ratio)+c2.red()*ratio),
                             int(c1.green()*(1-ratio)+c2.green()*ratio),
                             int(c1.blue()*(1-ratio)+c2.blue()*ratio))
                mix.setAlpha(int(255 - ratio*80))
                p.setBrush(QBrush(mix)); p.setPen(QPen(QColor(th['bg']), 1))
                pad = 2 + int(ratio*2)
                p.drawRoundedRect(sc*C+pad, sr*C+pad, C-pad*2, C-pad*2, 3, 3)

        self._draw_score_hud(p, f"SPD:{self._speed_level}  LEN:{slen}")
        draw_scanlines(p, W, H)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  2. TETRIS
# ════════════════════════════════════════════════════════════════════════════
class TetrisWidget(BaseGame):
    GAME_ID   = "tetris"
    GAME_NAME = "Tetris"
    COLS, ROWS, CELL = 10, 20, 50

    SHAPES = [
        ([[1, 1, 1, 1]], "#89b4fa"),
        ([[1, 1], [1, 1]], "#f9e2af"),
        ([[0, 1, 0], [1, 1, 1]], "#cba6f7"),
        ([[1, 0, 0], [1, 1, 1]], "#89dceb"),
        ([[0, 0, 1], [1, 1, 1]], "#fab387"),
        ([[1, 1, 0], [0, 1, 1]], "#a6e3a1"),
        ([[0, 1, 1], [1, 1, 0]], "#f38ba8"),
    ]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._level = 1; self._lines = 0

    def _tick_ms(self):  return max(80, 600 - self._level * 50)

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            self.CELL = max(8, min((W - 160) // self.COLS, H // self.ROWS))

    def _init_game(self):
        self._board = [[None] * self.COLS for _ in range(self.ROWS)]
        self._level = 1; self._lines = 0; self._lock = 0
        self._piece, self._color = self._new_piece()
        self._nxt,   self._ncol  = self._new_piece()
        self._px, self._py = self.COLS // 2 - 2, 0
        self._set_score(0)

    def _new_piece(self):
        sh, col = random.choice(self.SHAPES)
        return [row[:] for row in sh], col

    def _rotate(self, sh):
        return [list(row) for row in zip(*sh[::-1])]

    def _can(self, sh, x, y):
        for j, row in enumerate(sh):
            for i, c in enumerate(row):
                if c:
                    nx, ny = x + i, y + j
                    if nx < 0 or nx >= self.COLS or ny < 0 or ny >= self.ROWS: return False
                    if self._board[ny][nx] is not None: return False
        return True

    def _merge(self):
        for j, row in enumerate(self._piece):
            for i, c in enumerate(row):
                if c: self._board[self._py + j][self._px + i] = self._color

    def _clear_lines(self):
        new_b = [row for row in self._board if not all(c is not None for c in row)]
        cleared = self.ROWS - len(new_b)
        while len(new_b) < self.ROWS: new_b.insert(0, [None] * self.COLS)
        self._board  = new_b
        self._lines += cleared
        pts = [0, 100, 300, 500, 800][min(cleared, 4)] * self._level
        self._set_score(self._score + pts)
        self._level = 1 + self._lines // 10
        if cleared: self._timer.setInterval(self._tick_ms())

    def _ghost_y(self):
        gy = self._py
        while self._can(self._piece, self._px, gy + 1): gy += 1
        return gy

    def _tick(self):
        if not self._running: return
        if self._can(self._piece, self._px, self._py + 1):
            self._py += 1; self._lock = 0
        else:
            self._lock += 1
            if self._lock >= 2:
                self._lock = 0; self._merge(); self._clear_lines()
                self._piece, self._color = self._nxt, self._ncol
                self._nxt,   self._ncol  = self._new_piece()
                self._px, self._py = self.COLS // 2 - 2, 0
                if not self._can(self._piece, self._px, self._py):
                    self._end_game(); return
        self.update()

    def _key(self, e: QKeyEvent):
        if not self._running: return
        k = e.key()
        if   k in (Qt.Key.Key_Left,  Qt.Key.Key_A): self._px -= self._can(self._piece, self._px - 1, self._py) and 1 or 0
        elif k in (Qt.Key.Key_Right, Qt.Key.Key_D): self._px += self._can(self._piece, self._px + 1, self._py) and 1 or 0
        elif k in (Qt.Key.Key_Down,  Qt.Key.Key_S):
            if self._can(self._piece, self._px, self._py + 1):
                self._py += 1; self._set_score(self._score + 1)
        elif k in (Qt.Key.Key_Up, Qt.Key.Key_W):
            rot = self._rotate(self._piece)
            if self._can(rot, self._px, self._py): self._piece = rot
        elif k == Qt.Key.Key_Space:
            gy = self._ghost_y()
            self._set_score(self._score + (gy - self._py) * 2); self._py = gy
            self._merge(); self._clear_lines()
            self._piece, self._color = self._nxt, self._ncol
            self._nxt,   self._ncol  = self._new_piece()
            self._px, self._py = self.COLS // 2 - 2, 0
            if not self._can(self._piece, self._px, self._py):
                self._end_game(); return
        self.update()

    def _draw_cell(self, p: QPainter, x, y, size, col: QColor):
        # glow wokół komórki
        gc = QColor(col); gc.setAlpha(40)
        p.setBrush(QBrush(gc)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(x-1, y-1, size+2, size+2, 4, 4)
        # gradient główny
        g = QLinearGradient(x, y, x+size, y+size)
        g.setColorAt(0, col.lighter(130)); g.setColorAt(1, col.darker(110))
        p.setBrush(QBrush(g)); p.setPen(QPen(col.darker(80), 1))
        p.drawRoundedRect(x + 1, y + 1, size - 2, size - 2, 3, 3)
        # blask (glossy)
        high = QColor(255,255,255,60)
        p.setBrush(QBrush(high)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(x+3, y+3, size-6, size//3, 2, 2)

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        C = self.CELL; BW = self.COLS * C
        p.fillRect(self.rect(), QColor(self.theme['bg']))
        draw_grid_bg(p, self.width(), self.height(), self.CELL, "#0f0f2a")

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_tetris"))
            return

        p.setPen(QColor(self.theme['brd']))
        for r in range(self.ROWS):
            for c in range(self.COLS):
                p.drawRect(c * C, r * C, C, C)
                if self._board[r][c] is not None:
                    self._draw_cell(p, c * C, r * C, C, QColor(self._board[r][c]))

        gy = self._ghost_y()
        p.setOpacity(0.22)
        for j, row in enumerate(self._piece):
            for i, cell in enumerate(row):
                if cell: self._draw_cell(p, (self._px + i) * C, (gy + j) * C, C, QColor(self._color))
        p.setOpacity(1.0)

        for j, row in enumerate(self._piece):
            for i, cell in enumerate(row):
                if cell: self._draw_cell(p, (self._px + i) * C, (self._py + j) * C, C, QColor(self._color))

        px = BW + 14
        p.setPen(QColor(self.theme['fg'])); p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p.drawText(px, 22, "NEXT")
        for j, row in enumerate(self._nxt):
            for i, cell in enumerate(row):
                if cell: self._draw_cell(p, px + i * 30, 32 + j * 30, 30, QColor(self._ncol))
        labels = [("SCORE", self._score, self.theme['acc']),
                  ("LEVEL", self._level, self.theme['ylw']),
                  ("LINES", self._lines, self.theme['mnt'])]
        for n, (lbl, val, col) in enumerate(labels):
            p.setPen(QColor(self.theme['fg'])); p.setFont(QFont("Consolas", 9))
            p.drawText(px, 160 + n * 52, lbl)
            p.setPen(QColor(col)); p.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
            p.drawText(px, 180 + n * 52, str(val))

        tips = ["Strzalki/WASD", "Spacja=drop", "P=pauza", "R=restart"]
        p.setPen(QColor(self.theme['dim'])); p.setFont(QFont("Consolas", 9))
        for i, t in enumerate(tips): p.drawText(px, 340 + i * 18, t)

        draw_scanlines(p, self.width(), self.height())
        draw_vignette(p, self.width(), self.height())
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  3. PONG
# ════════════════════════════════════════════════════════════════════════════
class PongWidget(BaseGame):
    GAME_ID   = "pong"
    GAME_NAME = "Pong"
    W, H       = 1100, 720
    PAD_W, PAD_H = 20, 124
    BALL_R      = 12

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._ai_level = 2
        self._keys: set = set()

    def _tick_ms(self): return 16

    def _on_resize(self):
        if self.width() > 0 and self.height() > 0:
            scale = min(self.width() / 1100, self.height() / 720)
            self.PAD_H = max(40, int(124 * scale))
            self.PAD_W = max(8, int(20 * scale))
            self.BALL_R = max(5, int(12 * scale))

    def _init_game(self):
        self._lx = 20; self._ly = self.H // 2 - self.PAD_H // 2
        self._rx = self.W - 20 - self.PAD_W; self._ry = self.H // 2 - self.PAD_H // 2
        self._bx = float(self.W // 2); self._by = float(self.H // 2)
        spd = 4 + self._ai_level
        self._vx = float(random.choice([-1, 1]) * spd)
        self._vy = float(random.choice([-1, 1]) * (spd * 0.7))
        self._sl = 0; self._sr = 0
        self._trail: list = []
        self._max_score = 7
        self._keys.clear()

    def _set_ai(self, level: int):
        self._ai_level = max(1, min(3, level))

    def _tick(self):
        if not self._running: return
        spd = 6
        if Qt.Key.Key_Up   in self._keys or Qt.Key.Key_W in self._keys: self._ly = max(0, self._ly - spd)
        if Qt.Key.Key_Down in self._keys or Qt.Key.Key_S in self._keys: self._ly = min(self.H - self.PAD_H, self._ly + spd)

        ai_spd = [3, 5, 7][self._ai_level - 1]
        ctr = self._ry + self.PAD_H // 2
        if   self._by < ctr - 8: self._ry = max(0, self._ry - ai_spd)
        elif self._by > ctr + 8: self._ry = min(self.H - self.PAD_H, self._ry + ai_spd)

        self._trail.append((int(self._bx), int(self._by)))
        if len(self._trail) > 14: self._trail.pop(0)

        self._bx += self._vx; self._by += self._vy
        if self._by <= self.BALL_R:        self._by = float(self.BALL_R); self._vy *= -1
        if self._by >= self.H - self.BALL_R: self._by = float(self.H - self.BALL_R); self._vy *= -1

        if (self._bx - self.BALL_R <= self._lx + self.PAD_W and
                self._ly <= self._by <= self._ly + self.PAD_H and self._vx < 0):
            self._vx = min(abs(self._vx) * 1.04, 14)
            self._vy = (self._by - self._ly - self.PAD_H / 2) / (self.PAD_H / 2) * 6

        if (self._bx + self.BALL_R >= self._rx and
                self._ry <= self._by <= self._ry + self.PAD_H and self._vx > 0):
            self._vx = -min(abs(self._vx) * 1.04, 14)
            self._vy = (self._by - self._ry - self.PAD_H / 2) / (self.PAD_H / 2) * 6

        if self._bx < 0:
            self._sr += 1; self._reset_ball(-1)
        elif self._bx > self.W:
            self._sl += 1; self._set_score(self._sl * 10); self._reset_ball(1)

        if self._sl >= self._max_score or self._sr >= self._max_score:
            self._end_game(); return
        self.update()

    def _reset_ball(self, d):
        self._bx = float(self.W // 2); self._by = float(self.H // 2)
        spd = 4 + self._ai_level
        self._vx = float(d * spd); self._vy = float(random.choice([-1, 1]) * spd * 0.7)
        self._trail.clear()

    def keyPressEvent(self, e):
        self._keys.add(e.key())
        if e.key() == Qt.Key.Key_P: self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()

    def keyReleaseEvent(self, e):
        self._keys.discard(e.key()); e.accept()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        p.fillRect(self.rect(), QColor(self.theme['bg']))
        draw_grid_bg(p, W, H, 30, "#10102e")
        p.setPen(QPen(QColor(self.theme['brd']), 1))
        for y in range(0, H, 30): p.drawLine(0, y, W, y)

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_pong"))
            return

        p.setPen(QPen(QColor(self.theme['dim']), 2, Qt.PenStyle.DashLine))
        p.drawLine(W // 2, 0, W // 2, H)

        p.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
        p.setPen(QColor(self.theme['fg']))
        p.drawText(QRect(W // 4, 20, W // 4, 50), Qt.AlignmentFlag.AlignCenter, str(self._sl))
        p.drawText(QRect(W // 2, 20, W // 4, 50), Qt.AlignmentFlag.AlignCenter, str(self._sr))
        p.setFont(QFont("Consolas", 9)); p.setPen(QColor(self.theme['dim']))
        p.drawText(W // 4 - 20, 72, "GRACZ"); p.drawText(W // 2 + 20, 72, "AI")

        for i, (tx, ty) in enumerate(self._trail):
            al = int(200 * i / max(len(self._trail), 1))
            tc = QColor(self.theme['acc']); tc.setAlpha(al)
            r  = int(self.BALL_R * i / max(len(self._trail), 1))
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QBrush(tc))
            p.drawEllipse(tx - r, ty - r, r * 2, r * 2)

        glow_ellipse(p, int(self._bx), int(self._by), self.BALL_R, self.theme['acc'], 3)

        for lx, ly, col in [(self._lx, self._ly, self.theme['grn']), (self._rx, self._ry, self.theme['red'])]:
            # glow
            gc = QColor(col); gc.setAlpha(40)
            p.setBrush(QBrush(gc)); p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(lx-3, ly-3, self.PAD_W+6, self.PAD_H+6, 7, 7)
            lg = QLinearGradient(lx, ly, lx + self.PAD_W, ly + self.PAD_H)
            lg.setColorAt(0, QColor(col).lighter(140)); lg.setColorAt(1, QColor(col))
            p.setBrush(QBrush(lg)); p.setPen(QPen(QColor(col), 1))
            p.drawRoundedRect(lx, ly, self.PAD_W, self.PAD_H, 4, 4)

        p.setFont(QFont("Consolas", 8)); p.setPen(QColor(self.theme['dim']))
        ai_n = {1: "LATWY", 2: "SREDNI", 3: "TRUDNY"}
        p.drawText(W - 85, H - 10, f"AI: {ai_n[self._ai_level]}")
        p.drawText(10, H - 10, "P=pauza | R=restart")

        draw_scanlines(p, W, H)
        draw_vignette(p, W, H)
        if self._game_over:
            won = "WYGRALES!" if self._sl >= self._max_score else "PRZEGRALES"
            self._draw_overlay(p, won, f"{self._sl}:{self._sr}  |  R=restart")
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  4. MINESWEEPER (SAPER)
# ════════════════════════════════════════════════════════════════════════════
class MineWidget(BaseGame):
    GAME_ID  = "mines"
    GAME_NAME = "Saper"
    CELL = 54
    CONFIGS = {"Latwy": (9, 9, 10), "Sredni": (16, 16, 40), "Trudny": (16, 30, 99)}

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._diff = "Latwy"
        self._cx = 0; self._cy = 0; self._kb = False

    def _tick_ms(self): return 200

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0 and hasattr(self, '_cols'):
            self.CELL = max(8, min(W // self._cols, (H - 40) // self._rows))
        elif W > 0 and H > 0:
            self.CELL = max(8, min(W // 9, (H - 40) // 9))
    def _tick(self):    self._elapsed += 1; self.update()

    def _init_game(self):
        cols, rows, mines = self.CONFIGS[self._diff]
        self._cols, self._rows, self._mine_count = cols, rows, mines
        self._board    = [[0] * cols for _ in range(rows)]
        self._revealed = [[False] * cols for _ in range(rows)]
        self._flagged  = [[False] * cols for _ in range(rows)]
        self._first    = True; self._elapsed = 0; self._flags = 0
        self._cx = cols // 2; self._cy = rows // 2; self._kb = False
        self._set_score(0)

    def _place_mines(self, sx, sy):
        safe = {(sy + dy, sx + dx) for dy in range(-1, 2) for dx in range(-1, 2)}
        pos  = [(r, c) for r in range(self._rows) for c in range(self._cols) if (r, c) not in safe]
        random.shuffle(pos)
        for r, c in pos[:self._mine_count]: self._board[r][c] = -1
        for r in range(self._rows):
            for c in range(self._cols):
                if self._board[r][c] == -1: continue
                self._board[r][c] = sum(
                    1 for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                    if 0 <= r + dr < self._rows and 0 <= c + dc < self._cols and self._board[r + dr][c + dc] == -1)

    def _reveal(self, x, y):
        if self._first: self._place_mines(x, y); self._first = False
        if self._revealed[y][x] or self._flagged[y][x]: return
        self._revealed[y][x] = True
        if self._board[y][x] == -1:
            for r in range(self._rows):
                for c in range(self._cols):
                    if self._board[r][c] == -1: self._revealed[r][c] = True
            self._end_game(); return
        if self._board[y][x] == 0:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0: continue
                    nx, ny = x + dc, y + dr
                    if 0 <= nx < self._cols and 0 <= ny < self._rows and not self._revealed[ny][nx]:
                        self._reveal(nx, ny)
        unrevealed = sum(not self._revealed[r][c]
                         for r in range(self._rows) for c in range(self._cols))
        if unrevealed == self._mine_count:
            self._set_score(max(1, 1000 - self._elapsed * 2 + self._rows * self._cols * 2))
            self._end_game()

    def _flag(self, x, y):
        if self._revealed[y][x]: return
        self._flagged[y][x] = not self._flagged[y][x]
        self._flags += 1 if self._flagged[y][x] else -1
        self.update()

    def _chord(self, x, y):
        if not self._revealed[y][x] or self._board[y][x] <= 0: return
        flags = sum(1 for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                    if 0 <= y + dr < self._rows and 0 <= x + dc < self._cols and self._flagged[y + dr][x + dc])
        if flags == self._board[y][x]:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0: continue
                    nx, ny = x + dc, y + dr
                    if 0 <= nx < self._cols and 0 <= ny < self._rows and not self._flagged[ny][nx]:
                        self._reveal(nx, ny)

    def mousePressEvent(self, ev):
        if self._game_over or not self._running: return
        self._kb = False
        C = self.CELL
        x = int(ev.position().x() // C)
        y = int((ev.position().y() - 40) // C)
        if 0 <= x < self._cols and 0 <= y < self._rows:
            if ev.button() == Qt.MouseButton.LeftButton:
                if self._revealed[y][x]: self._chord(x, y)
                else: self._reveal(x, y)
            elif ev.button() == Qt.MouseButton.RightButton:
                self._flag(x, y)
        self.update()

    def _key(self, e):
        if not self._running: return
        self._kb = True; k = e.key()
        if   k == Qt.Key.Key_Left  and self._cx > 0:              self._cx -= 1
        elif k == Qt.Key.Key_Right and self._cx < self._cols - 1: self._cx += 1
        elif k == Qt.Key.Key_Up    and self._cy > 0:              self._cy -= 1
        elif k == Qt.Key.Key_Down  and self._cy < self._rows - 1: self._cy += 1
        elif k in (Qt.Key.Key_Space, Qt.Key.Key_Return):
            if self._revealed[self._cy][self._cx]: self._chord(self._cx, self._cy)
            else: self._reveal(self._cx, self._cy)
        elif k == Qt.Key.Key_F: self._flag(self._cx, self._cy)
        self.update()

    NUM_C = ["", "#89b4fa", "#a6e3a1", "#f38ba8", "#89dceb", "#f38ba8", "#94e2d5", "#cdd6f4", "#6c7086"]

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        C = self.CELL
        p.fillRect(self.rect(), QColor(self.theme['bg']))
        draw_grid_bg(p, self.width(), self.height(), self.CELL, "#0e0e28")

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_mines"))
            return

        p.fillRect(0, 0, self.width(), 40, QColor(self.theme['card']))
        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(self.theme['red']))
        p.drawText(10, 26, f"Miny: {self._mine_count - self._flags}")
        p.setPen(QColor(self.theme['acc']))
        p.drawText(self.width() // 2 - 40, 26, f"Czas: {self._elapsed // 5}s")

        for ry in range(self._rows):
            for cx in range(self._cols):
                x0, y0 = cx * C, ry * C + 40
                is_cur = self._kb and cx == self._cx and ry == self._cy
                if self._revealed[ry][cx]:
                    bg = QColor(self.theme['red']) if self._board[ry][cx] == -1 else QColor(self.theme['card'])
                    p.fillRect(x0, y0, C, C, bg)
                    p.setPen(QColor(self.theme['brd'])); p.drawRect(x0, y0, C, C)
                    if self._board[ry][cx] > 0:
                        p.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
                        p.setPen(QColor(self.NUM_C[self._board[ry][cx]]))
                        p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, str(self._board[ry][cx]))
                    elif self._board[ry][cx] == -1:
                        p.setFont(QFont("Arial", 13)); p.setPen(QColor(self.theme['fg']))
                        p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, "*")
                else:
                    base = QColor(self.theme['acc']) if is_cur else QColor(self.theme['card2'])
                    if is_cur: base.setAlphaF(0.45)
                    p.fillRect(x0 + 1, y0 + 1, C - 2, C - 2, base)
                    p.setPen(QColor(self.theme['brd'])); p.drawRect(x0, y0, C, C)
                    p.setPen(QColor(self.theme['fg'])); p.drawLine(x0 + 1, y0 + 1, x0 + C - 2, y0 + 1); p.drawLine(x0 + 1, y0 + 1, x0 + 1, y0 + C - 2)
                    p.setPen(QColor(self.theme['bg'])); p.drawLine(x0 + C - 1, y0 + 1, x0 + C - 1, y0 + C - 1); p.drawLine(x0 + 1, y0 + C - 1, x0 + C - 1, y0 + C - 1)
                    if self._flagged[ry][cx]:
                        p.setFont(QFont("Arial", 11)); p.setPen(QColor(self.theme['red']))
                        p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, "F")

        if self._game_over:
            won = self._score > 0
            msg = "WYGRANA!" if won else "BOOM!"
            sub = (tr("ov_mines_result").format(t=self._elapsed//5, s=self._score) if won else tr("ov_mines_hit") + "  R=restart")
            self._draw_overlay(p, msg, sub)
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  5. BREAKOUT
# ════════════════════════════════════════════════════════════════════════════
class BreakoutWidget(BaseGame):
    GAME_ID   = "breakout"
    GAME_NAME = "Breakout"
    W, H       = 1100, 820
    PAD_W, PAD_H = 154, 20
    BALL_R      = 14
    ROWS_B, COLS_B = 6, 14
    BRICK_H, BRICK_GAP = 36, 5

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._keys: set = set()
        self._level = 1; self._lives = 3

    def _tick_ms(self): return 14

    def _on_resize(self):
        if self.width() > 0 and self.height() > 0:
            scale = min(self.width() / 1100, self.height() / 820)
            self.PAD_W = max(60, int(154 * scale))
            self.PAD_H = max(8, int(20 * scale))
            self.BALL_R = max(5, int(14 * scale))
            self.BRICK_H = max(12, int(36 * scale))
            self.BRICK_GAP = max(2, int(5 * scale))

    def _init_game(self):
        self._px = self.W // 2 - self.PAD_W // 2; self._py = self.H - 40
        self._bx = float(self.W // 2); self._by = float(self._py - self.BALL_R - 2)
        self._ball_on_pad = True
        self._lives = 3; self._level = 1
        self._bricks = self._make_bricks(); self._particles: list = []
        self._keys.clear(); self._set_score(0)
        spd = 4 + self._level; self._vx = float(random.choice([-1, 1]) * spd); self._vy = float(-spd)

    def _make_bricks(self):
        bw = (self.W - 20 - self.BRICK_GAP * (self.COLS_B - 1)) // self.COLS_B
        COLORS = [self.theme['red'], self.theme['org'], self.theme['ylw'],
                  self.theme['grn'], self.theme['mnt'], self.theme['lav']]
        bricks = []
        for r in range(self.ROWS_B):
            for c in range(self.COLS_B):
                x = 10 + c * (bw + self.BRICK_GAP); y = 50 + r * (self.BRICK_H + self.BRICK_GAP)
                hp = max(1, self.ROWS_B - r - (self._level - 1))
                bricks.append({'x': x, 'y': y, 'w': bw, 'h': self.BRICK_H, 'hp': hp, 'max_hp': hp, 'color': COLORS[r % len(COLORS)]})
        return bricks

    def _tick(self):
        if not self._running: return
        spd = 7
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys: self._px = max(0, self._px - spd)
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys: self._px = min(self.W - self.PAD_W, self._px + spd)

        if self._ball_on_pad:
            self._bx = float(self._px + self.PAD_W // 2); self._by = float(self._py - self.BALL_R - 2)
        else:
            self._bx += self._vx; self._by += self._vy
            if self._bx <= self.BALL_R:         self._bx = float(self.BALL_R);  self._vx *= -1
            if self._bx >= self.W - self.BALL_R: self._bx = float(self.W - self.BALL_R); self._vx *= -1
            if self._by <= self.BALL_R:          self._by = float(self.BALL_R);  self._vy *= -1
            if (self._py <= self._by + self.BALL_R <= self._py + self.PAD_H and
                    self._px <= self._bx <= self._px + self.PAD_W and self._vy > 0):
                self._vy = -abs(self._vy)
                self._vx = (self._bx - self._px - self.PAD_W / 2) / (self.PAD_W / 2) * 7

            for brick in self._bricks[:]:
                bx, by, bw, bh = brick['x'], brick['y'], brick['w'], brick['h']
                if bx - self.BALL_R < self._bx < bx + bw + self.BALL_R and by - self.BALL_R < self._by < by + bh + self.BALL_R:
                    brick['hp'] -= 1; self._vy *= -1
                    pts = 10 * brick['max_hp'] * self._level
                    self._set_score(self._score + pts)
                    for _ in range(6):
                        self._particles.append({'x': float(bx + bw // 2), 'y': float(by + bh // 2),
                            'vx': random.uniform(-3, 3), 'vy': random.uniform(-4, 0),
                            'life': random.randint(15, 30), 'color': brick['color']})
                    if brick['hp'] <= 0: self._bricks.remove(brick)
                    break

            if self._by > self.H + 20:
                self._lives -= 1
                if self._lives <= 0: self._end_game(); return
                self._ball_on_pad = True

            if not self._bricks:
                self._level += 1; self._bricks = self._make_bricks(); self._ball_on_pad = True
                spd2 = 4 + self._level; self._vx = float(random.choice([-1, 1]) * spd2); self._vy = float(-spd2)

        for pt in self._particles[:]:
            pt['x'] += pt['vx']; pt['y'] += pt['vy']; pt['vy'] += 0.3; pt['life'] -= 1
            if pt['life'] <= 0: self._particles.remove(pt)
        self.update()

    def keyPressEvent(self, e):
        self._keys.add(e.key())
        if e.key() == Qt.Key.Key_Space and self._ball_on_pad: self._ball_on_pad = False
        elif e.key() == Qt.Key.Key_P: self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()

    def keyReleaseEvent(self, e):
        self._keys.discard(e.key()); e.accept()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        p.fillRect(self.rect(), QColor(self.theme['bg']))
        draw_grid_bg(p, W, H, 28, "#10102a")
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_breakout")); return

        for brick in self._bricks:
            bx, by, bw, bh = brick['x'], brick['y'], brick['w'], brick['h']
            ratio = brick['hp'] / brick['max_hp']
            col = QColor(brick['color']).darker(int(100 + 60 * (1 - ratio)))
            p.setBrush(QBrush(col)); p.setPen(QPen(QColor(self.theme['bg']), 1))
            p.drawRoundedRect(bx, by, bw, bh, 3, 3)
            light = QColor(brick['color']).lighter(150); light.setAlpha(80)
            p.fillRect(bx + 2, by + 2, bw - 4, 4, light)
            if brick['max_hp'] > 1:
                p.setFont(QFont("Consolas", 8, QFont.Weight.Bold)); p.setPen(QColor(self.theme['fg']))
                p.drawText(QRect(bx, by, bw, bh), Qt.AlignmentFlag.AlignCenter, str(brick['hp']))

        for pt in self._particles:
            al = int(255 * pt['life'] / 30); col = QColor(pt['color']); col.setAlpha(max(0, al))
            p.setBrush(QBrush(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(int(pt['x']) - 3, int(pt['y']) - 3, 6, 6)

        lg = QLinearGradient(self._px, self._py, self._px + self.PAD_W, self._py + self.PAD_H)
        lg.setColorAt(0, QColor(self.theme['acc']).lighter(130)); lg.setColorAt(1, QColor(self.theme['acc']))
        p.setBrush(QBrush(lg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(int(self._px), self._py, self.PAD_W, self.PAD_H, 5, 5)

        rg = QRadialGradient(self._bx, self._by, self.BALL_R)
        rg.setColorAt(0, QColor(self.theme['fg'])); rg.setColorAt(1, QColor(self.theme['lav']))
        p.setBrush(QBrush(rg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(int(self._bx) - self.BALL_R, int(self._by) - self.BALL_R, self.BALL_R * 2, self.BALL_R * 2)

        if self._ball_on_pad:
            p.setFont(QFont("Consolas", 9)); p.setPen(QColor(self.theme['dim']))
            p.drawText(int(self._bx) - 44, int(self._by) - 14, "SPACJA = start")

        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(self.theme['acc'])); p.drawText(8, 22, f"SCORE: {self._score}")
        p.setPen(QColor(self.theme['ylw'])); p.drawText(W // 2 - 40, 22, f"LEVEL: {self._level}")
        p.setPen(QColor(self.theme['red'])); p.drawText(W - 90, 22, "<3 " * self._lives)

        draw_scanlines(p, W, H)
        draw_vignette(p, W, H)
        if self._game_over:  self._draw_overlay(p, "GAME OVER", tr("ov_result_lvl").format(s=self._score, l=self._level))
        elif not self._running: self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  6. 2048
# ════════════════════════════════════════════════════════════════════════════
class Game2048Widget(BaseGame):
    GAME_ID  = "g2048"
    GAME_NAME = "2048"
    SIZE, CELL = 4, 168

    TILE_COLS = {
        0: ("#3d3d5c", "#3d3d5c"), 2: ("#eee4da", "#776e65"), 4: ("#ede0c8", "#776e65"),
        8: ("#f2b179", "#f9f6f2"), 16: ("#f59563", "#f9f6f2"), 32: ("#f67c5f", "#f9f6f2"),
        64: ("#f65e3b", "#f9f6f2"), 128: ("#edcf72", "#f9f6f2"), 256: ("#edcc61", "#f9f6f2"),
        512: ("#edc850", "#f9f6f2"), 1024: ("#edc53f", "#f9f6f2"), 2048: ("#edc22e", "#f9f6f2"),
    }

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        GAP = 8; gs = self.SIZE * self.CELL + (self.SIZE + 1) * GAP
        self._best = 0; self._won = False; self._won_shown = False

    def _tick_ms(self): return 200

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            GAP = 8
            avail = min(W - 160, H - 60)
            self.CELL = max(40, (avail - (self.SIZE + 1) * GAP) // self.SIZE)
    def _tick(self):    pass

    def _init_game(self):
        self._grid = [[0] * self.SIZE for _ in range(self.SIZE)]
        self._won = False; self._won_shown = False
        self._spawn(); self._spawn(); self._set_score(0)

    def _spawn(self):
        empty = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE) if self._grid[r][c] == 0]
        if empty:
            r, c = random.choice(empty); self._grid[r][c] = 4 if random.random() < 0.1 else 2

    def _slide(self, row):
        nums = [x for x in row if x]; merged = []; pts = 0; i = 0
        while i < len(nums):
            if i + 1 < len(nums) and nums[i] == nums[i + 1]:
                v = nums[i] * 2; merged.append(v); pts += v; i += 2
            else: merged.append(nums[i]); i += 1
        return merged + [0] * (self.SIZE - len(merged)), pts

    def _move(self, direction):
        old = [row[:] for row in self._grid]; total = 0
        if direction in ("left", "right"):
            for r in range(self.SIZE):
                row = self._grid[r][:]
                if direction == "right": row = row[::-1]
                nr, pts = self._slide(row)
                if direction == "right": nr = nr[::-1]
                self._grid[r] = nr; total += pts
        else:
            for c in range(self.SIZE):
                col = [self._grid[r][c] for r in range(self.SIZE)]
                if direction == "down": col = col[::-1]
                nc, pts = self._slide(col)
                if direction == "down": nc = nc[::-1]
                for r in range(self.SIZE): self._grid[r][c] = nc[r]
                total += pts
        changed = any(self._grid[r][c] != old[r][c] for r in range(self.SIZE) for c in range(self.SIZE))
        if changed:
            self._set_score(self._score + total)
            if self._score > self._best: self._best = self._score
            self._spawn()
            if not self._won and any(self._grid[r][c] == 2048 for r in range(self.SIZE) for c in range(self.SIZE)):
                self._won = True
        return changed

    def _has_moves(self):
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self._grid[r][c] == 0: return True
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.SIZE and 0 <= nc < self.SIZE and self._grid[nr][nc] == self._grid[r][c]: return True
        return False

    def _key(self, e):
        if not self._running: return
        dm = {Qt.Key.Key_Left: "left", Qt.Key.Key_A: "left", Qt.Key.Key_Right: "right", Qt.Key.Key_D: "right",
              Qt.Key.Key_Up: "up",   Qt.Key.Key_W: "up",   Qt.Key.Key_Down: "down",  Qt.Key.Key_S: "down"}
        if e.key() in dm:
            self._move(dm[e.key()])
            if not self._has_moves(): self._end_game()
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        C = self.CELL; GAP = 8; OFF = 50
        p.fillRect(self.rect(), QColor(self.theme['bg']))

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_2048")); return

        gs = self.SIZE * C + (self.SIZE + 1) * GAP
        p.fillRect(GAP, OFF, gs, gs, QColor(self.theme['card']))
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                x = GAP + c * (C + GAP) + GAP; y = OFF + r * (C + GAP) + GAP
                val = self._grid[r][c]
                bg, fg = self.TILE_COLS.get(val, ("#1e1e2e", "#cdd6f4"))
                p.setBrush(QBrush(QColor(bg))); p.setPen(Qt.PenStyle.NoPen)
                p.drawRoundedRect(x, y, C, C, 6, 6)
                if val > 0:
                    fs = 26 if val < 100 else (20 if val < 1000 else 15)
                    p.setFont(QFont("Consolas", fs, QFont.Weight.Bold))
                    p.setPen(QColor(fg))
                    p.drawText(QRect(x, y, C, C), Qt.AlignmentFlag.AlignCenter, str(val))

        px = gs + GAP * 2 + 10
        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold)); p.setPen(QColor(self.theme['fg']))
        p.drawText(px, OFF + 22, "SCORE")
        p.setPen(QColor(self.theme['acc'])); p.setFont(QFont("Consolas", 15, QFont.Weight.Bold))
        p.drawText(px, OFF + 46, str(self._score))
        p.setFont(QFont("Consolas", 9)); p.setPen(QColor(self.theme['fg']))
        p.drawText(px, OFF + 78, "BEST")
        p.setPen(QColor(self.theme['ylw'])); p.drawText(px, OFF + 96, str(self._best))
        p.setPen(QColor(self.theme['dim'])); p.setFont(QFont("Consolas", 8))
        for i, t in enumerate(["Strzalki/WASD", "P=pauza", "R=restart", "", "Polacz kafelki!", "Cel: 2048!"]):
            p.drawText(px, OFF + 130 + i * 16, t)

        if self._won and not self._won_shown:
            self._won_shown = True
            self._draw_overlay(p, "WYGRALES! 2048!", "Kontynuuj lub R=restart")
        elif self._game_over: self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running: self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  7. SPACE INVADERS
# ════════════════════════════════════════════════════════════════════════════
class SpaceInvadersWidget(BaseGame):
    GAME_ID   = "space"
    GAME_NAME = "Space Invaders"
    W, H      = 1100, 820
    P_W, P_H  = 82, 20
    ROWS_I    = 4
    COLS_I    = 10
    BULLET_W  = 4
    BULLET_H  = 12

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._keys: set = set()
        self._level = 1

    def _tick_ms(self): return 30

    def _on_resize(self):
        if self.width() > 0 and self.height() > 0:
            scale = min(self.width() / 1100, self.height() / 820)
            self.P_W = max(40, int(82 * scale))
            self.P_H = max(10, int(20 * scale))

    def _init_game(self):
        self._px    = float(self.W // 2 - self.P_W // 2)
        self._py    = self.H - 50
        self._pbullets: list = []
        self._ebullets: list = []
        self._p_shoot_cd = 0
        self._level = 1
        self._lives = 3
        self._particles: list = []
        self._alien_dir   = 1
        self._alien_step  = 0
        self._alien_drop  = False
        self._alien_timer = 0
        self._alien_speed = 22
        self._e_shoot_cd  = 0
        self._shields     = self._make_shields()
        self._aliens      = self._make_aliens()
        self._keys.clear()
        self._set_score(0)

    def _make_aliens(self):
        aliens = []
        GAP_X, GAP_Y = 50, 42
        OX, OY = 60, 70
        for r in range(self.ROWS_I):
            for c in range(self.COLS_I):
                aliens.append({"x": OX + c * GAP_X, "y": OY + r * GAP_Y, "row": r, "alive": True, "frame": 0})
        return aliens

    def _make_shields(self):
        shields = []
        for sx in [100, 220, 340, 460]:
            block = []
            for br in range(3):
                for bc in range(5):
                    block.append([sx + bc * 10, self.H - 100 + br * 10, 10, True])
            shields.append(block)
        return shields

    def _alien_alive_list(self):
        return [a for a in self._aliens if a["alive"]]

    def _tick(self):
        if not self._running: return
        spd = 6
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys: self._px = max(0, self._px - spd)
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys: self._px = min(self.W - self.P_W, self._px + spd)

        if self._p_shoot_cd > 0: self._p_shoot_cd -= 1
        if (Qt.Key.Key_Space in self._keys) and self._p_shoot_cd == 0:
            self._pbullets.append([self._px + self.P_W // 2 - 2, float(self._py - self.P_H)])
            self._p_shoot_cd = 14

        for b in self._pbullets: b[1] -= 11
        self._pbullets = [b for b in self._pbullets if b[1] > 0]

        self._alien_timer += 1
        move_speed = max(4, self._alien_speed - self._level * 2)
        if self._alien_timer >= move_speed:
            self._alien_timer = 0
            alive = self._alien_alive_list()
            if not alive:
                self._level += 1; self._aliens = self._make_aliens(); return
            rightmost = max(a["x"] for a in alive)
            leftmost  = min(a["x"] for a in alive)
            lowest    = max(a["y"] for a in alive)
            if lowest >= self._py - 20:
                self._end_game(); return
            if self._alien_drop:
                for a in self._aliens: a["y"] += 16
                self._alien_dir *= -1; self._alien_drop = False
            else:
                for a in self._aliens: a["x"] += self._alien_dir * 18; a["frame"] ^= 1
                if (self._alien_dir == 1 and rightmost + 18 >= self.W - 30) or \
                   (self._alien_dir == -1 and leftmost + 18 <= 30):
                    self._alien_drop = True

        self._e_shoot_cd -= 1
        if self._e_shoot_cd <= 0:
            alive = self._alien_alive_list()
            if alive:
                shooter = random.choice(alive)
                self._ebullets.append([shooter["x"] + 18, float(shooter["y"] + 28)])
            self._e_shoot_cd = max(18, 60 - self._level * 5)

        for b in self._ebullets: b[1] += 7
        self._ebullets = [b for b in self._ebullets if b[1] < self.H]

        for b in self._pbullets[:]:
            for a in self._aliens:
                if not a["alive"]: continue
                if a["x"] <= b[0] <= a["x"] + 34 and a["y"] <= b[1] <= a["y"] + 28:
                    a["alive"] = False
                    self._pbullets.remove(b)
                    pts = (self.ROWS_I - a["row"]) * 10
                    self._set_score(self._score + pts)
                    for _ in range(8):
                        self._particles.append({"x": float(a["x"] + 17), "y": float(a["y"] + 14),
                            "vx": random.uniform(-3, 3), "vy": random.uniform(-3, 1), "life": 18, "col": self.theme["ylw"]})
                    break

        for b in self._ebullets[:]:
            if (self._px <= b[0] <= self._px + self.P_W and self._py <= b[1] <= self._py + self.P_H):
                self._ebullets.remove(b)
                self._lives -= 1
                if self._lives <= 0: self._end_game(); return

        all_bullets = [(b, True) for b in self._pbullets] + [(b, False) for b in self._ebullets]
        for b, is_player in all_bullets:
            for shield in self._shields:
                for seg in shield:
                    sx, sy, sw, alive = seg
                    if alive and sx <= b[0] <= sx + sw and sy <= b[1] <= sy + 10:
                        seg[3] = False
                        if is_player and b in self._pbullets: self._pbullets.remove(b)
                        elif not is_player and b in self._ebullets: self._ebullets.remove(b)
                        break

        for pt in self._particles[:]:
            pt["x"] += pt["vx"]; pt["y"] += pt["vy"]; pt["life"] -= 1
            if pt["life"] <= 0: self._particles.remove(pt)
        self.update()

    def keyPressEvent(self, e):
        self._keys.add(e.key())
        if e.key() == Qt.Key.Key_P:   self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()

    def keyReleaseEvent(self, e):
        self._keys.discard(e.key()); e.accept()

    def _draw_alien(self, p, a, col):
        x, y, fr = int(a["x"]), int(a["y"]), a["frame"]
        r = a["row"]
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(col)))
        if r == 0:
            pts = [(3, 12), (6, 8), (10, 8), (12, 4), (22, 4), (24, 8), (28, 8), (31, 12)] if fr == 0 else \
                  [(2, 13), (6, 9), (10, 9), (12, 5), (22, 5), (24, 9), (28, 9), (32, 13)]
            path = QPainterPath()
            path.moveTo(x + pts[0][0], y + pts[0][1])
            for px2, py2 in pts[1:]: path.lineTo(x + px2, y + py2)
            path.closeSubpath(); p.drawPath(path)
        elif r == 1:
            if fr == 0:
                for rx, ry, rw, rh in [(6, 0, 20, 4), (4, 4, 24, 4), (0, 8, 32, 4), (4, 12, 6, 4), (22, 12, 6, 4)]:
                    p.drawRect(x + rx, y + ry, rw, rh)
            else:
                for rx, ry, rw, rh in [(6, 0, 20, 4), (4, 4, 24, 4), (0, 8, 32, 4), (0, 12, 6, 4), (26, 12, 6, 4)]:
                    p.drawRect(x + rx, y + ry, rw, rh)
        else:
            for rx, ry, rw, rh in [(10, 0, 12, 4), (6, 4, 20, 4), (2, 8, 28, 4), (6, 12, 8, 4), (18, 12, 8, 4)]:
                p.drawRect(x + rx, y + ry, rw, rh)
            if fr == 1:
                p.drawRect(x, y + 12, 4, 4); p.drawRect(x + 28, y + 12, 4, 4)

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        g_si = QLinearGradient(0,0,0,H)
        g_si.setColorAt(0, QColor("#0a0a20")); g_si.setColorAt(1, QColor("#0d0d1a"))
        p.fillRect(self.rect(), QBrush(g_si))
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_space")); return

        random.seed(42)
        p.setPen(QPen(QColor(self.theme["dim"]), 1))
        for _ in range(60): p.drawPoint(random.randint(0, W), random.randint(0, H))
        random.seed()

        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(self.theme["acc"])); p.drawText(8, 22, f"SCORE: {self._score}")
        p.setPen(QColor(self.theme["red"])); p.drawText(W // 2 - 40, 22, "❤ " * self._lives)
        p.setPen(QColor(self.theme["ylw"])); p.drawText(W - 80, 22, f"LVL: {self._level}")

        p.setPen(QPen(QColor(self.theme["grn"]), 2)); p.drawLine(0, H - 28, W, H - 28)

        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QBrush(QColor(self.theme["grn"])))
        for shield in self._shields:
            for sx, sy, sw, alive in shield:
                if alive: p.drawRect(sx, sy, sw, 10)

        colors = [self.theme["ylw"], self.theme["lav"], self.theme["acc"], self.theme["mnt"]]
        for a in self._aliens:
            if a["alive"]: self._draw_alien(p, a, colors[min(a["row"], len(colors) - 1)])

        p.setBrush(QBrush(QColor(self.theme["grn"]))); p.setPen(Qt.PenStyle.NoPen)
        px, py = int(self._px), self._py
        p.drawRect(px + 4, py + 4, self.P_W - 8, self.P_H - 4)
        p.drawRect(px + self.P_W // 2 - 3, py - 6, 6, 10)

        p.setBrush(QBrush(QColor(self.theme["grn"])))
        for b in self._pbullets: p.drawRect(int(b[0]), int(b[1]), self.BULLET_W, self.BULLET_H)
        p.setBrush(QBrush(QColor(self.theme["red"])))
        for b in self._ebullets: p.drawRect(int(b[0]) - 2, int(b[1]), self.BULLET_W, self.BULLET_H)

        for pt in self._particles:
            col = QColor(pt["col"]); col.setAlpha(int(255 * pt["life"] / 18))
            p.setBrush(QBrush(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(int(pt["x"]) - 3, int(pt["y"]) - 3, 6, 6)

        draw_scanlines(p, W, H, 20)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  8. FROGGER
# ════════════════════════════════════════════════════════════════════════════
class FroggerWidget(BaseGame):
    GAME_ID   = "frogger"
    GAME_NAME = "Frogger"
    W, H      = 900, 770
    CELL      = 64
    COLS      = 14
    ROWS      = 12

    def _on_resize(self):
        if self.width() > 0 and self.height() > 0:
            self.CELL = max(20, min(self.width() // self.COLS, self.height() // self.ROWS))
            if hasattr(self, '_lanes'):
                for lane in self._lanes:
                    cnt = len(lane["objs"])
                    spacing = self.W / cnt
                    for i, obj in enumerate(lane["objs"]):
                        obj["x"] = float(i * spacing)

    LANE_CFG = [
        (1,  "road", 1.6,  1, 3),
        (2,  "road", 2.2, -1, 2),
        (3,  "road", 1.4,  1, 4),
        (4,  "road", 2.6, -1, 2),
        (6,  "log",  1.0,  1, 3),
        (7,  "log",  1.4, -1, 2),
        (8,  "log",  1.8,  1, 2),
        (9,  "log",  1.2, -1, 3),
    ]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._move_cd = 0

    def _tick_ms(self): return 25

    def _init_game(self):
        self._fx = 7; self._fy = 11
        self._on_log = False; self._log_vx = 0.0
        self._frog_x = float(self._fx)
        self._lives  = 3; self._best_row = 11; self._move_cd = 0
        self._lanes  = self._make_lanes(); self._particles: list = []
        self._set_score(0)

    def _make_lanes(self):
        lanes = []
        C = self.CELL
        for row, ltype, spd, dr, cnt in self.LANE_CFG:
            objs = []
            spacing = self.W / cnt
            for i in range(cnt):
                objs.append({"x": float(i * spacing), "w": C * (3 if ltype == "log" else 2), "type": ltype})
            lanes.append({"row": row, "type": ltype, "speed": spd, "dir": dr, "objs": objs})
        return lanes

    def _tick(self):
        if not self._running: return
        if self._move_cd > 0: self._move_cd -= 1
        C = self.CELL
        self._on_log = False; self._log_vx = 0.0
        for lane in self._lanes:
            dx = lane["speed"] * lane["dir"]
            for obj in lane["objs"]:
                obj["x"] += dx
                if obj["x"] > self.W: obj["x"] -= self.W + obj["w"]
                elif obj["x"] + obj["w"] < 0: obj["x"] += self.W + obj["w"]
            if lane["row"] == self._fy and lane["type"] == "log":
                frog_cx = self._frog_x * C + C // 2
                for obj in lane["objs"]:
                    if obj["x"] <= frog_cx <= obj["x"] + obj["w"]:
                        self._on_log = True; self._log_vx = dx; break

        if self._on_log: self._frog_x += self._log_vx / C
        if 6 <= self._fy <= 9 and not self._on_log: self._die(); return
        if self._frog_x < 0 or self._frog_x >= self.COLS: self._die(); return

        frog_r = QRect(int(self._frog_x) * C + 4, self._fy * C + 4, C - 8, C - 8)
        for lane in self._lanes:
            if lane["row"] != self._fy or lane["type"] != "road": continue
            for obj in lane["objs"]:
                car_r = QRect(int(obj["x"]), lane["row"] * C + 4, obj["w"], C - 8)
                if frog_r.intersects(car_r): self._die(); return

        if self._fy == 0:
            self._set_score(self._score + 100 + self._lives * 10)
            self._fx = 7; self._frog_x = 7.0; self._fy = 11; self._best_row = 11

        if self._fy < self._best_row:
            self._best_row = self._fy; self._set_score(self._score + 5)

        for pt in self._particles[:]:
            pt["x"] += pt["vx"]; pt["y"] += pt["vy"]; pt["life"] -= 1
            if pt["life"] <= 0: self._particles.remove(pt)
        self.update()

    def _die(self):
        for _ in range(10):
            self._particles.append({"x": float(int(self._frog_x) * self.CELL + 20),
                "y": float(self._fy * self.CELL + 20),
                "vx": random.uniform(-4, 4), "vy": random.uniform(-4, 2),
                "life": 20, "col": self.theme["grn"]})
        self._lives -= 1
        self._fx = 7; self._frog_x = 7.0; self._fy = 11; self._best_row = 11
        if self._lives <= 0: self._end_game()

    def _key(self, e):
        if not self._running or self._move_cd > 0: return
        k = e.key(); moved = False
        if   k in (Qt.Key.Key_Up,    Qt.Key.Key_W): self._fy = max(0, self._fy - 1);              moved = True
        elif k in (Qt.Key.Key_Down,  Qt.Key.Key_S): self._fy = min(self.ROWS - 1, self._fy + 1); moved = True
        elif k in (Qt.Key.Key_Left,  Qt.Key.Key_A): self._frog_x = max(0, self._frog_x - 1);     moved = True
        elif k in (Qt.Key.Key_Right, Qt.Key.Key_D): self._frog_x = min(self.COLS - 1, self._frog_x + 1); moved = True
        if moved: self._move_cd = 6

    ROAD_ROWS  = {1, 2, 3, 4}
    RIVER_ROWS = {6, 7, 8, 9}

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        C = self.CELL
        if not self._running and not self._game_over:
            p.fillRect(self.rect(), QColor(self.theme["bg"]))
            self._draw_overlay(p, tr("ov_start_frogger")); return

        for row in range(self.ROWS):
            if row in self.ROAD_ROWS:   bg = QColor(self.theme["card2"])
            elif row in self.RIVER_ROWS: bg = QColor("#1a4a7a")
            elif row in (5, 10, 11):     bg = QColor("#2d4a2d")
            elif row == 0:               bg = QColor("#1a6a1a")
            else:                        bg = QColor(self.theme["bg"])
            p.fillRect(0, row * C, W, C, bg)

        p.setPen(QPen(QColor(self.theme["dim"]), 1, Qt.PenStyle.DashLine))
        for row in self.ROAD_ROWS: p.drawLine(0, row * C + C // 2, W, row * C + C // 2)

        for lane in self._lanes:
            for obj in lane["objs"]:
                x = int(obj["x"]); y = lane["row"] * C
                if obj["type"] == "road":
                    col_car = [self.theme["red"], self.theme["ylw"], self.theme["acc"], self.theme["lav"]][lane["row"] % 4]
                    p.setBrush(QBrush(QColor(col_car))); p.setPen(Qt.PenStyle.NoPen)
                    p.drawRoundedRect(x + 2, y + 6, obj["w"] - 4, C - 12, 5, 5)
                    p.setBrush(QBrush(QColor(self.theme["bg"])))
                    ww = (obj["w"] - 20) // 2
                    p.drawRect(x + 8, y + 10, ww, C - 22); p.drawRect(x + 12 + ww, y + 10, ww, C - 22)
                else:
                    p.setBrush(QBrush(QColor("#5c3d1e"))); p.setPen(QPen(QColor("#7a5228"), 1))
                    p.drawRoundedRect(x, y + 8, obj["w"], C - 16, 6, 6)

        for pt in self._particles:
            col = QColor(pt["col"]); col.setAlpha(int(255 * pt["life"] / 20))
            p.setBrush(QBrush(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(int(pt["x"]) - 4, int(pt["y"]) - 4, 8, 8)

        fx = int(self._frog_x) * C; fy = self._fy * C
        p.setBrush(QBrush(QColor(self.theme["grn"]))); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(fx + 6, fy + 6, C - 12, C - 12)
        p.setBrush(QBrush(QColor(self.theme["bg"])))
        p.drawEllipse(fx + 8, fy + 8, 8, 8); p.drawEllipse(fx + C - 16, fy + 8, 8, 8)

        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(self.theme["acc"])); p.drawText(8, 22, f"SCORE: {self._score}")
        p.setPen(QColor(self.theme["red"])); p.drawText(W // 2 - 30, 22, "❤ " * self._lives)

        draw_scanlines(p, W, H, 14)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  9. FLAPPY BIRD
# ════════════════════════════════════════════════════════════════════════════
class FlappyBirdWidget(BaseGame):
    GAME_ID   = "flappy"
    GAME_NAME = "Flappy Bird"
    W, H      = 820, 820
    PIPE_W    = 90
    GAP       = 238
    BIRD_R    = 18

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)

    def _tick_ms(self): return 20

    def _on_resize(self):
        if self.width() > 0 and self.height() > 0:
            self.GAP = max(120, int(self.height() * 0.29))
            self.PIPE_W = max(40, int(self.width() * 0.11))
            self.BIRD_R = max(10, int(self.height() * 0.022))

    def _init_game(self):
        self._bird_y  = float(self.H // 2)
        self._bird_vy = 0.0
        self._pipes: list = []
        self._pipe_timer  = 0
        self._scroll_x    = 0.0
        self._gravity     = 0.55
        self._jump_force  = -9.0
        self._pipe_speed  = 3.2
        self._flap_frame  = 0
        self._flap_cd     = 0
        self._set_score(0)

    def _tick(self):
        if not self._running: return
        self._bird_vy += self._gravity
        self._bird_vy  = min(self._bird_vy, 12.0)
        self._bird_y  += self._bird_vy

        if self._flap_cd > 0: self._flap_cd -= 1
        else: self._flap_frame = (self._flap_frame + 1) % 3

        self._scroll_x = (self._scroll_x + 1) % self.W
        self._pipe_timer += 1
        if self._pipe_timer >= 70:
            self._pipe_timer = 0
            gap_y = random.randint(100, self.H - 100 - self.GAP)
            self._pipes.append({"x": float(self.W + 10), "gap_y": gap_y, "passed": False})

        for pipe in self._pipes:
            pipe["x"] -= self._pipe_speed
            if not pipe["passed"] and pipe["x"] + self.PIPE_W < self.W // 4:
                pipe["passed"] = True; self._set_score(self._score + 1)

        self._pipes = [pp for pp in self._pipes if pp["x"] + self.PIPE_W > 0]
        self._pipe_speed = 3.2 + self._score * 0.05

        bx = self.W // 4
        if self._bird_y - self.BIRD_R <= 0 or self._bird_y + self.BIRD_R >= self.H - 30:
            self._end_game(); return

        for pipe in self._pipes:
            if abs(bx - (pipe["x"] + self.PIPE_W // 2)) < self.PIPE_W // 2 + self.BIRD_R - 4:
                if self._bird_y - self.BIRD_R < pipe["gap_y"] or \
                   self._bird_y + self.BIRD_R > pipe["gap_y"] + self.GAP:
                    self._end_game(); return
        self.update()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Space, Qt.Key.Key_W, Qt.Key.Key_Up):
            if self._running:
                self._bird_vy = self._jump_force; self._flap_cd = 6; self._flap_frame = 0
        if e.key() == Qt.Key.Key_P:   self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        sky = QLinearGradient(0, 0, 0, H)
        sky.setColorAt(0, QColor("#1a2a4a")); sky.setColorAt(1, QColor("#2a4a6a"))
        p.fillRect(self.rect(), QBrush(sky))
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_flappy")); return

        p.setBrush(QBrush(QColor(255, 255, 255, 30))); p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            cx = (i * 140 - int(self._scroll_x * 0.3)) % W
            p.drawEllipse(cx, 60 + i * 20, 80, 30)

        for pipe in self._pipes:
            px2 = int(pipe["x"]); gy = pipe["gap_y"]
            pg = QLinearGradient(px2, 0, px2 + self.PIPE_W, 0)
            pg.setColorAt(0, QColor(self.theme["grn"]).darker(150))
            pg.setColorAt(0.5, QColor(self.theme["grn"]))
            pg.setColorAt(1, QColor(self.theme["grn"]).darker(130))
            p.setBrush(QBrush(pg)); p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(px2 + 4, 0, self.PIPE_W - 8, gy); p.drawRect(px2, gy - 20, self.PIPE_W, 20)
            p.drawRect(px2 + 4, gy + self.GAP + 20, self.PIPE_W - 8, H); p.drawRect(px2, gy + self.GAP, self.PIPE_W, 20)

        p.setBrush(QBrush(QColor("#3a5a1a"))); p.drawRect(0, H - 30, W, 30)
        p.setBrush(QBrush(QColor("#4a7a2a")))
        for i in range(10):
            gx = (i * 60 - int(self._scroll_x)) % W
            p.drawRect(gx, H - 30, 40, 6)

        bx, by = W // 4, int(self._bird_y)
        angle  = max(-30, min(30, self._bird_vy * 4))
        p.save(); p.translate(bx, by); p.rotate(angle)
        rg = QRadialGradient(0, 0, self.BIRD_R)
        rg.setColorAt(0, QColor(self.theme["ylw"]).lighter(130)); rg.setColorAt(1, QColor(self.theme["ylw"]))
        p.setBrush(QBrush(rg)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(-self.BIRD_R, -self.BIRD_R, self.BIRD_R * 2, self.BIRD_R * 2)
        wing_y = [-4, 0, 4][self._flap_frame]
        p.setBrush(QBrush(QColor(self.theme["acc"]))); p.drawEllipse(-self.BIRD_R + 2, wing_y, 14, 8)
        p.setBrush(QBrush(QColor("#ffffff"))); p.drawEllipse(2, -6, 9, 9)
        p.setBrush(QBrush(QColor("#111111"))); p.drawEllipse(5, -4, 5, 5)
        p.setBrush(QBrush(QColor("#e08a00")))
        path = QPainterPath()
        path.moveTo(self.BIRD_R - 2, -2); path.lineTo(self.BIRD_R + 8, 0); path.lineTo(self.BIRD_R - 2, 4)
        path.closeSubpath(); p.drawPath(path)
        p.restore()

        p.setFont(QFont("Consolas", 20, QFont.Weight.Bold)); p.setPen(QColor(255, 255, 255, 220))
        p.drawText(QRect(0, 20, W, 50), Qt.AlignmentFlag.AlignCenter, str(self._score))

        draw_scanlines(p, W, H, 14)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  10. SIMON SAYS
# ════════════════════════════════════════════════════════════════════════════
class SimonWidget(BaseGame):
    GAME_ID   = "simon"
    GAME_NAME = "Simon Says"
    W, H      = 770, 820
    BTNS      = [
        ("grn", "Zielony",    Qt.Key.Key_Q, QColor("#00cc44")),
        ("red", "Czerwony",   Qt.Key.Key_W, QColor("#cc2200")),
        ("ylw", "Zolty",      Qt.Key.Key_E, QColor("#ccaa00")),
        ("lav", "Niebieski",  Qt.Key.Key_R, QColor("#2244cc")),
    ]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._show_timer = QTimer(self)
        self._show_timer.timeout.connect(self._show_step)
        self._lit: int   = -1
        self._alive      = True

    def _tick_ms(self): return 40

    def _init_game(self):
        self._alive      = True
        self._sequence: list = []
        self._player_pos = 0
        self._phase      = "show"
        self._show_idx   = 0
        self._lit        = -1
        self._speed_ms   = 600
        self._add_next()
        self._start_show()

    def _add_next(self):
        self._sequence.append(random.randint(0, 3))

    def _start_show(self):
        self._phase = "show"; self._show_idx = 0; self._player_pos = 0; self._lit = -1
        self._show_timer.start(max(200, self._speed_ms))

    def _show_step(self):
        if self._lit >= 0:
            self._lit = -1; self.update(); return
        if self._show_idx < len(self._sequence):
            self._lit = self._sequence[self._show_idx]; self._show_idx += 1; self.update()
        else:
            self._show_timer.stop(); self._lit = -1; self._phase = "input"; self.update()

    def _tick(self): self.update()

    def _key(self, e):
        if self._phase != "input" or not self._running: return
        btn_map = {Qt.Key.Key_Q: 0, Qt.Key.Key_W: 1, Qt.Key.Key_E: 2, Qt.Key.Key_R: 3}
        if e.key() in btn_map: self._process_input(btn_map[e.key()])

    def mousePressEvent(self, ev):
        if self._phase != "input" or not self._running or self._game_over: return
        cx, cy = int(ev.position().x()), int(ev.position().y())
        for i, rect in enumerate(self._btn_rects()):
            if rect.contains(cx, cy): self._process_input(i); return

    def _btn_rects(self):
        W, H = self.W, self.H
        PAD = 20; BW = (W - PAD * 3) // 2; BH = (H - 180 - PAD * 3) // 2
        return [
            QRect(PAD,        160,            BW, BH),
            QRect(PAD*2 + BW, 160,            BW, BH),
            QRect(PAD,        160 + BH + PAD, BW, BH),
            QRect(PAD*2 + BW, 160 + BH + PAD, BW, BH),
        ]

    def _process_input(self, idx: int):
        self._lit = idx; self.update()
        QTimer.singleShot(120, lambda: self._clear_lit())
        if idx == self._sequence[self._player_pos]:
            self._player_pos += 1
            if self._player_pos == len(self._sequence):
                self._set_score(len(self._sequence))
                self._speed_ms = max(200, self._speed_ms - 30)
                QTimer.singleShot(500, self._next_round)
        else:
            QTimer.singleShot(300, self._end_game)

    def _clear_lit(self):
        if self._alive: self._lit = -1; self.update()

    def _next_round(self):
        if self._running and not self._game_over:
            self._add_next(); self._start_show()

    def _end_game(self):
        self._alive = False
        self._show_timer.stop()
        super()._end_game()

    def stop_game(self):
        self._show_timer.stop()
        super().stop_game()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        p.fillRect(self.rect(), QColor(self.theme["bg"]))
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_simon")); return

        p.setFont(QFont("Consolas", 14, QFont.Weight.Bold)); p.setPen(QColor(self.theme["acc"]))
        p.drawText(QRect(0, 20, W, 40), Qt.AlignmentFlag.AlignCenter, "SIMON SAYS")

        p.setFont(QFont("Consolas", 10)); p.setPen(QColor(self.theme["dim"]))
        phase_txt = "Zapamiętaj!" if self._phase == "show" else "Twoja kolej!"
        p.drawText(QRect(0, 60, W, 30), Qt.AlignmentFlag.AlignCenter, phase_txt)
        p.setPen(QColor(self.theme["ylw"])); p.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        p.drawText(QRect(0, 90, W, 30), Qt.AlignmentFlag.AlignCenter,
                   tr("ov_simon_round").format(r=len(self._sequence), s=self._score))

        total = len(self._sequence); prog = self._player_pos if self._phase == "input" else 0
        if total > 0:
            p.setBrush(QBrush(QColor(self.theme["brd"]))); p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(20, 130, W - 40, 12, 4, 4)
            bar_w = int((W - 40) * prog / total)
            if bar_w > 0:
                p.setBrush(QBrush(QColor(self.theme["acc"]))); p.drawRoundedRect(20, 130, bar_w, 12, 4, 4)

        rects = self._btn_rects(); keys = ["Q", "W", "E", "R"]
        for i, (rect, (bid, bname, bkey, base_col)) in enumerate(zip(rects, self.BTNS)):
            lit = (self._lit == i)
            col = base_col.lighter(170) if lit else base_col
            alpha = 255 if lit else 180
            gradient = QLinearGradient(rect.left(), rect.top(), rect.right(), rect.bottom())
            bright = col.lighter(130); bright.setAlpha(alpha)
            dark   = col.darker(130);  dark.setAlpha(alpha)
            gradient.setColorAt(0, bright); gradient.setColorAt(1, dark)
            p.setBrush(QBrush(gradient))
            p.setPen(QPen(QColor(self.theme["bg"]) if not lit else col.lighter(200), 3))
            p.drawRoundedRect(rect, 16, 16)
            p.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
            p.setPen(QColor(255, 255, 255, 220 if lit else 140))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, keys[i])
            p.setFont(QFont("Consolas", 8)); p.setPen(QColor(255, 255, 255, 120))
            p.drawText(QRect(rect.left(), rect.bottom() - 20, rect.width(), 20), Qt.AlignmentFlag.AlignCenter, bname)

        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_simon_over").format(r=len(self._sequence)-1, s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  11. ASTEROIDS
# ════════════════════════════════════════════════════════════════════════════
class AsteroidsWidget(BaseGame):
    GAME_ID   = "asteroids"
    GAME_NAME = "Asteroids"
    W, H      = 1100, 820
    SHIP_SIZE = 28
    BULLET_SPD = 11.0
    MAX_BULLETS = 6

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._keys: set = set()

    def _tick_ms(self): return 20

    def _init_game(self):
        self._ship = {"x": self.W / 2, "y": self.H / 2, "angle": 0.0, "vx": 0.0, "vy": 0.0}
        self._bullets: list = []; self._asteroids: list = []; self._particles: list = []
        self._shoot_cd   = 0; self._lives = 3; self._level = 1; self._invincible = 0
        self._keys.clear(); self._spawn_asteroids(4); self._set_score(0)

    def _spawn_asteroids(self, count, size=40, cx=None, cy=None):
        for _ in range(count):
            if cx is None:
                side = random.choice(["top", "bottom", "left", "right"])
                x = random.uniform(0, self.W) if side in ("top", "bottom") else (0 if side == "left" else self.W)
                y = random.uniform(0, self.H) if side in ("left", "right") else (0 if side == "top" else self.H)
            else:
                angle = random.uniform(0, m.tau); dist = size * 2.5
                x = cx + m.cos(angle) * dist; y = cy + m.sin(angle) * dist
            speed = random.uniform(0.8, 2.2); angle = random.uniform(0, m.tau)
            pts = []
            n = random.randint(6, 10)
            for k in range(n):
                a = (k / n) * m.tau; r = size * random.uniform(0.7, 1.3)
                pts.append((m.cos(a) * r, m.sin(a) * r))
            self._asteroids.append({"x": x, "y": y, "vx": m.cos(angle) * speed, "vy": m.sin(angle) * speed,
                "rot": random.uniform(-2, 2), "angle": 0.0, "size": size, "pts": pts})

    def _tick(self):
        if not self._running: return
        if Qt.Key.Key_Left  in self._keys or Qt.Key.Key_A in self._keys: self._ship["angle"] -= 4
        if Qt.Key.Key_Right in self._keys or Qt.Key.Key_D in self._keys: self._ship["angle"] += 4
        if Qt.Key.Key_Up in self._keys or Qt.Key.Key_W in self._keys:
            rad = m.radians(self._ship["angle"] - 90)
            self._ship["vx"] += m.cos(rad) * 0.35; self._ship["vy"] += m.sin(rad) * 0.35

        self._ship["vx"] *= 0.985; self._ship["vy"] *= 0.985
        self._ship["x"]   = (self._ship["x"] + self._ship["vx"]) % self.W
        self._ship["y"]   = (self._ship["y"] + self._ship["vy"]) % self.H

        if self._shoot_cd > 0: self._shoot_cd -= 1
        if (Qt.Key.Key_Space in self._keys) and self._shoot_cd == 0 and len(self._bullets) < self.MAX_BULLETS:
            rad = m.radians(self._ship["angle"] - 90)
            self._bullets.append({"x": self._ship["x"], "y": self._ship["y"],
                "vx": m.cos(rad) * self.BULLET_SPD, "vy": m.sin(rad) * self.BULLET_SPD, "life": 42})
            self._shoot_cd = 8

        for b in self._bullets:
            b["x"] = (b["x"] + b["vx"]) % self.W; b["y"] = (b["y"] + b["vy"]) % self.H; b["life"] -= 1
        self._bullets = [b for b in self._bullets if b["life"] > 0]

        for a in self._asteroids:
            a["x"] = (a["x"] + a["vx"]) % self.W; a["y"] = (a["y"] + a["vy"]) % self.H; a["angle"] += a["rot"]

        for b in self._bullets[:]:
            for a in self._asteroids[:]:
                dx = b["x"] - a["x"]; dy = b["y"] - a["y"]
                if m.sqrt(dx*dx + dy*dy) < a["size"]:
                    self._bullets.remove(b); self._asteroids.remove(a)
                    pts = {40: 20, 20: 50, 10: 100}.get(a["size"], 20)
                    self._set_score(self._score + pts)
                    for _ in range(12):
                        self._particles.append({"x": a["x"], "y": a["y"],
                            "vx": random.uniform(-3, 3), "vy": random.uniform(-3, 3), "life": 24, "col": self.theme["ylw"]})
                    if a["size"] >= 20: self._spawn_asteroids(2, a["size"] // 2, a["x"], a["y"])
                    break

        if self._invincible > 0: self._invincible -= 1
        else:
            for a in self._asteroids:
                dx = self._ship["x"] - a["x"]; dy = self._ship["y"] - a["y"]
                if m.sqrt(dx*dx + dy*dy) < a["size"] * 0.75:
                    self._lives -= 1; self._invincible = 80
                    for _ in range(14):
                        self._particles.append({"x": self._ship["x"], "y": self._ship["y"],
                            "vx": random.uniform(-4, 4), "vy": random.uniform(-4, 4), "life": 30, "col": self.theme["acc"]})
                    if self._lives <= 0: self._end_game(); return
                    break

        if not self._asteroids:
            self._level += 1; self._set_score(self._score + 200); self._spawn_asteroids(3 + self._level)

        for pt in self._particles[:]:
            pt["x"] += pt["vx"]; pt["y"] += pt["vy"]; pt["life"] -= 1
            if pt["life"] <= 0: self._particles.remove(pt)
        self.update()

    def keyPressEvent(self, e):
        self._keys.add(e.key())
        if e.key() == Qt.Key.Key_P:   self.pause_resume()
        elif e.key() == Qt.Key.Key_R and self._game_over: self.start_game()
        e.accept()

    def keyReleaseEvent(self, e):
        self._keys.discard(e.key()); e.accept()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        p.fillRect(self.rect(), QColor(self.theme["bg"]))
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_asteroids")); return

        random.seed(7)
        # gwiazdy: różne rozmiary i jasności
        for _ in range(120):
            sx = random.randint(0, W); sy = random.randint(0, H)
            br = random.randint(60, 200)
            sc_col = QColor(br, br, int(br*0.9)+20); sc_col.setAlpha(br)
            sz = random.choice([1, 1, 1, 2])
            p.fillRect(sx, sy, sz, sz, sc_col)
        random.seed()

        p.setPen(QPen(QColor(self.theme["dim"]), 1)); p.setBrush(Qt.BrushStyle.NoBrush)
        for a in self._asteroids:
            rad = m.radians(a["angle"]); pts2 = a["pts"]
            path = QPainterPath()
            path.moveTo(a["x"] + m.cos(rad)*pts2[0][0] - m.sin(rad)*pts2[0][1],
                        a["y"] + m.sin(rad)*pts2[0][0] + m.cos(rad)*pts2[0][1])
            for px2, py2 in pts2[1:]:
                path.lineTo(a["x"] + m.cos(rad)*px2 - m.sin(rad)*py2,
                             a["y"] + m.sin(rad)*px2 + m.cos(rad)*py2)
            path.closeSubpath()
            p.setPen(QPen(QColor(self.theme["lav"]), 1)); p.drawPath(path)

        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QBrush(QColor(self.theme["acc"])))
        for b in self._bullets: p.drawEllipse(int(b["x"]) - 3, int(b["y"]) - 3, 6, 6)

        for pt in self._particles:
            col = QColor(pt["col"]); col.setAlpha(int(255 * pt["life"] / 30))
            p.setBrush(QBrush(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(int(pt["x"]) - 3, int(pt["y"]) - 3, 6, 6)

        if self._invincible % 8 < 5:
            s = self._ship; rad = m.radians(s["angle"] - 90); S = self.SHIP_SIZE
            tip_x = s["x"] + m.cos(rad) * S;         tip_y = s["y"] + m.sin(rad) * S
            bl_x  = s["x"] + m.cos(rad + 2.4) * S * 0.85; bl_y = s["y"] + m.sin(rad + 2.4) * S * 0.85
            br_x  = s["x"] + m.cos(rad - 2.4) * S * 0.85; br_y = s["y"] + m.sin(rad - 2.4) * S * 0.85
            ship_path = QPainterPath()
            ship_path.moveTo(tip_x, tip_y); ship_path.lineTo(bl_x, bl_y)
            ship_path.lineTo(s["x"], s["y"]); ship_path.lineTo(br_x, br_y); ship_path.closeSubpath()
            p.setBrush(QBrush(QColor(self.theme["acc"]))); p.setPen(QPen(QColor(self.theme["fg"]), 1))
            p.drawPath(ship_path)
            if Qt.Key.Key_Up in self._keys or Qt.Key.Key_W in self._keys:
                for i in range(3):
                    fl = random.uniform(S * 0.5, S * 1.1)
                    fx2 = s["x"] - m.cos(rad) * fl + random.uniform(-4, 4)
                    fy2 = s["y"] - m.sin(rad) * fl + random.uniform(-4, 4)
                    flame_col = QColor(self.theme["ylw"]); flame_col.setAlpha(180 - i * 40)
                    p.setBrush(QBrush(flame_col)); p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(int(fx2) - 4, int(fy2) - 4, 8, 8)

        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(self.theme["acc"]));  p.drawText(8, 22, f"SCORE: {self._score}")
        p.setPen(QColor(self.theme["ylw"]));  p.drawText(W // 2 - 30, 22, f"LEVEL:{self._level}")
        p.setPen(QColor(self.theme["red"]));  p.drawText(W - 90, 22, "△ " * self._lives)

        draw_scanlines(p, W, H, 16)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  KONTENER JEDNEJ GRY
# ════════════════════════════════════════════════════════════════════════════
class SidePanel(QWidget):
    """Neonowy panel boczny z rysowaniem QPainter."""
    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.setFixedWidth(200)
        self._score = 0
        self._best  = 0
        self._status = "Nacisnij START"
        self._game_name = ""
        self._leaderboard = []   # list of {name, score, date}
        self._tick_count = 0
        self._pulse = QTimer(self)
        self._pulse.timeout.connect(self._on_pulse)
        self._pulse.start(80)

    def _on_pulse(self):
        self._tick_count += 1
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; W = self.width(); H = self.height()
        t = self._tick_count

        # ── tło — głęboki gradient z mikro siatką ────────────────────────
        bg_g = QLinearGradient(0, 0, 0, H)
        bg_g.setColorAt(0.0, QColor(14, 8, 32, 255))
        bg_g.setColorAt(0.5, QColor(10, 5, 24, 255))
        bg_g.setColorAt(1.0, QColor(8,  4, 18, 255))
        p.fillRect(0, 0, W, H, QBrush(bg_g))
        draw_grid_bg(p, W, H, 20, "#14123a")
        draw_scanlines(p, W, H, 10)

        # ── lewa ramka neonowa (pulsująca) ────────────────────────────────
        pulse_a = int(100 + 80 * m.sin(t * 0.08))
        for lw2, la in [(6, pulse_a//8), (3, pulse_a//4), (1, pulse_a)]:
            lc = QColor(th['acc']); lc.setAlpha(la)
            p.setPen(QPen(lc, lw2)); p.drawLine(0, 0, 0, H)

        y = 12

        # ── nagłówek gry — frosted card ───────────────────────────────────
        draw_drop_shadow(p, 4, y, W-8, 34, 8, blur=6, color="#000000", alpha=120)
        draw_frosted_panel(p, 4, y, W-8, 34, r=8,
                           tint=th['acc'], tint_alpha=18, shadow=False)
        draw_inner_glow(p, 4, y, W-8, 34, 8, th['acc'], alpha=50)
        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        # glow na tekście
        gc_name = QColor(th['acc']); gc_name.setAlpha(60)
        p.setPen(gc_name)
        p.drawText(QRect(6, y+2, W-12, 34), Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter,
                   self._game_name)
        p.setPen(QColor(th['acc']))
        p.drawText(QRect(4, y, W-8, 34), Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter,
                   self._game_name)
        y += 42

        # ── separator ─────────────────────────────────────────────────────
        sep_g2 = QLinearGradient(10, 0, W-10, 0)
        sg1 = QColor(th['acc']); sg1.setAlpha(0)
        sg2 = QColor(th['acc']); sg2.setAlpha(55)
        sep_g2.setColorAt(0, sg1); sep_g2.setColorAt(0.5, sg2); sep_g2.setColorAt(1, sg1)
        p.setPen(QPen(QBrush(sep_g2), 1)); p.drawLine(10, y, W-10, y); y += 8

        # ── WYNIK — frosted card z glow ───────────────────────────────────
        score_str = f"{self._score:,}"
        glow_a = int(160 + 80 * m.sin(t * 0.12))

        draw_drop_shadow(p, 4, y, W-8, 54, 10, blur=8, color=th['grn'], alpha=35)
        draw_frosted_panel(p, 4, y, W-8, 54, r=10,
                           tint=th['grn'], tint_alpha=12, shadow=False)
        draw_inner_glow(p, 4, y, W-8, 54, 10, th['grn'], alpha=45)

        p.setFont(QFont("Courier New", 7)); p.setPen(QColor(th['dim']))
        p.drawText(QRect(0, y+4, W, 14), Qt.AlignmentFlag.AlignCenter, "SCORE")

        for ox, oy in [(-1,0),(1,0),(0,-1),(0,1)]:
            gc = QColor(th['grn']); gc.setAlpha(glow_a // 3)
            p.setFont(QFont("Courier New", 22, QFont.Weight.Bold))
            p.setPen(gc)
            p.drawText(QRect(ox, y+oy+16, W, 36), Qt.AlignmentFlag.AlignCenter, score_str)
        p.setPen(QColor(th['grn']))
        p.drawText(QRect(0, y+16, W, 36), Qt.AlignmentFlag.AlignCenter, score_str)
        y += 62

        # ── REKORD — frosted card ─────────────────────────────────────────
        draw_drop_shadow(p, 4, y, W-8, 44, 8, blur=6, color=th['ylw'], alpha=30)
        draw_frosted_panel(p, 4, y, W-8, 44, r=8,
                           tint=th['ylw'], tint_alpha=10, shadow=False)
        draw_inner_glow(p, 4, y, W-8, 44, 8, th['ylw'], alpha=40)

        p.setFont(QFont("Courier New", 7)); p.setPen(QColor(th['dim']))
        p.drawText(QRect(0, y+4, W, 14), Qt.AlignmentFlag.AlignCenter, "BEST")
        p.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        p.setPen(QColor(th['ylw']))
        p.drawText(QRect(0, y+16, W, 26), Qt.AlignmentFlag.AlignCenter, str(self._best))
        y += 52

        # ── mini leaderboard — top 3 ──────────────────────────────────────
        if self._leaderboard:
            sep_g3 = QLinearGradient(10, 0, W-10, 0)
            sep_g3.setColorAt(0, sg1); sep_g3.setColorAt(0.5, sg2); sep_g3.setColorAt(1, sg1)
            p.setPen(QPen(QBrush(sep_g3), 1)); p.drawLine(10, y, W-10, y); y += 6
            medals = ["🥇","🥈","🥉"]
            for i, entry in enumerate(self._leaderboard[:3]):
                medal_s = medals[i] if i < 3 else f"{i+1}."
                nm  = entry.get("name","---")[:10]
                sc2 = entry.get("score", 0)
                # row aero
                row_tint = th['ylw'] if i == 0 else th['dim']
                draw_aero_glass(p, 4, y, W-8, 20, r=5,
                                base_color="#ffffff", opacity=0.03,
                                border_color=row_tint, border_alpha=25)
                p.setFont(QFont("Courier New", 7))
                p.setPen(QColor(th['dim']))
                p.drawText(6, y+14, medal_s)
                name_col = QColor(th['ylw']) if i == 0 else QColor(th['fg'])
                p.setPen(name_col)
                p.drawText(24, y+14, nm)
                sc_col2 = QColor(th['grn']) if i == 0 else QColor(th['dim'])
                p.setPen(sc_col2)
                p.setFont(QFont("Courier New", 7, QFont.Weight.Bold))
                p.drawText(QRect(0, y, W-6, 20),
                           Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                           str(sc2))
                y += 22
            y += 4

        # ── separator dolny ───────────────────────────────────────────────
        sep_g4 = QLinearGradient(10, 0, W-10, 0)
        sep_g4.setColorAt(0, sg1); sep_g4.setColorAt(0.5, sg2); sep_g4.setColorAt(1, sg1)
        p.setPen(QPen(QBrush(sep_g4), 1)); p.drawLine(10, y, W-10, y); y += 8

        # status
        p.setFont(QFont("Courier New", 7))
        sc = QColor(th['mnt']) if self._status in (tr("status_playing"), "Playing...", "Granie...") else QColor(th['dim'])
        p.setPen(sc)
        p.drawText(QRect(4, y, W-8, 32), Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop,
                   self._status)

        draw_scanlines(p, W, H, 12)



# ════════════════════════════════════════════════════════════════════════════
#  DIALOG WPISANIA IMIENIA (top-10 leaderboard)
# ════════════════════════════════════════════════════════════════════════════
class NameEntryDialog(QDialog):
    """Neonowe okno dialogowe — gracz wpisuje imię do rankingu."""

    def __init__(self, theme: dict, score: int, rank: int, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._theme = theme
        self._score = score
        self._rank  = rank
        self._name  = ""
        self._build()
        self.setFixedSize(460, 300)

    def _build(self):
        from PyQt6.QtWidgets import QLineEdit
        th = self._theme
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20); root.setSpacing(12)

        # tło karty
        card = QWidget()
        card.setStyleSheet(
            f"background:{th['card']};border:2px solid {th['acc']};"
            f"border-radius:16px;"
        )
        cl = QVBoxLayout(card); cl.setContentsMargins(28, 24, 28, 24); cl.setSpacing(14)

        # tytuł
        rank_medals = {1:"🥇",2:"🥈",3:"🥉"}
        medal = rank_medals.get(self._rank, f"#{self._rank}")
        title = QLabel(tr("name_entry_title").format(medal=medal))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"color:{th['ylw']};font-family:'Courier New';"
            f"font-size:15pt;font-weight:bold;background:transparent;"
        )
        cl.addWidget(title)

        # wynik
        score_lbl = QLabel(tr("name_entry_score").format(score=self._score, rank=self._rank))
        score_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        score_lbl.setStyleSheet(
            f"color:{th['acc']};font-family:'Courier New';"
            f"font-size:11pt;background:transparent;"
        )
        cl.addWidget(score_lbl)

        # pole imienia
        self._edit = QLineEdit()
        self._edit.setMaxLength(16)
        self._edit.setPlaceholderText(tr("name_entry_hint"))
        self._edit.setStyleSheet(
            f"QLineEdit{{background:{th['card2']};color:{th['fg']};"
            f"border:2px solid {th['brd']};border-radius:8px;"
            f"padding:8px 14px;font-family:'Courier New';font-size:12pt;}}"
            f"QLineEdit:focus{{border-color:{th['acc']};}}"
        )
        self._edit.returnPressed.connect(self._confirm)
        cl.addWidget(self._edit)

        # przyciski
        btn_row = QHBoxLayout(); btn_row.setSpacing(10)

        skip_btn = QPushButton(tr("name_entry_skip"))
        skip_btn.setStyleSheet(
            f"QPushButton{{background:{th['card2']};color:{th['dim']};"
            f"border:1px solid {th['brd']};padding:8px 20px;"
            f"border-radius:8px;font-family:'Courier New';font-size:10pt;}}"
            f"QPushButton:hover{{color:{th['fg']};border-color:{th['fg']};}}"
        )
        skip_btn.clicked.connect(self.reject)

        ok_btn = QPushButton(tr("name_entry_save"))
        ok_btn.setStyleSheet(
            f"QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {th['acc']},stop:1 {th['lav']});"
            f"color:{th['bg']};border:none;padding:8px 24px;"
            f"border-radius:8px;font-family:'Courier New';"
            f"font-size:10pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:{th['lav']};}}"
        )
        ok_btn.clicked.connect(self._confirm)

        btn_row.addWidget(skip_btn); btn_row.addWidget(ok_btn)
        cl.addLayout(btn_row)

        root.addWidget(card)
        self._edit.setFocus()

    def _confirm(self):
        self._name = self._edit.text().strip() or tr("name_default")
        self.accept()

    def get_name(self) -> str:
        return self._name

class GameContainer(QWidget):
    def __init__(self, game, theme: dict, parent=None,
                 hs_loader=None, hs_saver=None):
        super().__init__(parent)
        self.theme = theme; self.game = game
        self._hs_loader = hs_loader or load_hs
        self._hs_saver  = hs_saver  or save_hs
        self._hs   = self._hs_loader()
        self._build_ui()

    def _build_ui(self):
        th = self.theme
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10); root.setSpacing(10)
        self.game.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        root.addWidget(self.game, stretch=1)

        # panel boczny
        self._side = SidePanel(th)
        gid = self.game.GAME_ID
        icon = ICONS.get(gid, "🎮") if gid in ICONS else "🏎️"
        self._side._game_name = f"{icon} {self.game.GAME_NAME}"
        self._side._best = hs_get_best(self._hs, gid)
        self._side._leaderboard = self._hs.get(gid, [])[:3]

        side_outer = QWidget(); side_outer.setFixedWidth(220)
        so_layout = QVBoxLayout(side_outer)
        so_layout.setContentsMargins(0, 0, 0, 0); so_layout.setSpacing(6)
        so_layout.addWidget(self._side, stretch=1)

        # przyciski
        def btn(txt, cb, accent=False):
            b = QPushButton(txt)
            if accent:
                b.setStyleSheet(
                    f"QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                    f"stop:0 {th['acc']},stop:1 {th['lav']});"
                    f"color:{th['bg']};border:none;padding:8px 4px;"
                    f"border-radius:6px;font-family:'Courier New';font-size:9pt;font-weight:bold;}}"
                    f"QPushButton:hover{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                    f"stop:0 {th['lav']},stop:1 {th['mnt']});}}"
                    f"QPushButton:pressed{{background:{th['glow']};}}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton{{background:{th['card2']};color:{th['fg']};"
                    f"border:1px solid {th['brd']};padding:6px 4px;"
                    f"border-radius:6px;font-family:'Courier New';font-size:9pt;}}"
                    f"QPushButton:hover{{background:{th['card']};border-color:{th['acc']};}}"
                    f"QPushButton:disabled{{background:{th['card']};color:{th['dim']};"
                    f"border-color:{th['brd']};}}"
                )
            b.clicked.connect(cb); so_layout.addWidget(b); return b

        self._start_btn = btn(tr("btn_start"), self._start, accent=True)
        self._pause_btn = btn(tr("btn_pause"), self._pause)
        self._pause_btn.setEnabled(False)

        self._build_options(so_layout, th)

        # podpowiedź sterowania
        hint_lbl = QLabel(self._hint())
        hint_lbl.setWordWrap(True)
        hint_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint_lbl.setStyleSheet(
            f"color:{th['dim']};font-size:7pt;font-family:'Courier New';"
            f"background:{th['card']};border:1px solid {th['brd']};"
            f"border-radius:5px;padding:4px;"
        )
        so_layout.addWidget(hint_lbl)

        root.addWidget(side_outer)
        self.game.score_changed.connect(self._on_score)
        self.game.game_over_sig.connect(self._on_game_over)

    def _on_score(self, s: int):
        self._side._score = s
        self._side.update()

    def _hint(self):
        hints = {
            "snake":      tr("hint_snake"),
            "tetris":     tr("hint_tetris"),
            "pong":       tr("hint_pong"),
            "pong2p":     tr("hint_pong2p"),
            "mines":      tr("hint_mines"),
            "breakout":   tr("hint_breakout"),
            "g2048":      tr("hint_g2048"),
            "space":      tr("hint_space"),
            "frogger":    tr("hint_frogger"),
            "flappy":     tr("hint_flappy"),
            "simon":      tr("hint_simon"),
            "asteroids":  tr("hint_asteroids"),
            "battleship": tr("hint_battleship"),
            "memory":     tr("hint_memory"),
            "checkers":   tr("hint_checkers"),
            "typing":     tr("hint_typing"),
            "sokoban":    tr("hint_sokoban"),
            "pacman":     tr("hint_pacman"),
            "blackjack":  tr("hint_blackjack"),
            "connect4":   tr("hint_connect4"),
        }
        return hints.get(self.game.GAME_ID, "P=pause  R=restart")

    def _build_options(self, layout, th):
        gid = self.game.GAME_ID
        opt_ss = (
            f"QPushButton{{background:{th['card2']};color:{th['fg']};"
            f"border:1px solid {th['brd']};padding:4px;"
            f"border-radius:5px;font-family:'Courier New';font-size:8pt;}}"
            f"QPushButton:checked{{background:{th['acc']};color:{th['bg']};"
            f"border-color:{th['acc']};}}"
            f"QPushButton:hover{{border-color:{th['acc']};}}"
        )
        lbl_ss = (f"color:{th['dim']};font-size:8pt;font-family:'Courier New';"
                  f"background:transparent;")
        if gid == "pong":
            lbl = QLabel(tr("opt_ai_level")); lbl.setStyleSheet(lbl_ss); layout.addWidget(lbl)
            for level, name in [(1, tr("opt_easy")), (2, tr("opt_medium")), (3, tr("opt_hard"))]:
                b = QPushButton(name); b.setCheckable(True); b.setChecked(level==2)
                b.setStyleSheet(opt_ss)
                b.clicked.connect(lambda _, lv=level: self.game._set_ai(lv))
                layout.addWidget(b)
        elif gid == "mines":
            lbl = QLabel(tr("opt_difficulty")); lbl.setStyleSheet(lbl_ss); layout.addWidget(lbl)
            for diff_key, diff_id in [
                (tr("opt_easy"), "Latwy"),
                (tr("opt_medium"), "Sredni"),
                (tr("opt_hard"), "Trudny"),
            ]:
                b = QPushButton(diff_key); b.setCheckable(True); b.setChecked(diff_id=="Latwy")
                b.setStyleSheet(opt_ss)
                b.clicked.connect(lambda _, d=diff_id: setattr(self.game,"_diff",d))
                layout.addWidget(b)

    def _start(self):
        self.game.start_game()
        self._start_btn.setText(tr("btn_restart"))
        self._pause_btn.setEnabled(True)
        self._side._score = 0
        self._side._status = tr("status_playing")
        self._side.update()

    def _pause(self):
        self.game.pause_resume()
        if self.game._running:
            self._pause_btn.setText(tr("btn_pause"))
            self._side._status = tr("status_playing")
        else:
            self._pause_btn.setText(tr("btn_resume"))
            self._side._status = tr("status_paused")
        self._side.update()

    def _on_game_over(self, s: int):
        self._pause_btn.setEnabled(False)
        self._start_btn.setText(tr("btn_restart"))
        gid = self.game.GAME_ID
        self._hs = self._hs_loader()

        qualifies = hs_qualifies(self._hs, gid, s)
        if qualifies:
            # oblicz przyszłe miejsce
            entries = self._hs.get(gid, [])
            rank = sum(1 for e in entries if e["score"] > s) + 1
            dlg = NameEntryDialog(self.theme, s, rank,
                                  parent=self.window())
            if dlg.exec() == QDialog.DialogCode.Accepted:
                name = dlg.get_name()
            else:
                name = "---"
            self._hs = hs_insert(self._hs, gid, name, s)
            self._hs_saver(self._hs)

        best = hs_get_best(self._hs, gid)
        self._side._best  = best
        self._side._leaderboard = self._hs.get(gid, [])[:3]
        if qualifies and s >= best:
            self._side._status = f"★ REKORD! {s}"
        elif qualifies:
            self._side._status = f"↑ TOP 10! {s}"
        else:
            self._side._status = f"Koniec! {s}"
        self._side.update()


# ════════════════════════════════════════════════════════════════════════════
#  12. BATTLESHIP (STATKI) — gracz vs AI
# ════════════════════════════════════════════════════════════════════════════
class BattleshipWidget(BaseGame):
    GAME_ID   = "battleship"
    GAME_NAME = "Statki"
    GRID      = 10
    CELL      = 60
    SHIPS     = [5, 4, 3, 3, 2]   # rozmiary statków

    # Fazy: "place" → "play" → (game_over)
    # W fazie "place" gracz ustawia statki klikając; AI ustawia losowo.

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        G = self.GRID; C = self.CELL
        W = (G * C + 20) * 2 + 60   # dwie plansze + margines
        H = G * C + 100
        self._phase   = "idle"
        self._orient  = "H"          # orientacja przy układaniu: H / V
        self._hover   = None

    # ── stany ────────────────────────────────────────────────────────────────
    def _tick_ms(self): return 120

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            G = self.GRID
            self.CELL = max(10, min((W - 60) // (2 * G + 4), (H - 100) // G))
    def _tick(self):
        # AI wykonuje ruch z lekkim opóźnieniem po strzale gracza
        if self._phase == "play" and self._ai_pending:
            self._ai_pending -= 1
            if self._ai_pending == 0:
                self._ai_shoot()
        self.update()

    def _init_game(self):
        G = self.GRID
        self._player_board  = [[0]*G for _ in range(G)]  # 0=puste,1=statek
        self._player_hits   = [[False]*G for _ in range(G)]
        self._ai_board      = [[0]*G for _ in range(G)]
        self._ai_hits       = [[False]*G for _ in range(G)]
        self._player_ships_left = sum(self.SHIPS)
        self._ai_ships_left     = sum(self.SHIPS)
        self._ships_to_place = list(self.SHIPS)
        self._placed         = []       # lista umieszczonych statków gracza
        self._phase          = "place"
        self._orient         = "H"
        self._hover          = None
        self._ai_pending     = 0
        self._msg            = "Ustaw swoje statki (LPM=postaw, PPM=obróć)"
        self._ai_hunt        = []       # komórki do sprawdzenia (AI hunt mode)
        self._ai_targets     = []       # kolejka celów AI
        self._set_score(0)
        # AI ustawia swoje statki losowo
        for sz in self.SHIPS:
            self._place_ship_random(self._ai_board, sz)

    def _place_ship_random(self, board, sz):
        G = self.GRID
        for _ in range(1000):
            o = random.choice(["H", "V"])
            if o == "H":
                r = random.randint(0, G - 1); c = random.randint(0, G - sz)
                cells = [(r, c + i) for i in range(sz)]
            else:
                r = random.randint(0, G - sz); c = random.randint(0, G - 1)
                cells = [(r + i, c) for i in range(sz)]
            if all(self._free_around(board, rr, cc) for rr, cc in cells):
                for rr, cc in cells:
                    board[rr][cc] = 1
                return

    def _free_around(self, board, r, c):
        G = self.GRID
        if board[r][c] == 1: return False
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < G and 0 <= nc < G and board[nr][nc] == 1:
                    return False
        return True

    def _preview_cells(self, board, r, c, sz, orient):
        G = self.GRID
        if orient == "H":
            if c + sz > G: return None
            cells = [(r, c + i) for i in range(sz)]
        else:
            if r + sz > G: return None
            cells = [(r + i, c) for i in range(sz)]
        for rr, cc in cells:
            if not self._free_around(board, rr, cc):
                return None
        return cells

    # ── interakcja gracza ─────────────────────────────────────────────────────
    def mouseMoveEvent(self, ev):
        if self._phase != "place": return
        self._hover = self._cell_from_pos(ev.position().x(), ev.position().y(), left=True)
        self.update()

    def mousePressEvent(self, ev):
        if self._phase == "idle" or self._game_over: return
        if ev.button() == Qt.MouseButton.RightButton:
            if self._phase == "place":
                self._orient = "V" if self._orient == "H" else "H"; self.update()
            return
        if ev.button() != Qt.MouseButton.LeftButton: return

        if self._phase == "place":
            cell = self._cell_from_pos(ev.position().x(), ev.position().y(), left=True)
            if cell is None: return
            sz = self._ships_to_place[0]
            cells = self._preview_cells(self._player_board, cell[0], cell[1], sz, self._orient)
            if cells:
                for rr, cc in cells: self._player_board[rr][cc] = 1
                self._placed.append(cells)
                self._ships_to_place.pop(0)
                if not self._ships_to_place:
                    self._phase = "play"
                    self._msg = "Twoja kolej! Strzelaj w prawą planszę."
                else:
                    self._msg = f"Postaw statek ({self._ships_to_place[0]} pól)"
            self.update()

        elif self._phase == "play":
            cell = self._cell_from_pos(ev.position().x(), ev.position().y(), left=False)
            if cell is None: return
            r, c = cell
            if self._ai_hits[r][c]: return   # już strzelano
            self._ai_hits[r][c] = True
            if self._ai_board[r][c] == 1:
                self._ai_ships_left -= 1
                self._set_score(self._score + 10)
                self._msg = "TRAFIONY! 🎯"
                if self._ai_ships_left == 0:
                    self._set_score(self._score + 50)
                    self._end_game(); return
            else:
                self._msg = "Pudło. Teraz AI..."
                self._ai_pending = 5   # AI odpowie po ~5 tickach
            self.update()

    def _cell_from_pos(self, x, y, left: bool):
        G = self.GRID; C = self.CELL
        OFF_X = 10 if left else G * C + 60
        OFF_Y = 60
        c = int((x - OFF_X) // C); r = int((y - OFF_Y) // C)
        if 0 <= r < G and 0 <= c < G: return (r, c)
        return None

    # ── AI ────────────────────────────────────────────────────────────────────
    def _ai_shoot(self):
        G = self.GRID
        # Jeśli mamy kolejkę celów (hunt mode) – strzelamy
        while self._ai_targets:
            r, c = self._ai_targets.pop(0)
            if self._player_hits[r][c]: continue
            self._fire_at_player(r, c); return
        # Szachownica – wybieramy niestrzelane komórki (r+c)%2==0
        candidates = [(r, c) for r in range(G) for c in range(G)
                      if not self._player_hits[r][c] and (r + c) % 2 == 0]
        if not candidates:
            candidates = [(r, c) for r in range(G) for c in range(G) if not self._player_hits[r][c]]
        r, c = random.choice(candidates)
        self._fire_at_player(r, c)

    def _fire_at_player(self, r, c):
        G = self.GRID
        self._player_hits[r][c] = True
        if self._player_board[r][c] == 1:
            self._player_ships_left -= 1
            self._msg = f"AI trafiło! ({r+1},{c+1}) 💥"
            # Dodaj sąsiadów do kolejki
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < G and 0 <= nc < G and not self._player_hits[nr][nc]:
                    self._ai_targets.append((nr, nc))
            if self._player_ships_left == 0:
                self._msg = "AI wygrało! 💀"
                self._end_game()
        else:
            self._msg = "AI: pudło. Twoja kolej!"
        self.update()

    def _key(self, e):
        if e.key() == Qt.Key.Key_R and self._phase == "place":
            self._orient = "V" if self._orient == "H" else "H"; self.update()

    # ── rysowanie ─────────────────────────────────────────────────────────────
    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; G = self.GRID; C = self.CELL
        p.fillRect(self.rect(), QColor(th["bg"]))

        if self._phase == "idle" and not self._game_over:
            self._draw_overlay(p, "STATKI", "Nacisnij START"); return

        def draw_grid(off_x, off_y, board, hits, is_enemy):
            # etykiety kolumn
            p.setFont(QFont("Consolas", 8)); p.setPen(QColor(th["dim"]))
            for ci in range(G):
                p.drawText(off_x + ci*C + C//2 - 4, off_y - 6, chr(65+ci))
            for ri in range(G):
                p.drawText(off_x - 18, off_y + ri*C + C//2 + 4, str(ri+1))

            for ri in range(G):
                for ci in range(G):
                    x0 = off_x + ci*C; y0 = off_y + ri*C
                    has_ship = board[ri][ci] == 1
                    was_hit  = hits[ri][ci]
                    # tło komórki
                    if was_hit and has_ship:
                        bg = QColor(th["red"])
                    elif was_hit:
                        bg = QColor(th["card2"])
                    elif not is_enemy and has_ship:
                        bg = QColor(th["lav"])
                    else:
                        bg = QColor(th["card"])
                    p.fillRect(x0+1, y0+1, C-2, C-2, bg)
                    p.setPen(QPen(QColor(th["brd"]), 1)); p.drawRect(x0, y0, C, C)
                    # trafienie / pudło
                    if was_hit and has_ship:
                        p.setFont(QFont("Arial", 14, QFont.Weight.Bold))
                        p.setPen(QColor(th["fg"]))
                        p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, "✕")
                    elif was_hit:
                        p.setBrush(QBrush(QColor(th["dim"]))); p.setPen(Qt.PenStyle.NoPen)
                        p.drawEllipse(x0+C//2-3, y0+C//2-3, 6, 6)
                        p.setBrush(Qt.BrushStyle.NoBrush)

        OFF_Y = 60
        # lewa plansza (gracz)
        draw_grid(10, OFF_Y, self._player_board, self._player_hits, False)
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold)); p.setPen(QColor(th["grn"]))
        p.drawText(10, OFF_Y - 22, "TWOJA FLOTA")

        # prawa plansza (AI)
        OFF_X2 = self.GRID * self.CELL + 60
        draw_grid(OFF_X2, OFF_Y, self._ai_board, self._ai_hits, True)
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold)); p.setPen(QColor(th["red"]))
        p.drawText(OFF_X2, OFF_Y - 22, "FLOTA AI")

        # podgląd układania statku
        if self._phase == "place" and self._hover and self._ships_to_place:
            sz = self._ships_to_place[0]
            cells = self._preview_cells(self._player_board, self._hover[0], self._hover[1], sz, self._orient)
            for rr, cc in (cells or []):
                col = QColor(th["grn"]); col.setAlphaF(0.55)
                p.fillRect(10 + cc*self.CELL + 1, OFF_Y + rr*self.CELL + 1, self.CELL-2, self.CELL-2, col)
            if cells is None and self._hover:  # kolizja – czerwony podgląd
                rr, cc = self._hover
                for i in range(sz):
                    dr = i if self._orient == "V" else 0
                    dc = i if self._orient == "H" else 0
                    if 0 <= rr+dr < self.GRID and 0 <= cc+dc < self.GRID:
                        col2 = QColor(th["red"]); col2.setAlphaF(0.4)
                        p.fillRect(10+(cc+dc)*self.CELL+1, OFF_Y+(rr+dr)*self.CELL+1, self.CELL-2, self.CELL-2, col2)

        # HUD na dole
        p.setFont(QFont("Consolas", 9)); p.setPen(QColor(th["acc"]))
        p.drawText(10, self.height()-10, self._msg)
        p.setPen(QColor(th["ylw"]))
        p.drawText(self.width()-180, self.height()-10,
                   f"Statki AI: {self._ai_ships_left}   Twoje: {self._player_ships_left}")

        if self._game_over:
            won = self._ai_ships_left == 0
            self._draw_overlay(p, "WYGRAŁEŚ! 🎉" if won else "PRZEGRAŁEŚ 💀",
                               tr("ov_result_restart").format(s=self._score))
        elif self._phase == "play" and self._ai_pending:
            pass   # AI myśli…
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  13. MEMORY CARDS (pary)
# ════════════════════════════════════════════════════════════════════════════
class MemoryWidget(BaseGame):
    GAME_ID   = "memory"
    GAME_NAME = "Memory"
    COLS, ROWS = 6, 4   # 24 karty = 12 par
    CELL       = 134

    SYMBOLS = ["🍎","🍊","🍋","🍇","🍓","🍒","🥝","🍑","🍍","🥭","🍌","🫐"]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        W = self.COLS * self.CELL + 40
        H = self.ROWS * self.CELL + 80

    def _tick_ms(self): return 80

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            self.CELL = max(30, min((W - 40) // self.COLS, (H - 50) // self.ROWS))

    def _init_game(self):
        syms = self.SYMBOLS * 2; random.shuffle(syms)
        G = self.COLS * self.ROWS
        self._cards   = syms[:G]
        self._flipped = [False] * G
        self._matched = [False] * G
        self._sel     = []       # indeksy odkrytych (max 2)
        self._lock_cd = 0        # blokada po odsłonięciu pary
        self._moves   = 0
        self._pairs_found = 0
        self._set_score(0)

    def _tick(self):
        if self._lock_cd > 0:
            self._lock_cd -= 1
            if self._lock_cd == 0 and len(self._sel) == 2:
                a, b = self._sel
                if self._cards[a] != self._cards[b]:
                    self._flipped[a] = False; self._flipped[b] = False
                self._sel = []
        self.update()

    def mousePressEvent(self, ev):
        if not self._running or self._game_over or self._lock_cd: return
        if ev.button() != Qt.MouseButton.LeftButton: return
        x = int((ev.position().x() - 20) // self.CELL)
        y = int((ev.position().y() - 50) // self.CELL)
        if not (0 <= x < self.COLS and 0 <= y < self.ROWS): return
        idx = y * self.COLS + x
        if self._flipped[idx] or self._matched[idx] or idx in self._sel: return
        self._flipped[idx] = True
        self._sel.append(idx)
        if len(self._sel) == 2:
            self._moves += 1
            a, b = self._sel
            if self._cards[a] == self._cards[b]:
                self._matched[a] = True; self._matched[b] = True
                self._pairs_found += 1
                pts = max(10, 50 - self._moves)
                self._set_score(self._score + pts)
                self._sel = []
                if self._pairs_found == len(self._cards) // 2:
                    self._end_game()
            else:
                self._lock_cd = 12   # ~1 s
        self.update()

    def _key(self, e): pass

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; C = self.CELL
        p.fillRect(self.rect(), QColor(th["bg"]))

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_memory")); return

        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QColor(th["acc"]));  p.drawText(20, 30, f"WYNIK: {self._score}")
        p.setPen(QColor(th["ylw"]));  p.drawText(200, 30, f"RUCHY: {self._moves}")
        p.setPen(QColor(th["grn"]));  p.drawText(360, 30, f"PARY: {self._pairs_found}/{len(self._cards)//2}")

        for idx, sym in enumerate(self._cards):
            col = idx % self.COLS; row = idx // self.COLS
            x0 = 20 + col * C; y0 = 50 + row * C
            matched  = self._matched[idx]
            flipped  = self._flipped[idx]
            if matched:
                bg = QColor(th["grn"]); bg.setAlphaF(0.35)
            elif flipped:
                bg = QColor(th["lav"]); bg.setAlphaF(0.6)
            else:
                bg = QColor(th["card2"])
            p.setBrush(QBrush(bg)); p.setPen(QPen(QColor(th["brd"]), 1))
            p.drawRoundedRect(x0+2, y0+2, C-4, C-4, 8, 8)
            if flipped or matched:
                p.setFont(QFont("Segoe UI Emoji", 26))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, sym)
            else:
                p.setFont(QFont("Consolas", 22, QFont.Weight.Bold))
                p.setPen(QColor(th["dim"]))
                p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, "?")

        if self._game_over:
            self._draw_overlay(p, tr("ov_memory_win"), tr("ov_memory_result").format(s=self._score, m=self._moves))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  14. WARCABY (Checkers) z AI
# ════════════════════════════════════════════════════════════════════════════
class CheckersWidget(BaseGame):
    GAME_ID   = "checkers"
    GAME_NAME = "Warcaby"
    GRID      = 8
    CELL      = 104

    # Wartości: 0=puste, 1=gracz zwykły, 2=gracz dama,
    #           3=AI zwykły,  4=AI dama
    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        G = self.GRID; C = self.CELL
        self._sel = None      # wybrana figura gracza (r,c)

    def _tick_ms(self): return 300

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            G = self.GRID
            self.CELL = max(20, min((W - 2) // G, (H - 2) // G))
    def _tick(self):
        if self._phase == "ai" and self._running:
            self._ai_move()
        self.update()

    def _init_game(self):
        G = self.GRID
        self._board = [[0]*G for _ in range(G)]
        # Gracz (dół) = 1, AI (góra) = 3
        for r in range(G):
            for c in range(G):
                if (r + c) % 2 == 1:
                    if r < 3:   self._board[r][c] = 3
                    elif r > 4: self._board[r][c] = 1
        self._sel    = None
        self._phase  = "player"   # "player" | "ai"
        self._valid  = []         # podświetlone ruchy
        self._set_score(0)

    # ── logika ────────────────────────────────────────────────────────────────
    def _pieces(self, side):
        """Zwraca listę (r,c,val) dla danej strony (1/2=gracz, 3/4=AI)."""
        res = []
        for r in range(self.GRID):
            for c in range(self.GRID):
                v = self._board[r][c]
                if (side == "player" and v in (1,2)) or (side == "ai" and v in (3,4)):
                    res.append((r,c,v))
        return res

    def _moves_for(self, r, c, board=None):
        if board is None: board = self._board
        G = self.GRID; v = board[r][c]
        if v == 0: return [], []
        is_king = v in (2, 4)
        is_player = v in (1, 2)
        dirs = []
        if is_player or is_king: dirs += [(-1,-1),(-1,1)]
        if not is_player or is_king: dirs += [(1,-1),(1,1)]
        moves = []; jumps = []
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if 0 <= nr < G and 0 <= nc < G:
                if board[nr][nc] == 0:
                    moves.append((nr, nc, None))   # (dest_r, dest_c, captured)
                else:
                    enemy = board[nr][nc]
                    if (is_player and enemy in (3,4)) or (not is_player and enemy in (1,2)):
                        jr, jc = nr+dr, nc+dc
                        if 0 <= jr < G and 0 <= jc < G and board[jr][jc] == 0:
                            jumps.append((jr, jc, (nr, nc)))
        return moves, jumps

    def _apply_move(self, r, c, nr, nc, cap, board=None):
        if board is None: board = self._board
        v = board[r][c]; board[nr][nc] = v; board[r][c] = 0
        if cap: board[cap[0]][cap[1]] = 0
        # promocja
        if v == 1 and nr == 0:   board[nr][nc] = 2
        if v == 3 and nr == self.GRID-1: board[nr][nc] = 4
        return board

    def _all_jumps(self, side, board=None):
        if board is None: board = self._board
        result = []
        for r, c, _ in self._pieces(side) if board is self._board else \
                [(r,c,board[r][c]) for r in range(self.GRID) for c in range(self.GRID)
                 if (side=="player" and board[r][c] in (1,2)) or (side=="ai" and board[r][c] in (3,4))]:
            _, jumps = self._moves_for(r, c, board)
            for (nr, nc, cap) in jumps:
                result.append((r, c, nr, nc, cap))
        return result

    def _all_moves(self, side, board=None):
        if board is None: board = self._board
        result = []
        pieces = [(r,c,board[r][c]) for r in range(self.GRID) for c in range(self.GRID)
                  if (side=="player" and board[r][c] in (1,2)) or (side=="ai" and board[r][c] in (3,4))]
        for r, c, _ in pieces:
            moves, jumps = self._moves_for(r, c, board)
            for (nr, nc, cap) in jumps:
                result.append((r, c, nr, nc, cap))
            for (nr, nc, cap) in moves:
                result.append((r, c, nr, nc, None))
        return result

    # ── AI (minimax depth 3) ──────────────────────────────────────────────────
    def _eval(self, board):
        score = 0
        for r in range(self.GRID):
            for c in range(self.GRID):
                v = board[r][c]
                if v == 1: score += 1
                elif v == 2: score += 2
                elif v == 3: score -= 1
                elif v == 4: score -= 2
        return score

    def _minimax(self, board, depth, maximizing):
        import copy
        moves = self._all_moves("ai" if not maximizing else "player", board)
        if depth == 0 or not moves:
            return self._eval(board), None
        best_move = None
        if maximizing:
            best = -9999
            for mv in moves:
                b2 = copy.deepcopy(board)
                self._apply_move(mv[0],mv[1],mv[2],mv[3],mv[4], b2)
                val, _ = self._minimax(b2, depth-1, False)
                if val > best: best = val; best_move = mv
            return best, best_move
        else:
            best = 9999
            for mv in moves:
                b2 = copy.deepcopy(board)
                self._apply_move(mv[0],mv[1],mv[2],mv[3],mv[4], b2)
                val, _ = self._minimax(b2, depth-1, True)
                if val < best: best = val; best_move = mv
            return best, best_move

    def _ai_move(self):
        import copy
        _, mv = self._minimax(copy.deepcopy(self._board), 3, False)
        if mv:
            self._apply_move(mv[0],mv[1],mv[2],mv[3],mv[4])
            if mv[4]: self._set_score(self._score - 5)
        self._phase = "player"
        # sprawdź koniec
        if not self._all_moves("player"):
            self._end_game()

    # ── interakcja gracza ─────────────────────────────────────────────────────
    def mousePressEvent(self, ev):
        if not self._running or self._game_over or self._phase != "player": return
        if ev.button() != Qt.MouseButton.LeftButton: return
        C = self.CELL
        c = int(ev.position().x() // C)
        r = int((ev.position().y() - 2) // C)
        if not (0 <= r < self.GRID and 0 <= c < self.GRID): return

        v = self._board[r][c]
        if v in (1, 2):
            # wybierz figurę
            self._sel = (r, c)
            moves, jumps = self._moves_for(r, c)
            # jeśli są bicia dostępne w ogóle – tylko bicia
            all_j = self._all_jumps("player")
            if all_j:
                self._valid = [(nr,nc,cap) for nr,nc,cap in jumps]
            else:
                self._valid = moves + jumps
            self.update()
        elif self._sel:
            # wykonaj ruch
            sr, sc = self._sel
            target = [(nr,nc,cap) for nr,nc,cap in self._valid if nr==r and nc==c]
            if target:
                nr, nc, cap = target[0]
                self._apply_move(sr, sc, nr, nc, cap)
                if cap: self._set_score(self._score + 10)
                self._sel = None; self._valid = []
                # sprawdź koniec
                if not self._all_moves("ai"):
                    self._end_game(); return
                self._phase = "ai"
            else:
                self._sel = None; self._valid = []
        self.update()

    def _key(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self._sel = None; self._valid = []; self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; G = self.GRID; C = self.CELL
        p.fillRect(self.rect(), QColor(th["bg"]))

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_checkers")); return

        for r in range(G):
            for c in range(G):
                x0 = c*C; y0 = r*C + 2
                dark = (r+c)%2 == 1
                bg = QColor("#3d3251") if dark else QColor("#c8b8e8")
                p.fillRect(x0, y0, C, C, bg)
                # podświetl wybór
                if self._sel == (r,c):
                    hi = QColor(th["acc"]); hi.setAlphaF(0.5)
                    p.fillRect(x0, y0, C, C, hi)
                # podświetl możliwe ruchy
                for nr,nc,_ in self._valid:
                    if nr==r and nc==c:
                        hi2 = QColor(th["grn"]); hi2.setAlphaF(0.45)
                        p.fillRect(x0, y0, C, C, hi2)

                v = self._board[r][c]
                if v == 0: continue
                cx2 = x0 + C//2; cy2 = y0 + C//2; rad = C//2 - 6
                if v in (1,2):
                    p.setBrush(QBrush(QColor(th["lav"]))); p.setPen(QPen(QColor(th["fg"]),2))
                else:
                    p.setBrush(QBrush(QColor(th["red"]))); p.setPen(QPen(QColor(th["fg"]),2))
                p.drawEllipse(cx2-rad, cy2-rad, rad*2, rad*2)
                if v in (2,4):   # dama – korona
                    p.setFont(QFont("Arial", 14, QFont.Weight.Bold))
                    p.setPen(QColor(th["ylw"]))
                    p.drawText(QRect(x0, y0, C, C), Qt.AlignmentFlag.AlignCenter, "♛")

        # HUD
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p.setPen(QColor(th["acc"]));  p.drawText(6, G*C+30, f"WYNIK: {self._score}")
        turn = "Twoja kolej" if self._phase=="player" else "AI myśli..."
        p.setPen(QColor(th["ylw"])); p.drawText(G*C//2 - 50, G*C+30, turn)
        ai_cnt  = sum(1 for r in range(G) for c in range(G) if self._board[r][c] in (3,4))
        pl_cnt  = sum(1 for r in range(G) for c in range(G) if self._board[r][c] in (1,2))
        p.setPen(QColor(th["dim"]));  p.drawText(G*C - 130, G*C+30, f"Ty:{pl_cnt}  AI:{ai_cnt}")

        if self._game_over:
            won = self._all_moves("player") == [] and bool(self._all_moves("ai")) == False
            # kto nie ma ruchów – przegrał
            pl_ok = bool(self._all_moves("player"))
            ai_ok = bool(self._all_moves("ai"))
            if not ai_ok: msg = "WYGRAŁEŚ! 🎉"
            elif not pl_ok: msg = "PRZEGRAŁEŚ 💀"
            else: msg = "REMIS"
            self._draw_overlay(p, msg, tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  15. TYPING SPEED — test prędkości pisania
# ════════════════════════════════════════════════════════════════════════════
class TypingWidget(BaseGame):
    GAME_ID   = "typing"
    GAME_NAME = "Typing Speed"
    W, H      = 1100, 620

    WORDS_PL = [
        "zamek","morze","góra","rzeka","las","dom","kot","pies","ryba","ptak",
        "słońce","księżyc","gwiazda","chmura","deszcz","śnieg","wiatr","ogień",
        "woda","ziemia","czas","dzień","noc","rok","miesiąc","tydzień","godzina",
        "minuta","sekunda","serce","głowa","ręka","noga","oko","ucho","usta",
        "okno","drzwi","stół","krzesło","łóżko","szafa","lampa","zegar","telefon",
        "komputer","klawiatura","ekran","mysz","program","kod","pętla","zmienna",
        "funkcja","klasa","obiekt","metoda","lista","słownik","indeks","plik",
    ]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._typed = ""
        self._start_time = 0.0
        self._started = False
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def _tick_ms(self): return 200
    def _tick(self):
        if self._running and self._started:
            import time
            elapsed = time.time() - self._start_time
            if elapsed >= 60:
                self._end_game()
        self.update()

    def _init_game(self):
        import time
        words = random.choices(self.WORDS_PL, k=40)
        self._words       = words
        self._word_idx    = 0
        self._typed       = ""
        self._correct     = 0
        self._wrong       = 0
        self._started     = False
        self._start_time  = 0.0
        self._elapsed     = 0.0
        self._set_score(0)

    def _tick(self):
        import time
        if self._running and self._started:
            self._elapsed = time.time() - self._start_time
            if self._elapsed >= 60:
                self._end_game()
        self.update()

    def keyPressEvent(self, e):
        if not self._running: return
        k = e.key()
        if k == Qt.Key.Key_P: self.pause_resume(); return
        if k == Qt.Key.Key_R and self._game_over: self.start_game(); return
        if self._game_over: return

        import time
        if not self._started and e.text():
            self._started = True; self._start_time = time.time()

        if k == Qt.Key.Key_Space:
            target = self._words[self._word_idx] if self._word_idx < len(self._words) else ""
            if self._typed == target:
                self._correct += 1
                self._set_score(self._score + 10)
            else:
                self._wrong += 1
            self._typed = ""
            self._word_idx += 1
            if self._word_idx >= len(self._words):
                self._end_game()
        elif k == Qt.Key.Key_Backspace:
            self._typed = self._typed[:-1]
        elif e.text() and e.text().isprintable() and e.text() != " ":
            self._typed += e.text()
        self.update()
        e.accept()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        th = self.theme
        p.fillRect(self.rect(), QColor(th["bg"]))

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_typing")); return

        # timer
        remaining = max(0, 60 - int(self._elapsed))
        p.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
        col_t = QColor(th["red"]) if remaining < 10 else QColor(th["acc"])
        p.setPen(col_t)
        p.drawText(QRect(0, 10, W, 60), Qt.AlignmentFlag.AlignCenter, f"{remaining}s")

        # wynik
        p.setFont(QFont("Consolas", 11)); p.setPen(QColor(th["grn"]))
        p.drawText(20, 55, f"✓ {self._correct}")
        p.setPen(QColor(th["red"]));  p.drawText(100, 55, f"✗ {self._wrong}")
        p.setPen(QColor(th["ylw"]));  p.drawText(180, 55, f"WPM ≈ {self._correct}")

        # słowa (kontekst: poprzednie / aktualne / następne)
        y_start = 100
        for offset in range(-1, 5):
            idx = self._word_idx + offset
            if not (0 <= idx < len(self._words)): continue
            word = self._words[idx]
            if offset < 0:
                col = QColor(th["dim"])
            elif offset == 0:
                col = QColor(th["fg"])
            else:
                col = QColor(th["dim"])
            p.setFont(QFont("Consolas", 16 if offset == 0 else 13))
            p.setPen(col)
            p.drawText(30, y_start + offset * 36, word)

        # pole wpisywania
        target = self._words[self._word_idx] if self._word_idx < len(self._words) else ""
        box_y = y_start + 8; box_h = 46
        p.setBrush(QBrush(QColor(th["card"]))); p.setPen(QPen(QColor(th["acc"]), 2))
        p.drawRoundedRect(W//2 - 10, box_y, W//2 - 20, box_h, 8, 8)

        # koloruj litery
        x_cur = W//2 + 5
        p.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        for i, ch in enumerate(self._typed):
            if i < len(target):
                color = QColor(th["grn"]) if ch == target[i] else QColor(th["red"])
            else:
                color = QColor(th["red"])
            p.setPen(color); p.drawText(x_cur, box_y + 30, ch)
            x_cur += p.fontMetrics().horizontalAdvance(ch)
        # kursor
        p.setPen(QPen(QColor(th["acc"]), 2))
        p.drawLine(x_cur + 1, box_y + 8, x_cur + 1, box_y + box_h - 8)
        # szare pozostałe litery
        p.setFont(QFont("Consolas", 18)); p.setPen(QColor(th["dim"]))
        rem_word = target[len(self._typed):]
        p.drawText(x_cur + 3, box_y + 30, rem_word)

        if not self._started:
            p.setFont(QFont("Consolas", 10)); p.setPen(QColor(th["dim"]))
            p.drawText(QRect(0, H - 30, W, 24), Qt.AlignmentFlag.AlignCenter,
                       "Zacznij pisać, aby uruchomić timer")

        if self._game_over:
            wpm = self._correct
            acc = int(100 * self._correct / max(1, self._correct + self._wrong))
            self._draw_overlay(p, f"KONIEC!  {wpm} WPM",
                               f"Dokładność: {acc}%  Błędy: {self._wrong}  |  R=restart")
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  16. PONG 2P (dwóch graczy na jednej klawiaturze)
# ════════════════════════════════════════════════════════════════════════════
class Pong2PWidget(PongWidget):
    """Pong dla dwóch graczy: gracz1=W/S, gracz2=Up/Down."""
    GAME_ID   = "pong2p"
    GAME_NAME = "Pong 2 Graczy"

    def _tick(self):
        if not self._running: return
        spd = 6
        if Qt.Key.Key_W in self._keys: self._ly = max(0, self._ly - spd)
        if Qt.Key.Key_S in self._keys: self._ly = min(self.H - self.PAD_H, self._ly + spd)
        if Qt.Key.Key_Up   in self._keys: self._ry = max(0, self._ry - spd)
        if Qt.Key.Key_Down in self._keys: self._ry = min(self.H - self.PAD_H, self._ry + spd)

        self._trail.append((int(self._bx), int(self._by)))
        if len(self._trail) > 14: self._trail.pop(0)

        self._bx += self._vx; self._by += self._vy
        if self._by <= self.BALL_R:        self._by = float(self.BALL_R); self._vy *= -1
        if self._by >= self.H - self.BALL_R: self._by = float(self.H - self.BALL_R); self._vy *= -1

        if (self._bx - self.BALL_R <= self._lx + self.PAD_W and
                self._ly <= self._by <= self._ly + self.PAD_H and self._vx < 0):
            self._vx = min(abs(self._vx) * 1.04, 14)
            self._vy = (self._by - self._ly - self.PAD_H/2) / (self.PAD_H/2) * 6

        if (self._bx + self.BALL_R >= self._rx and
                self._ry <= self._by <= self._ry + self.PAD_H and self._vx > 0):
            self._vx = -min(abs(self._vx) * 1.04, 14)
            self._vy = (self._by - self._ry - self.PAD_H/2) / (self.PAD_H/2) * 6

        if self._bx < 0:
            self._sr += 1; self._reset_ball(-1)
        elif self._bx > self.W:
            self._sl += 1; self._set_score(self._sl * 10); self._reset_ball(1)

        if self._sl >= self._max_score or self._sr >= self._max_score:
            self._end_game(); return
        self.update()

    def paintEvent(self, ev):
        super().paintEvent(ev)
        # nadpisz etykiety "GRACZ" / "AI" → "GRACZ 1" / "GRACZ 2"
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setFont(QFont("Consolas", 9)); p.setPen(QColor(self.theme['dim']))
        p.drawText(self.W//4 - 28, 72, "GRACZ 1")
        p.drawText(self.W//2 + 14, 72, "GRACZ 2")
        p.drawText(10, self.H - 10, "G1: W/S   G2: ↑/↓   P=pauza")


# ════════════════════════════════════════════════════════════════════════════
#  17. SOKOBAN (pchaj skrzynie na cele)
# ════════════════════════════════════════════════════════════════════════════
class SokobanWidget(BaseGame):
    GAME_ID   = "sokoban"
    GAME_NAME = "Sokoban"
    CELL      = 76

    LEVELS = [
        # poziom 1
        ["#########",
         "#   #   #",
         "# $ . $ #",
         "#   #   #",
         "# $ . $ #",
         "#   @   #",
         "#########"],
        # poziom 2
        ["##########",
         "#        #",
         "# $$ ..  #",
         "#  $  .  #",
         "#   @    #",
         "#        #",
         "##########"],
        # poziom 3
        ["###########",
         "#   #     #",
         "# $ . $ . #",
         "#   #   # #",
         "# $ . $   #",
         "#    @    #",
         "###########"],
    ]

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._level_idx = 0
        self._load_level(0)


    def _tick_ms(self): return 200

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0 and hasattr(self, '_level_idx'):
            lvl = self.LEVELS[self._level_idx]
            cols = max(len(row) for row in lvl)
            rows = len(lvl)
            self.CELL = max(16, min((W - 2) // cols, (H - 50) // rows))
        elif W > 0 and H > 0:
            self.CELL = max(16, min((W - 2) // 20, (H - 50) // 20))
    def _tick(self): self.update()

    def _load_level(self, idx):
        lvl = self.LEVELS[idx % len(self.LEVELS)]
        self._walls: set = set()
        self._boxes: set = set()
        self._goals: set = set()
        self._player = (0, 0)
        for r, row in enumerate(lvl):
            for c, ch in enumerate(row):
                if ch == '#': self._walls.add((r,c))
                elif ch == '$': self._boxes.add((r,c))
                elif ch == '.': self._goals.add((r,c))
                elif ch == '@': self._player = (r,c)
                elif ch == '+': self._player = (r,c); self._goals.add((r,c))
                elif ch == '*': self._boxes.add((r,c)); self._goals.add((r,c))
        self._rows = len(lvl)
        self._cols = max(len(row) for row in lvl)
        self._moves_cnt = 0

    def _init_game(self):
        self._level_idx = 0
        self._load_level(0)
        self._set_score(0)

    def _key(self, e):
        if not self._running: return
        k = e.key()
        dirs = {Qt.Key.Key_Up:(-1,0), Qt.Key.Key_Down:(1,0),
                Qt.Key.Key_Left:(0,-1), Qt.Key.Key_Right:(0,1),
                Qt.Key.Key_W:(-1,0), Qt.Key.Key_S:(1,0),
                Qt.Key.Key_A:(0,-1), Qt.Key.Key_D:(0,1)}
        if k not in dirs: return
        dr, dc = dirs[k]
        pr, pc = self._player
        nr, nc = pr+dr, pc+dc
        if (nr,nc) in self._walls: return
        if (nr,nc) in self._boxes:
            br, bc = nr+dr, nc+dc
            if (br,bc) in self._walls or (br,bc) in self._boxes: return
            self._boxes.discard((nr,nc)); self._boxes.add((br,bc))
        self._player = (nr,nc); self._moves_cnt += 1
        # sprawdź wygranę
        if self._boxes == self._goals:
            pts = max(100, 500 - self._moves_cnt * 2)
            self._set_score(self._score + pts)
            self._level_idx += 1
            if self._level_idx >= len(self.LEVELS):
                self._end_game()
            else:
                self._load_level(self._level_idx)
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; C = self.CELL
        p.fillRect(self.rect(), QColor(th["bg"]))

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_sokoban")); return

        OFF_Y = 40
        for r in range(self._rows):
            for c in range(self._cols):
                x0 = c*C+1; y0 = r*C+OFF_Y
                pos = (r,c)
                if pos in self._walls:
                    p.setBrush(QBrush(QColor(th["card2"]))); p.setPen(QPen(QColor(th["brd"]),1))
                    p.drawRect(x0, y0, C, C)
                    # cegły
                    p.setPen(QPen(QColor(th["brd"]),1))
                    p.drawLine(x0,y0+C//2,x0+C,y0+C//2)
                    p.drawLine(x0+C//2,y0,x0+C//2,y0+C//2)
                    p.drawLine(x0+C//4,y0+C//2,x0+C//4,y0+C)
                    p.drawLine(x0+3*C//4,y0+C//2,x0+3*C//4,y0+C)
                elif pos in self._goals:
                    p.fillRect(x0, y0, C, C, QColor(th["bg"]))
                    p.setPen(QPen(QColor(th["ylw"]), 2))
                    p.drawEllipse(x0+C//2-8, y0+C//2-8, 16, 16)
                else:
                    p.fillRect(x0, y0, C, C, QColor(th["bg"]))
                if pos in self._boxes:
                    col = QColor(th["org"]) if pos not in self._goals else QColor(th["grn"])
                    p.setBrush(QBrush(col)); p.setPen(QPen(QColor(th["bg"]),2))
                    p.drawRoundedRect(x0+4, y0+4, C-8, C-8, 6, 6)
                    p.setFont(QFont("Arial",14)); p.setPen(QColor(th["bg"]))
                    p.drawText(QRect(x0,y0,C,C), Qt.AlignmentFlag.AlignCenter, "📦")
                if pos == self._player:
                    p.setBrush(QBrush(QColor(th["acc"]))); p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(x0+6, y0+6, C-12, C-12)
                    p.setFont(QFont("Arial",16)); p.setPen(Qt.PenStyle.NoPen)
                    p.drawText(QRect(x0,y0,C,C), Qt.AlignmentFlag.AlignCenter, "🧍")

        p.setFont(QFont("Consolas",9,QFont.Weight.Bold))
        p.setPen(QColor(th["acc"]));  p.drawText(6, 24, f"POZIOM: {self._level_idx+1}/{len(self.LEVELS)}")
        p.setPen(QColor(th["ylw"]));  p.drawText(160, 24, f"RUCHY: {self._moves_cnt}")
        p.setPen(QColor(th["grn"]));  p.drawText(300, 24, f"WYNIK: {self._score}")

        if self._game_over:
            self._draw_overlay(p, tr("ov_sokoban_win"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  POPUP LISTA GIER
# ════════════════════════════════════════════════════════════════════════════
class GamePickerPopup(QDialog):
    game_selected = pyqtSignal(int)

    def __init__(self, theme: dict, anchor_widget: QWidget, parent=None):
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        th = self.theme = theme

        outer = QVBoxLayout(self); outer.setContentsMargins(4, 4, 4, 4)

        panel = QWidget(); panel.setObjectName("panel")
        panel.setStyleSheet(
            f"#panel{{background:{th['card']};border:1px solid {th['acc']};"
            f"border-radius:12px;}}"
        )
        vl = QVBoxLayout(panel); vl.setContentsMargins(8, 10, 8, 10); vl.setSpacing(4)

        hdr_lbl = QLabel(tr("btn_pick_game"))
        hdr_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hdr_lbl.setStyleSheet(
            f"color:{th['acc']};font-family:'Courier New';font-size:10pt;"
            f"font-weight:bold;letter-spacing:2px;padding:2px 0 6px 0;"
            f"background:transparent;"
        )
        vl.addWidget(hdr_lbl)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{th['acc']};max-height:1px;"); vl.addWidget(sep)

        self._list = QListWidget()
        self._list.setStyleSheet(
            f"QListWidget{{background:transparent;border:none;outline:none;}}"
            f"QListWidget::item{{color:{th['fg']};padding:7px 14px;"
            f"border-radius:6px;font-family:'Courier New';font-size:10pt;}}"
            f"QListWidget::item:hover{{background:{th['card2']};"
            f"color:{th['acc']};}}"
            f"QListWidget::item:selected{{background:{th['acc']};"
            f"color:{th['bg']};}}"
            f"QScrollBar:vertical{{background:{th['card2']};width:6px;"
            f"border-radius:3px;}}"
            f"QScrollBar::handle:vertical{{background:{th['acc']};border-radius:3px;}}"
        )
        self._list.setFixedWidth(268)
        self._list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        hs = load_hs()
        for idx, (gid, name, _) in enumerate(GAMES):
            icon = ICONS.get(gid, "🎮")
            best = hs.get(gid, 0)
            suffix = f"  [{best}]" if best else ""
            display_name = get_game_name(gid, name)
            item = QListWidgetItem(f"  {icon}  {display_name}{suffix}")
            item.setData(Qt.ItemDataRole.UserRole, idx)
            self._list.addItem(item)

        item_h = 40; max_vis = 16
        self._list.setFixedHeight(item_h * min(len(GAMES), max_vis) + 6)
        self._list.itemClicked.connect(self._on_click)
        vl.addWidget(self._list)
        outer.addWidget(panel)

        btn_pos = anchor_widget.mapToGlobal(QPoint(0, anchor_widget.height() + 6))
        self.move(btn_pos)

    def _on_click(self, item):
        self.game_selected.emit(item.data(Qt.ItemDataRole.UserRole))
        self.close()


# ════════════════════════════════════════════════════════════════════════════
#  NEONOWY HEADER
# ════════════════════════════════════════════════════════════════════════════
class NeonHeader(QWidget):
    """Header rysowany przez QPainter — gradient + scanlines + neon tytuł."""
    pick_clicked   = pyqtSignal()
    hs_clicked     = pyqtSignal()
    about_clicked  = pyqtSignal()
    lang_changed   = pyqtSignal()   # emitowany po zmianie języka

    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.setFixedHeight(42)
        self._game_name = ""
        self._tick = 0
        self._timer = QTimer(self); self._timer.timeout.connect(self._pulse); self._timer.start(60)
        th = theme

        # ── Przycisk wyboru gry (środek) ─────────────────────────────────
        self._pick_btn = QPushButton(tr("hdr_pick_btn"), self)
        self._pick_btn.setStyleSheet(
            f"QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {th['acc']},stop:1 {th['lav']});"
            f"color:{th['bg']};border:none;padding:3px 12px;border-radius:5px;"
            f"font-family:'Courier New';font-size:8pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {th['lav']},stop:1 {th['mnt']});}}"
            f"QPushButton:pressed{{background:{th['glow']};}}"
        )
        self._pick_btn.clicked.connect(self.pick_clicked)

        # ── Hi-Score ──────────────────────────────────────────────────────
        self._hs_btn = QPushButton("🏆", self)
        self._hs_btn.setStyleSheet(
            f"QPushButton{{background:{th['card2']};color:{th['ylw']};"
            f"border:1px solid {th['ylw']};padding:2px 6px;"
            f"border-radius:5px;font-size:9pt;}}"
            f"QPushButton:hover{{background:{th['card']};color:{th['acc']};"
            f"border-color:{th['acc']};}}"
        )
        self._hs_btn.clicked.connect(self.hs_clicked)

        # ── About ─────────────────────────────────────────────────────────
        self._about_btn = QPushButton("ℹ", self)
        self._about_btn.setStyleSheet(
            f"QPushButton{{background:{th['card2']};color:{th['acc']};"
            f"border:1px solid {th['acc']};padding:2px 6px;"
            f"border-radius:5px;font-size:10pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:{th['acc']};color:{th['bg']};}}"
        )
        self._about_btn.clicked.connect(self.about_clicked)

        # ── Przełącznik języka EN/PL ──────────────────────────────────────
        self._lang_btn = QPushButton(tr("lang_switch"), self)
        self._lang_btn.setToolTip(tr("lang_tooltip"))
        self._lang_btn.setStyleSheet(
            f"QPushButton{{background:{th['card2']};color:{th['grn']};"
            f"border:1px solid {th['grn']};padding:2px 6px;"
            f"border-radius:5px;font-family:'Courier New';font-size:7pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:{th['grn']};color:{th['bg']};}}"
            f"QPushButton:pressed{{background:{th['card']};}}"
        )
        self._lang_btn.clicked.connect(self._toggle_lang)

    def _toggle_lang(self):
        new_lang = "pl" if get_lang() == "en" else "en"
        set_lang(new_lang)
        self._lang_btn.setText(tr("lang_switch"))
        self._lang_btn.setToolTip(tr("lang_tooltip"))
        self.lang_changed.emit()

    def _pulse(self):
        self._tick += 1; self.update()

    def resizeEvent(self, ev):
        W = self.width()
        H = self.height()
        BTN_H = 28
        BTN_Y = (H - BTN_H) // 2

        # Lewa strona: przycisk ◈ Menu (88px) + gap + pick_btn (rozciągliwy)
        # Prawa strona: lang(44) + gap(6) + about(34) + gap(6) + hs(40)
        # Wszystko z marginesem 6px od krawędzi

        RIGHT_MARGIN = 6
        GAP = 6

        lang_w   = 44
        about_w  = 34
        hs_w     = 40

        # prawe przyciski — od prawej do lewej
        lang_x  = W - RIGHT_MARGIN - lang_w
        about_x = lang_x - GAP - about_w
        hs_x    = about_x - GAP - hs_w

        self._lang_btn.move(lang_x,  BTN_Y); self._lang_btn.resize(lang_w,  BTN_H)
        self._about_btn.move(about_x, BTN_Y); self._about_btn.resize(about_w, BTN_H)
        self._hs_btn.move(hs_x,    BTN_Y); self._hs_btn.resize(hs_w,    BTN_H)

        # pick_btn: zaczyna się za menu_btn, kończy przed hs_btn
        pick_x = 86
        pick_w = max(80, hs_x - 10 - pick_x)
        self._pick_btn.move(pick_x, BTN_Y); self._pick_btn.resize(pick_w, BTN_H)

    def set_game(self, name: str):
        self._game_name = name
        self._pick_btn.setText(f"🎮  {name}  ▾")

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; W = self.width(); H = self.height()
        # gradient
        g = QLinearGradient(0, 0, W, 0)
        g.setColorAt(0.0, QColor("#0d0d2e"))
        g.setColorAt(0.4, QColor("#1a0a2e"))
        g.setColorAt(1.0, QColor("#0d0d1a"))
        p.fillRect(0, 0, W, H, QBrush(g))
        draw_grid_bg(p, W, H, 18, "#14143a")
        draw_scanlines(p, W, H, 18)

        # linia dolna (pulsująca)
        pulse_a = int(180 + 60 * m.sin(self._tick * 0.07))
        lc = QColor(th['acc']); lc.setAlpha(pulse_a // 2)
        p.setPen(QPen(lc, 1)); p.drawLine(0, H-1, W, H-1)


# ════════════════════════════════════════════════════════════════════════════
#  18. PAC-MAN (uproszczony)
# ════════════════════════════════════════════════════════════════════════════
class PacManWidget(BaseGame):
    GAME_ID   = "pacman"
    GAME_NAME = "Pac-Man"
    CELL = 30
    # Mapa: 0=ściana, 1=kropka, 2=pusta, 3=power-pellet
    MAP_TEMPLATE = [
        "####################",
        "#........##........#",
        "#.##.###.##.###.##.#",
        "#3##.###.##.###.##3#",
        "#..................#",
        "#.##.#.######.#.##.#",
        "#....#...##...#....#",
        "####.###.  .###.####",
        "####.#    G #.####",
        "    .  GGGG  .    ",
        "####.#      #.####",
        "####.#.######.#.####",
        "#........##........#",
        "#.##.###.##.###.##.#",
        "#3..#.........#..3#",
        "##.#.#.######.#.#.##",
        "#....#...##...#....#",
        "#.######.##.######.#",
        "#..................#",
        "####################",
    ]

    DIRS = {
        Qt.Key.Key_Left: (0,-1), Qt.Key.Key_Right: (0,1),
        Qt.Key.Key_Up: (-1,0),  Qt.Key.Key_Down: (1,0),
        Qt.Key.Key_A:  (0,-1),  Qt.Key.Key_D:    (0,1),
        Qt.Key.Key_W:  (-1,0),  Qt.Key.Key_S:    (1,0),
    }

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        C = self.CELL
        self._next_dir = (0, 1)

    def _tick_ms(self): return 120

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            self.CELL = max(10, min(W // 20, H // 20))

    def _init_game(self):
        self._build_map()
        self._pac   = [14, 9]       # [row, col] pacmana
        self._dir   = (0, 1)
        self._next_dir = (0, 1)
        self._lives = 3
        self._dots_left = sum(1 for row in self._grid for c in row if c in (1,3))
        self._power_ticks = 0
        self._ghosts = [
            {"pos": [9, 10], "dir": (0,1), "frightened": False, "color": self.theme["red"]},
            {"pos": [9, 9],  "dir": (0,-1),"frightened": False, "color": "#FFB8FF"},
            {"pos": [9, 8],  "dir": (1,0), "frightened": False, "color": "#FFB8AE"},
            {"pos": [9, 11], "dir": (-1,0),"frightened": False, "color": "#FFB897"},
        ]
        self._anim_tick = 0
        self._set_score(0)

    def _build_map(self):
        self._grid = []
        for row in self.MAP_TEMPLATE:
            r = []
            for ch in row:
                if ch == '#': r.append(0)
                elif ch == '.': r.append(1)
                elif ch == '3': r.append(3)
                else: r.append(2)
            # pad/trim to 20
            while len(r) < 20: r.append(2)
            self._grid.append(r[:20])
        while len(self._grid) < 20:
            self._grid.append([2]*20)

    def _walkable(self, grid, r, c):
        if not (0 <= r < 20 and 0 <= c < 20): return False
        return grid[r][c] != 0

    def _tick(self):
        if not self._running: return
        self._anim_tick += 1
        C = self.CELL

        # Pac-Man ruch
        pr, pc = self._pac
        # Próbuj next_dir
        nr2, nc2 = pr + self._next_dir[0], pc + self._next_dir[1]
        if self._walkable(self._grid, nr2, nc2):
            self._dir = self._next_dir
        nr, nc = pr + self._dir[0], pc + self._dir[1]
        # tunel boczny
        nc = nc % 20; nr = max(0, min(19, nr))
        if self._walkable(self._grid, nr, nc):
            self._pac = [nr, nc]
            cell = self._grid[nr][nc]
            if cell == 1:
                self._grid[nr][nc] = 2
                self._dots_left -= 1
                self._set_score(self._score + 10)
            elif cell == 3:
                self._grid[nr][nc] = 2
                self._dots_left -= 1
                self._set_score(self._score + 50)
                self._power_ticks = 30
                for g in self._ghosts: g["frightened"] = True

        if self._power_ticks > 0:
            self._power_ticks -= 1
            if self._power_ticks == 0:
                for g in self._ghosts: g["frightened"] = False

        # Duchy ruch (co 2 ticki)
        if self._anim_tick % 2 == 0:
            for g in self._ghosts:
                gr, gc = g["pos"]
                # Zbierz możliwe kierunki (bez cofania)
                rev = (-g["dir"][0], -g["dir"][1])
                options = []
                for d in [(0,1),(0,-1),(1,0),(-1,0)]:
                    if d == rev: continue
                    nr2, nc2 = gr+d[0], gc+d[1]
                    nc2 = nc2 % 20
                    if self._walkable(self._grid, nr2, nc2):
                        options.append(d)
                if not options: options = [rev]
                if g["frightened"]:
                    g["dir"] = random.choice(options)
                else:
                    # Idź w stronę pacmana
                    tr, tc = self._pac
                    best = min(options, key=lambda d: (gr+d[0]-tr)**2+(gc+d[1]-tc)**2)
                    # 70% szansy na cel, 30% losowo
                    g["dir"] = best if random.random() < 0.7 else random.choice(options)
                new_r = gr + g["dir"][0]
                new_c = (gc + g["dir"][1]) % 20
                if self._walkable(self._grid, new_r, new_c):
                    g["pos"] = [new_r, new_c]

        # Kolizja pac ↔ duch
        for g in self._ghosts:
            if g["pos"] == self._pac:
                if g["frightened"]:
                    g["pos"] = [9, 9]
                    g["frightened"] = False
                    self._set_score(self._score + 200)
                else:
                    self._lives -= 1
                    if self._lives <= 0:
                        self._end_game(); return
                    # reset pozycji
                    self._pac = [14, 9]
                    for idx, gg in enumerate(self._ghosts):
                        gg["pos"] = [9, 9+idx]

        if self._dots_left == 0:
            self._set_score(self._score + 500)
            self._build_map()
            self._dots_left = sum(1 for row in self._grid for c in row if c in (1,3))
            self._pac = [14, 9]

        self.update()

    def _key(self, e):
        if e.key() in self.DIRS:
            self._next_dir = self.DIRS[e.key()]

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; C = self.CELL; W = self.width(); H = self.height()

        p.fillRect(self.rect(), QColor("#000010"))
        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_pacman"))
            return

        # siatka
        for r in range(20):
            for c in range(20):
                x0, y0 = c*C, r*C
                cell = self._grid[r][c]
                if cell == 0:
                    # ściana z gradientem
                    wg = QLinearGradient(x0, y0, x0+C, y0+C)
                    wg.setColorAt(0, QColor("#1a1aff"))
                    wg.setColorAt(1, QColor("#0000aa"))
                    p.fillRect(x0, y0, C, C, QBrush(wg))
                    # ramka neonowa ściany
                    p.setPen(QPen(QColor("#4444ff"), 1))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawRect(x0, y0, C, C)
                elif cell == 1:
                    p.fillRect(x0, y0, C, C, QColor("#000010"))
                    p.setBrush(QBrush(QColor("#ffff88")))
                    p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(x0+C//2-2, y0+C//2-2, 4, 4)
                elif cell == 3:
                    p.fillRect(x0, y0, C, C, QColor("#000010"))
                    pulse = (m.sin(self._anim_tick*0.2)+1)/2
                    pw_c = QColor(th["acc"]); pw_c.setAlphaF(0.5+0.5*pulse)
                    p.setBrush(QBrush(pw_c)); p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(x0+C//2-5, y0+C//2-5, 10, 10)
                else:
                    p.fillRect(x0, y0, C, C, QColor("#000010"))

        # duchy
        for g in self._ghosts:
            gr, gc = g["pos"]
            gx = gc*C + 3; gy = gr*C + 3
            gw = C - 6; gh = C - 6
            if g["frightened"]:
                pulse = (m.sin(self._anim_tick*0.3)+1)/2
                ghost_c = QColor("#0000ff") if pulse > 0.5 else QColor("#ffffff")
            else:
                ghost_c = QColor(g["color"])
            p.setBrush(QBrush(ghost_c)); p.setPen(Qt.PenStyle.NoPen)
            # ciało ducha
            p.drawRoundedRect(gx, gy, gw, gh//2+gh//4, gh//3, gh//3)
            p.drawRect(gx, gy+gh//3, gw, gh//2)
            # nogi zębate
            tooth_w = gw // 3
            for i in range(3):
                tx = gx + i*tooth_w
                py_top = gy + gh - gh//4
                py_bot = gy + gh
                points = [
                    (tx, py_top), (tx+tooth_w//2, py_bot), (tx+tooth_w, py_top)
                ]
                path = QPainterPath()
                path.moveTo(*points[0]); path.lineTo(*points[1]); path.lineTo(*points[2])
                p.drawPath(path)
            # oczy
            p.setBrush(QBrush(QColor("white")))
            p.drawEllipse(gx+2, gy+3, gw//3, gh//3)
            p.drawEllipse(gx+gw//2+1, gy+3, gw//3, gh//3)
            p.setBrush(QBrush(QColor("#000088")))
            p.drawEllipse(gx+4, gy+5, gw//6, gh//6)
            p.drawEllipse(gx+gw//2+3, gy+5, gw//6, gh//6)

        # Pac-Man
        pr, pc = self._pac
        px = pc*C + 1; py = pr*C + 1; ps = C - 2
        mouth_angle = int(30 * abs(m.sin(self._anim_tick * 0.25)))
        dr = self._dir
        base_angle = {(0,1):0, (0,-1):180, (-1,0):90, (1,0):270}.get(dr, 0)

        pac_g = QRadialGradient(px+ps//2, py+ps//2, ps//2)
        pac_g.setColorAt(0, QColor("#ffff44"))
        pac_g.setColorAt(1, QColor("#ffaa00"))
        p.setBrush(QBrush(pac_g)); p.setPen(QPen(QColor("#cc8800"), 1))
        p.drawPie(px, py, ps, ps,
                  (base_angle + mouth_angle)*16,
                  (360 - mouth_angle*2)*16)

        # HUD
        p.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        p.setPen(QColor(th["ylw"]))
        p.drawText(4, H-6, f"WYNIK: {self._score}")
        p.setPen(QColor(th["red"]))
        p.drawText(W//2-30, H-6, "● " * self._lives)
        p.setPen(QColor(th["dim"]))
        p.drawText(W-90, H-6, f"DOTS: {self._dots_left}")

        draw_scanlines(p, W, H, 16)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_game_over"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  19. BLACKJACK (21) vs AI krupier
# ════════════════════════════════════════════════════════════════════════════
class BlackjackWidget(BaseGame):
    GAME_ID   = "blackjack"
    GAME_NAME = "Blackjack"
    W, H      = 900, 620

    SUITS  = ["♠", "♥", "♦", "♣"]
    VALUES = ["A","2","3","4","5","6","7","8","9","10","J","Q","K"]
    SUIT_COLORS = {"♠": "#e8e8ff", "♣": "#e8e8ff", "♥": "#f87171", "♦": "#f87171"}

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        self._phase = "idle"   # idle | bet | player | dealer | result
        self._bank  = 1000
        self._bet   = 50
        self._msg   = ""
        self._result_timer = 0

    def _tick_ms(self): return 80

    def _tick(self):
        if self._phase == "dealer":
            # Krupier dobiera karty co 6 ticków
            self._dealer_tick = getattr(self, "_dealer_tick", 0) + 1
            if self._dealer_tick % 6 == 0:
                dv = self._hand_value(self._dealer_hand)
                if dv < 17:
                    self._dealer_hand.append(self._draw_card())
                else:
                    self._resolve()
        if self._result_timer > 0:
            self._result_timer -= 1
        self.update()

    def _init_game(self):
        self._bank  = 1000
        self._bet   = 50
        self._phase = "bet"
        self._msg   = "Ustaw zakład i kliknij DEAL"
        self._deck  = self._make_deck()
        self._player_hand = []
        self._dealer_hand = []
        self._dealer_tick = 0
        self._result_timer = 0
        self._set_score(0)
        self.setFocus()

    def _make_deck(self):
        deck = [(v, s) for s in self.SUITS for v in self.VALUES] * 2
        random.shuffle(deck)
        return deck

    def _draw_card(self):
        if not self._deck:
            self._deck = self._make_deck()
        return self._deck.pop()

    def _card_value(self, card):
        v = card[0]
        if v in ("J","Q","K"): return 10
        if v == "A": return 11
        return int(v)

    def _hand_value(self, hand):
        total = sum(self._card_value(c) for c in hand)
        aces  = sum(1 for c in hand if c[0] == "A")
        while total > 21 and aces:
            total -= 10; aces -= 1
        return total

    def _deal(self):
        if self._bet > self._bank: self._bet = self._bank
        self._bank -= self._bet
        self._deck = self._make_deck()
        self._player_hand = [self._draw_card(), self._draw_card()]
        self._dealer_hand = [self._draw_card(), self._draw_card()]
        self._dealer_tick  = 0
        self._phase = "player"
        self._msg = "HIT = H  |  STAND = S  |  DOUBLE = D"
        if self._hand_value(self._player_hand) == 21:
            self._msg = "BLACKJACK!"; self._phase = "dealer"

    def _hit(self):
        if self._phase != "player": return
        self._player_hand.append(self._draw_card())
        pv = self._hand_value(self._player_hand)
        if pv > 21:
            self._msg = f"BUST! ({pv})"; self._resolve()
        elif pv == 21:
            self._stand()

    def _stand(self):
        if self._phase != "player": return
        self._phase = "dealer"; self._dealer_tick = 0

    def _double_down(self):
        if self._phase != "player" or len(self._player_hand) != 2: return
        extra = min(self._bet, self._bank)
        self._bank -= extra; self._bet += extra
        self._player_hand.append(self._draw_card())
        self._phase = "dealer"; self._dealer_tick = 0

    def _resolve(self):
        self._phase = "result"
        pv = self._hand_value(self._player_hand)
        dv = self._hand_value(self._dealer_hand)
        pbl = pv == 21 and len(self._player_hand) == 2
        dbl = dv == 21 and len(self._dealer_hand) == 2

        if pv > 21:
            self._msg = f"PRZEGRANA — BUST ({pv})"; winnings = 0
        elif dv > 21:
            self._msg = f"WYGRANA — dealer bust ({dv})!"; winnings = self._bet * 2
        elif pbl and not dbl:
            self._msg = "🃏 BLACKJACK! (3:2)"; winnings = int(self._bet * 2.5)
        elif pv > dv:
            self._msg = f"WYGRANA! {pv} > {dv}"; winnings = self._bet * 2
        elif pv == dv:
            self._msg = f"REMIS ({pv})"; winnings = self._bet
        else:
            self._msg = f"PRZEGRANA {pv} < {dv}"; winnings = 0

        self._bank += winnings
        self._set_score(self._score + max(0, winnings - self._bet))
        self._result_timer = 60
        if self._bank <= 0:
            self._end_game()

    def _key(self, e):
        k = e.key()
        if self._phase == "bet":
            if k in (Qt.Key.Key_Up, Qt.Key.Key_W):
                self._bet = min(self._bank, self._bet + 10); self.update()
            elif k in (Qt.Key.Key_Down, Qt.Key.Key_S):
                self._bet = max(10, self._bet - 10); self.update()
            elif k in (Qt.Key.Key_Return, Qt.Key.Key_Space,
                       Qt.Key.Key_D, Qt.Key.Key_H):
                self._deal()
        elif self._phase == "player":
            if k == Qt.Key.Key_H: self._hit()
            elif k == Qt.Key.Key_S: self._stand()
            elif k == Qt.Key.Key_D: self._double_down()
        elif self._phase == "result":
            if k in (Qt.Key.Key_Return, Qt.Key.Key_Space):
                self._phase = "bet"
                self._msg = "Ustaw zakład i kliknij DEAL"
                self._player_hand = []; self._dealer_hand = []
                if self._bank <= 0: self._end_game()

    def _draw_card_widget(self, p, card, x, y, face_up=True, small=False):
        th = self.theme
        W2 = 54 if not small else 40; H2 = 76 if not small else 56
        # tło karty
        p.setBrush(QBrush(QColor("#f0f0f8")))
        p.setPen(QPen(QColor("#888"), 1))
        p.drawRoundedRect(x, y, W2, H2, 6, 6)
        if not face_up:
            # rewers
            bg_c = QLinearGradient(x, y, x+W2, y+H2)
            bg_c.setColorAt(0, QColor("#1a1a8a")); bg_c.setColorAt(1, QColor("#000060"))
            p.fillRect(x+2, y+2, W2-4, H2-4, QBrush(bg_c))
            p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
            p.setPen(QColor("#4444ff"))
            p.drawText(QRect(x, y, W2, H2), Qt.AlignmentFlag.AlignCenter, "?")
            return
        val, suit = card
        col = QColor(self.SUIT_COLORS.get(suit, "#e8e8ff"))
        fs = 11 if not small else 8
        p.setFont(QFont("Courier New", fs, QFont.Weight.Bold))
        p.setPen(col)
        p.drawText(x+4, y+4+fs, val)
        p.drawText(x+4, y+4+fs*2+2, suit)
        fs2 = 18 if not small else 13
        p.setFont(QFont("Segoe UI Emoji", fs2))
        p.drawText(QRect(x, y+H2//3, W2, H2//2), Qt.AlignmentFlag.AlignCenter, suit)

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        th = self.theme; W = W; H = H

        # tło — zielony stół
        felt = QLinearGradient(0,0,0,H)
        felt.setColorAt(0, QColor("#0a3a0a")); felt.setColorAt(1, QColor("#061a06"))
        p.fillRect(self.rect(), QBrush(felt))
        draw_grid_bg(p, W, H, 40, "#0c3c0c")

        if not self._running and not self._game_over:
            self._draw_overlay(p, tr("ov_start_blackjack"))
            return

        # ── KRUPIER ──────────────────────────────────────────────────────────
        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        p.setPen(QColor(th["red"]))
        dv_show = self._hand_value(self._dealer_hand) if self._phase in ("dealer","result") \
                  else self._card_value(self._dealer_hand[0]) if self._dealer_hand else 0
        p.drawText(20, 38, f"KRUPIER  [{dv_show}]")
        for i, card in enumerate(self._dealer_hand):
            show = (self._phase in ("dealer","result")) or i == 0
            self._draw_card_widget(p, card, 20 + i*60, 50, face_up=show)

        # ── GRACZ ────────────────────────────────────────────────────────────
        pv = self._hand_value(self._player_hand)
        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        bust_col = th["red"] if pv > 21 else th["grn"]
        p.setPen(QColor(bust_col))
        p.drawText(20, H-152, f"TY  [{pv}]{'  BUST!' if pv>21 else '  BLACKJACK!' if pv==21 else ''}")
        for i, card in enumerate(self._player_hand):
            self._draw_card_widget(p, card, 20 + i*60, H-148)

        # ── PANEL BOCZNY ─────────────────────────────────────────────────────
        px2 = W - 190
        pill_rect(p, px2, 20, 170, H-40, 14, th["card"], th["brd"])

        p.setFont(QFont("Courier New", 11, QFont.Weight.Bold))
        p.setPen(QColor(th["ylw"]))
        p.drawText(QRect(px2, 30, 170, 28), Qt.AlignmentFlag.AlignCenter, "💰 BANK")
        p.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        bank_col = th["grn"] if self._bank > 200 else th["red"]
        p.setPen(QColor(bank_col))
        p.drawText(QRect(px2, 56, 170, 32), Qt.AlignmentFlag.AlignCenter, f"${self._bank}")

        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        p.setPen(QColor(th["acc"]))
        p.drawText(QRect(px2, 100, 170, 22), Qt.AlignmentFlag.AlignCenter, "ZAKŁAD")
        p.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        p.setPen(QColor(th["mnt"]))
        p.drawText(QRect(px2, 120, 170, 28), Qt.AlignmentFlag.AlignCenter, f"${self._bet}")

        # separator
        sep_c = QColor(th["brd"])
        p.setPen(QPen(sep_c, 1))
        p.drawLine(px2+16, 158, px2+154, 158)

        # przyciski akcji
        btn_defs = []
        if self._phase == "bet":
            btn_defs = [
                ("↑  +10",  th["grn"]),  ("↓  -10", th["red"]),
                ("▶  DEAL", th["acc"]),
            ]
        elif self._phase == "player":
            btn_defs = [
                ("H  HIT",    th["grn"]),
                ("S  STAND",  th["ylw"]),
                ("D  DOUBLE", th["acc"] if len(self._player_hand)==2 else th["brd"]),
            ]
        elif self._phase == "result":
            btn_defs = [("↵  NEXT", th["acc"])]

        for bi, (label, col) in enumerate(btn_defs):
            bx = px2 + 14; by = 170 + bi*44; bw = 142; bh = 36
            pill_rect(p, bx, by, bw, bh, 8, th["card2"], col)
            p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
            p.setPen(QColor(col))
            p.drawText(QRect(bx, by, bw, bh), Qt.AlignmentFlag.AlignCenter, label)

        # wynik rundy
        if self._msg:
            msg_col = th["grn"] if "WYGR" in self._msg or "BLACKJACK" in self._msg else \
                      th["red"] if "PRZE" in self._msg or "BUST" in self._msg else th["ylw"]
            p.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
            p.setPen(QColor(msg_col))
            msg_rect = QRect(px2, H-120, 170, 80)
            p.drawText(msg_rect, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop,
                       self._msg)

        # score
        p.setFont(QFont("Courier New", 8))
        p.setPen(QColor(th["dim"]))
        p.drawText(QRect(px2, H-44, 170, 22), Qt.AlignmentFlag.AlignCenter,
                   f"ZYSK: +{self._score}")

        draw_scanlines(p, W, H, 10)
        draw_vignette(p, W, H)
        if self._game_over:
            self._draw_overlay(p, tr("ov_bankrupt"), tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  20. CONNECT FOUR (4 w rzędzie) vs AI
# ════════════════════════════════════════════════════════════════════════════
class ConnectFourWidget(BaseGame):
    GAME_ID   = "connect4"
    GAME_NAME = "Connect Four"
    COLS, ROWS = 7, 6
    CELL       = 94

    def __init__(self, theme, parent=None):
        super().__init__(theme, parent)
        C = self.CELL
        self._hover_col = -1
        self.setMouseTracking(True)

    def _tick_ms(self): return 120

    def _on_resize(self):
        W, H = self.width(), self.height()
        if W > 0 and H > 0:
            self.CELL = max(20, min(W // (self.COLS + 1), (H - 60) // (self.ROWS + 1)))

    def _init_game(self):
        self._board   = [[0]*self.COLS for _ in range(self.ROWS)]
        self._phase   = "player"   # "player" | "ai" | "over"
        self._winner  = 0
        self._win_cells = []
        self._hover_col = -1
        self._ai_delay  = 0
        self._set_score(0)

    def _tick(self):
        if not self._running: return
        if self._phase == "ai":
            self._ai_delay += 1
            if self._ai_delay >= 4:
                self._ai_delay = 0
                self._ai_move()
        self.update()

    def _drop(self, col: int, player: int) -> int:
        """Upuść żeton gracza w kolumnie. Zwraca rząd lub -1."""
        for r in range(self.ROWS-1, -1, -1):
            if self._board[r][col] == 0:
                self._board[r][col] = player
                return r
        return -1

    def _check_win(self, player: int):
        """Sprawdź zwycięstwo i zwróć listę zwycięskich komórek."""
        b = self._board; R=self.ROWS; C=self.COLS
        dirs = [(0,1),(1,0),(1,1),(1,-1)]
        for r in range(R):
            for c in range(C):
                if b[r][c] != player: continue
                for dr, dc in dirs:
                    cells = [(r+dr*i, c+dc*i) for i in range(4)]
                    if all(0<=rr<R and 0<=cc<C and b[rr][cc]==player for rr,cc in cells):
                        return cells
        return []

    def _board_full(self):
        return all(self._board[0][c] != 0 for c in range(self.COLS))

    # ── AI minimax z alpha-beta ───────────────────────────────────────────────
    def _score_window(self, window, player):
        opp = 3 - player
        p_cnt = window.count(player); o_cnt = window.count(opp); e_cnt = window.count(0)
        if p_cnt == 4: return 10000
        if p_cnt == 3 and e_cnt == 1: return 10
        if p_cnt == 2 and e_cnt == 2: return 2
        if o_cnt == 3 and e_cnt == 1: return -80
        return 0

    def _static_eval(self, player):
        b = self._board; R=self.ROWS; C=self.COLS
        score = 0
        # środek planszy premiowany
        center = [b[r][C//2] for r in range(R)]
        score += center.count(player) * 4
        # okna poziome, pionowe, ukośne
        for r in range(R):
            for c in range(C-3):
                score += self._score_window([b[r][c+i] for i in range(4)], player)
        for c in range(C):
            for r in range(R-3):
                score += self._score_window([b[r+i][c] for i in range(4)], player)
        for r in range(R-3):
            for c in range(C-3):
                score += self._score_window([b[r+i][c+i] for i in range(4)], player)
            for c in range(3, C):
                score += self._score_window([b[r+i][c-i] for i in range(4)], player)
        return score

    def _valid_cols(self):
        return [c for c in range(self.COLS) if self._board[0][c] == 0]

    def _minimax(self, depth, alpha, beta, maximizing, player=2):
        import copy
        opp = 3 - player
        valid = self._valid_cols()
        if not valid: return 0, -1
        if self._check_win(player): return (10000+depth, -1)
        if self._check_win(opp):    return (-10000-depth, -1)
        if depth == 0: return self._static_eval(player), -1

        best_col = random.choice(valid)
        if maximizing:
            val = -99999
            for c in valid:
                b_bak = copy.deepcopy(self._board)
                r = self._drop(c, player)
                v, _ = self._minimax(depth-1, alpha, beta, False, player)
                self._board = b_bak
                if v > val: val = v; best_col = c
                alpha = max(alpha, val)
                if alpha >= beta: break
            return val, best_col
        else:
            val = 99999
            for c in valid:
                b_bak = copy.deepcopy(self._board)
                r = self._drop(c, opp)
                v, _ = self._minimax(depth-1, alpha, beta, True, player)
                self._board = b_bak
                if v < val: val = v; best_col = c
                beta = min(beta, val)
                if alpha >= beta: break
            return val, best_col

    def _ai_move(self):
        if not self._valid_cols(): return
        _, col = self._minimax(4, -99999, 99999, True)
        if col is None or col < 0: col = random.choice(self._valid_cols())
        self._drop(col, 2)
        wc = self._check_win(2)
        if wc:
            self._winner=2; self._win_cells=wc; self._phase="over"
            self._set_score(max(0, self._score - 10))
            self._end_game()
        elif self._board_full():
            self._phase="over"; self._end_game()
        else:
            self._phase="player"
        self.update()

    # ── interakcja myszy ──────────────────────────────────────────────────────
    def mouseMoveEvent(self, ev):
        if not self._running or self._phase != "player": return
        c = int(ev.position().x() // self.CELL)
        self._hover_col = c if 0 <= c < self.COLS else -1
        self.update()

    def mousePressEvent(self, ev):
        if not self._running or self._phase != "player": return
        if ev.button() != Qt.MouseButton.LeftButton: return
        c = int(ev.position().x() // self.CELL)
        if not (0 <= c < self.COLS): return
        if self._board[0][c] != 0: return   # pełna kolumna
        self._drop(c, 1)
        wc = self._check_win(1)
        if wc:
            self._winner=1; self._win_cells=wc; self._phase="over"
            self._set_score(self._score + 100)
            self._end_game()
        elif self._board_full():
            self._phase="over"; self._end_game()
        else:
            self._phase="ai"; self._ai_delay=0
        self.update()

    def _key(self, e):
        if not self._running or self._phase != "player": return
        k = e.key()
        if k in (Qt.Key.Key_Left, Qt.Key.Key_A):
            self._hover_col = max(0, (self._hover_col if self._hover_col>=0 else 3)-1)
        elif k in (Qt.Key.Key_Right, Qt.Key.Key_D):
            self._hover_col = min(self.COLS-1, (self._hover_col if self._hover_col>=0 else 3)+1)
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Space) and self._hover_col >= 0:
            # Symuluj kliknięcie
            from PyQt6.QtCore import QPointF
            class FakeEv:
                def position(self): return QPointF((self._hover_col+0.5)*self.CELL, 50)
                def button(self_): return Qt.MouseButton.LeftButton
            self.mousePressEvent(FakeEv())
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self.theme; C = self.CELL; W = self.width(); H = self.height()

        p.fillRect(self.rect(), QColor(th["bg"]))
        draw_grid_bg(p, W, H, C, "#0d0d28")

        if not self._running and not self._game_over:
            self._draw_overlay(p, "CONNECT FOUR",
                               "START  |  LPM / Strzałki+Spacja  |  vs AI")
            return

        BOARD_Y = 50
        player_colors = {1: th["red"], 2: th["ylw"]}

        # Podświetl kolumnę hover
        if self._hover_col >= 0 and self._phase == "player":
            hc = QColor(th["red"]); hc.setAlpha(20)
            p.fillRect(self._hover_col*C, BOARD_Y, C, self.ROWS*C, hc)
            # strzałka wskaźnik
            arrow_c = QColor(th["red"])
            p.setBrush(QBrush(arrow_c)); p.setPen(Qt.PenStyle.NoPen)
            ax = self._hover_col*C + C//2
            ay = BOARD_Y - 18
            path2 = QPainterPath()
            path2.moveTo(ax, ay+14); path2.lineTo(ax-10, ay); path2.lineTo(ax+10, ay)
            path2.closeSubpath(); p.drawPath(path2)

        # Ramka planszy
        board_g = QLinearGradient(0, BOARD_Y, 0, BOARD_Y+self.ROWS*C)
        board_g.setColorAt(0, QColor("#1a1a5a")); board_g.setColorAt(1, QColor("#0d0d3a"))
        p.fillRect(0, BOARD_Y, W, self.ROWS*C, QBrush(board_g))

        # Linie siatki
        p.setPen(QPen(QColor("#2a2a6a"), 1))
        for c in range(self.COLS+1): p.drawLine(c*C, BOARD_Y, c*C, BOARD_Y+self.ROWS*C)
        for r in range(self.ROWS+1): p.drawLine(0, BOARD_Y+r*C, W, BOARD_Y+r*C)

        # Żetony
        for r in range(self.ROWS):
            for c in range(self.COLS):
                cx = c*C + C//2; cy = BOARD_Y + r*C + C//2
                v = self._board[r][c]
                is_win = (r,c) in [(wc[0],wc[1]) for wc in self._win_cells]

                if v == 0:
                    # puste pole — ciemna dziura
                    p.setBrush(QBrush(QColor("#080818"))); p.setPen(Qt.PenStyle.NoPen)
                    p.drawEllipse(cx-C//2+6, cy-C//2+6, C-12, C-12)
                else:
                    col = player_colors.get(v, "#888")
                    # glow zwycięzcy
                    if is_win:
                        gc2 = QColor(col); gc2.setAlpha(80)
                        p.setBrush(QBrush(gc2)); p.setPen(Qt.PenStyle.NoPen)
                        p.drawEllipse(cx-C//2+2, cy-C//2+2, C-4, C-4)
                    # żeton z gradientem
                    cg = QRadialGradient(cx-C//8, cy-C//8, C//2)
                    cg.setColorAt(0, QColor(col).lighter(150))
                    cg.setColorAt(0.7, QColor(col))
                    cg.setColorAt(1, QColor(col).darker(130))
                    p.setBrush(QBrush(cg))
                    pen_c = QColor(col).lighter(180) if is_win else QColor(col).darker(80)
                    p.setPen(QPen(pen_c, 2 if is_win else 1))
                    p.drawEllipse(cx-C//2+6, cy-C//2+6, C-12, C-12)

        # HUD
        p.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        p.setPen(QColor(th["red"]))
        p.drawText(8, 32, "● TY")
        p.setPen(QColor(th["ylw"]))
        p.drawText(80, 32, "● AI")
        turn_text = "Twój ruch" if self._phase=="player" else "AI myśli..." if self._phase=="ai" else ""
        turn_c = th["red"] if self._phase=="player" else th["ylw"]
        p.setPen(QColor(turn_c))
        p.setFont(QFont("Courier New", 9))
        p.drawText(QRect(0, 4, W, 20), Qt.AlignmentFlag.AlignCenter, turn_text)
        p.setPen(QColor(th["acc"]))
        p.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        p.drawText(W-100, 32, f"WYNIK: {self._score}")

        draw_scanlines(p, W, H, 14)
        draw_vignette(p, W, H)
        if self._game_over:
            if self._winner == 1:
                msg = "WYGRAŁEŚ! 🎉"
            elif self._winner == 2:
                msg = "AI WYGRAŁO 🤖"
            else:
                msg = "REMIS!"
            self._draw_overlay(p, msg, tr("ov_result_restart").format(s=self._score))
        elif not self._running:
            self._draw_overlay(p, tr("ov_pause"), tr("ov_pause_hint"))


# ════════════════════════════════════════════════════════════════════════════
#  OPISY GER (dla Help)
# ════════════════════════════════════════════════════════════════════════════
GAME_HELP = {
    "snake":      ("🐍 Snake",
                   "Klasyczna gra węża. Steruj wężem, jedz jabłka i rośnij. "
                   "Unikaj ścian i własnego ogona. Im dłuższy wąż, tym trudniej!\n\n"
                   "Sterowanie: WASD lub Strzałki\nP = Pauza  |  R = Restart\n\n"
                   "Zbieraj złote power-upy (+5 pkt) które pojawiają się co 20 punktów. "
                   "Prędkość rośnie wraz z wynikiem — do poziomu 5."),
    "tetris":     ("🟦 Tetris",
                   "Układaj spadające klocki tworząc pełne rzędy. Każdy ukończony rząd "
                   "znika i zdobywasz punkty. Gra kończy się gdy klocki sięgną szczytu.\n\n"
                   "Sterowanie: Strzałki / WASD\nSpacja = Twardy upadek (drop)\nP = Pauza  |  R = Restart\n\n"
                   "Punkty: 1 rząd = 100 × poziom, 2 = 300 × poziom, 3 = 500 × poziom, 4 = 800 × poziom. "
                   "Poziom rośnie co 10 ukończonych rzędów."),
    "pong":       ("🏓 Pong vs AI",
                   "Klasyczny Pong — ty kontra sztuczna inteligencja. Odbijaj piłkę, "
                   "nie pozwól jej przejść za twoją paletkę. Pierwszy do 7 punktów wygrywa!\n\n"
                   "Sterowanie: W/S lub Strzałki\nP = Pauza  |  R = Restart\n\n"
                   "Wybierz poziom AI (Łatwy / Średni / Trudny) w panelu bocznym. "
                   "Piłka przyspiesza z każdym odbiciem."),
    "pong2p":     ("🏓 Pong 2 Graczy",
                   "Pong dla dwóch graczy na jednej klawiaturze!\n\n"
                   "Gracz 1 (lewy): W / S\nGracz 2 (prawy): ↑ / ↓\nP = Pauza  |  R = Restart\n\n"
                   "Pierwszy do 7 punktów wygrywa. Dobra zabawa w gronie znajomych!"),
    "mines":      ("💣 Saper",
                   "Odkryj wszystkie bezpieczne pola nie trafiając na miny. "
                   "Liczby pokazują ile min sąsiaduje z polem. Oznaczaj miny flagami!\n\n"
                   "Sterowanie: LPM = Odkryj  |  PPM = Flaga\nStrzałki + Spacja (tryb klawiaturowy)\n\n"
                   "Poziomy: Łatwy (9×9, 10 min) / Średni (16×16, 40 min) / Trudny (16×30, 99 min). "
                   "Pierwsze pole zawsze jest bezpieczne."),
    "breakout":   ("🧱 Breakout",
                   "Zbij wszystkie cegły odbijając piłkę paletką. Nie pozwól piłce "
                   "spaść poniżej ekranu — masz 3 życia. Kolejne poziomy mają "
                   "twardsze cegły!\n\n"
                   "Sterowanie: A/D lub Strzałki = ruch\nSpacja = Wystrzał piłki\nP = Pauza  |  R = Restart\n\n"
                   "Cegły z liczbą wymagają kilku trafień. Punkty rosną z poziomem."),
    "g2048":      ("🔢 2048",
                   "Łącz kafelki z tymi samymi liczbami przesuwając je w 4 kierunkach. "
                   "Przy połączeniu wartości się sumują. Celem jest zdobycie kafelka 2048!\n\n"
                   "Sterowanie: Strzałki lub WASD\nP = Pauza  |  R = Restart\n\n"
                   "Gra kończy się gdy nie ma możliwych ruchów. "
                   "Możesz kontynuować po osiągnięciu 2048!"),
    "space":      ("👾 Space Invaders",
                   "Klasyczna gra kosmiczna. Zniszcz wszystkich najeźdźców zanim "
                   "dotrą do Twojej linii obrony. Używaj tarcz jako osłony!\n\n"
                   "Sterowanie: A/D lub Strzałki = ruch\nSpacja = Strzał\nP = Pauza  |  R = Restart\n\n"
                   "Rzędy wyżej dają więcej punktów. Kosmici przyspieszają w kolejnych "
                   "poziomach. Tarcze można zniszczyć!"),
    "frogger":    ("🐸 Frogger",
                   "Przeprowadź żabę przez ruchliwe ulice i rzekę na drugi brzeg. "
                   "Omijaj samochody, skacz na kłody — nie wpadnij do wody!\n\n"
                   "Sterowanie: WASD lub Strzałki\nP = Pauza  |  R = Restart\n\n"
                   "Masz 3 życia. Za dotarcie na górę: 100 + 10×życia punktów. "
                   "Każde nowe pole w górę to dodatkowe 5 pkt."),
    "flappy":     ("🐦 Flappy Bird",
                   "Leć ptakiem przez szczeliny między rurami. Każde naciśnięcie "
                   "klawisza to skok — za mało skaczysz i spad niesz, za dużo — uderzasz w rurę!\n\n"
                   "Sterowanie: Spacja / W / ↑ = Skok\nP = Pauza  |  R = Restart\n\n"
                   "Prędkość rośnie z każdym przelecionym przęsłem (+0.05). "
                   "Rekord to ile rur uda ci się minąć."),
    "simon":      ("🔵 Simon Says",
                   "Zapamiętaj i powtarzaj rosnące sekwencje kolorów. "
                   "Każda runda dodaje jeden nowy kolor — czy dasz radę zapamiętać 20+ kolorów?\n\n"
                   "Sterowanie: Q/W/E/R lub Kliknięcie myszy\nP = Pauza  |  R = Restart\n\n"
                   "Kolory: Q=Zielony, W=Czerwony, E=Żółty, R=Niebieski. "
                   "Prędkość sekwencji rośnie z każdą rundą."),
    "asteroids":  ("☄️ Asteroids",
                   "Zniszcz wszystkie asteroidy unikając kolizji. Duże asteroidy "
                   "rozpadają się na mniejsze. Przy kolizji tracisz życie — masz 3!\n\n"
                   "Sterowanie: A/D = Obrót  |  W = Silnik\nSpacja = Strzał  |  R = Restart\n\n"
                   "Punkty: duża=20, średnia=50, mała=100. "
                   "Za ukończenie poziomu: +200 pkt. Statek miga gdy jest nietykalny."),
    "battleship": ("🚢 Statki",
                   "Klasyczna gra w statki — Ty kontra AI! Ustaw swoją flotę na lewej "
                   "planszy, potem strzelaj w prawą planszę AI. Zatop całą flotę przeciwnika!\n\n"
                   "Sterowanie: LPM = Postaw statek / Strzał\nPPM = Obróć statek (podczas ustawiania)\nR = Restart\n\n"
                   "Flota: 1×5, 1×4, 2×3, 1×2 pól. AI gra inteligentnie — "
                   "po trafieniu poluje na sąsiednie pola. Za trafienie: +10 pkt, za wygraną: +50 pkt."),
    "memory":     ("🃏 Memory",
                   "Znajdź wszystkie pary kart emoji. Odkrywaj po dwie karty — "
                   "jeśli pasują, zostają odkryte. Wygraj jak najmniejszą liczbą ruchów!\n\n"
                   "Sterowanie: LPM = Odkryj kartę\nR = Restart\n\n"
                   "Plansza: 6×4 = 24 karty = 12 par (12 różnych emoji × 2). "
                   "Punkty = max(10, 50 - liczba_ruchów) za każdą parę."),
    "checkers":   ("♟️ Warcaby",
                   "Klasyczne warcaby polskie — Ty (niebieski, dół) kontra AI (czerwony, góra). "
                   "Zbijaj pionki przeciwnika skacząc przez nie. Dojdź do końca planszy — "
                   "zostaniesz damą!\n\n"
                   "Sterowanie: LPM = Wybierz pionek / Wykonaj ruch\nEsc = Anuluj wybór\n\n"
                   "AI używa algorytmu minimax (głębokość 3). Bicia są wymuszone. "
                   "Dama może poruszać się w 4 kierunkach. Za zbicie: +10 pkt."),
    "typing":     ("⌨️ Typing Speed",
                   "Test prędkości pisania! Masz 60 sekund na przepisanie jak "
                   "największej liczby polskich słów. Spacja zatwierdza słowo.\n\n"
                   "Sterowanie: Pisz słowa z klawiatury\nSpacja = Zatwierdź słowo\nBackspace = Cofnij literę\nP = Pauza\n\n"
                   "Wynik mierzony w WPM (Words Per Minute). Timer startuje po "
                   "pierwszym naciśnięciu klawisza. Zielona litera = poprawna, czerwona = błąd."),
    "sokoban":    ("📦 Sokoban",
                   "Pchnij wszystkie skrzynie na oznaczone cele (żółte kółka). "
                   "Skrzynie można tylko pchać, nie ciągnąć — planuj ruchy z głową!\n\n"
                   "Sterowanie: WASD lub Strzałki\nP = Pauza  |  R = Restart\n\n"
                   "3 poziomy o rosnącej trudności. Punkty = max(100, 500 - 2×ruchy) "
                   "za ukończenie poziomu. Skrzynia na celu zmienia kolor na zielony."),
    "pacman":     ("👻 Pac-Man",
                   "Zjedz wszystkie kropki na planszy unikając duchów. "
                   "Power-pellety (duże świecące kule) czynią duchy niegroźnymi — "
                   "możesz je wtedy zjeść za 200 pkt!\n\n"
                   "Sterowanie: WASD lub Strzałki\nP = Pauza  |  R = Restart\n\n"
                   "Punkty: kropka=10, power-pellet=50, duch=200. "
                   "Masz 3 życia. Ukończenie planszy = +500 pkt i reset mapy. "
                   "Duchy stają się niebieskie gdy są zagrożone."),
    "blackjack":  ("🃏 Blackjack",
                   "Klasyczny Blackjack (21) — Ty kontra krupier AI. "
                   "Zbliż się do 21 punktów bez przekroczenia. "
                   "Figury = 10 pkt, As = 1 lub 11 pkt.\n\n"
                   "Sterowanie:\nH = Hit (dobierz kartę)\nS = Stand (zatrzymaj się)\n"
                   "D = Double Down (podwój zakład, 1 karta)\n"
                   "↑/↓ = Zmień zakład  |  Enter/Spacja = Deal\n\n"
                   "Zaczynasz z $1000. Blackjack (21 w 2 kartach) wypłaca 3:2. "
                   "Krupier dobiera do 17+. Gra kończy się przy bankructwie."),
    "connect4":   ("🔴 Connect Four",
                   "Wrzucaj żetony do kolumn — kto pierwszy ułoży 4 w rzędzie "
                   "(poziomo, pionowo lub ukośnie) wygrywa! Ty grasz czerwonym, "
                   "AI żółtym.\n\n"
                   "Sterowanie: LPM = Wrzuć żeton w kolumnę\n"
                   "Strzałki L/P = Wybierz kolumnę\nSpacja/Enter = Wrzuć\nP = Pauza\n\n"
                   "AI używa algorytmu minimax z alpha-beta (głębokość 4) — "
                   "będzie blokować Twoje zagrożenia i szukać własnych. "
                   "Za wygraną: +100 pkt. Remis = 0 pkt."),
}


# ════════════════════════════════════════════════════════════════════════════
#  GŁÓWNE OKNO APLIKACJI
# ════════════════════════════════════════════════════════════════════════════
GAMES = [
    ("snake",      "Snake",           SnakeWidget),
    ("tetris",     "Tetris",          TetrisWidget),
    ("pong",       "Pong vs AI",      PongWidget),
    ("pong2p",     "Pong 2P",         Pong2PWidget),
    ("mines",      "Minesweeper",     MineWidget),
    ("breakout",   "Breakout",        BreakoutWidget),
    ("g2048",      "2048",            Game2048Widget),
    ("space",      "Space Invaders",  SpaceInvadersWidget),
    ("frogger",    "Frogger",         FroggerWidget),
    ("flappy",     "Flappy Bird",     FlappyBirdWidget),
    ("simon",      "Simon Says",      SimonWidget),
    ("asteroids",  "Asteroids",       AsteroidsWidget),
    ("battleship", "Battleship",      BattleshipWidget),
    ("memory",     "Memory",          MemoryWidget),
    ("checkers",   "Checkers",        CheckersWidget),
    ("typing",     "Typing Speed",    TypingWidget),
    ("sokoban",    "Sokoban",         SokobanWidget),
    ("pacman",     "Pac-Man",         PacManWidget),
    ("blackjack",  "Blackjack",       BlackjackWidget),
    ("connect4",   "Connect Four",    ConnectFourWidget),
]

# Nazwy gier zależne od języka
_GAME_NAMES_PL = {
    "pong2p":     "Pong 2 Graczy",
    "mines":      "Saper",
    "battleship": "Statki",
    "checkers":   "Warcaby",
}

def get_game_name(gid: str, default: str) -> str:
    """Zwraca przetłumaczoną nazwę gry dla aktualnego języka."""
    if get_lang() == "pl" and gid in _GAME_NAMES_PL:
        return _GAME_NAMES_PL[gid]
    return default

ICONS = {
    "snake": "🐍", "tetris": "🟦", "pong": "🏓", "pong2p": "🏓",
    "mines": "💣", "breakout": "🧱", "g2048": "🔢", "space": "👾",
    "frogger": "🐸", "flappy": "🐦", "simon": "🔵", "asteroids": "☄️",
    "battleship": "🚢", "memory": "🃏", "checkers": "♟️",
    "typing": "⌨️", "sokoban": "📦",
    "pacman": "👻", "blackjack": "🃏", "connect4": "🔴",
}


# ════════════════════════════════════════════════════════════════════════════
#  MENU STARTOWE
# ════════════════════════════════════════════════════════════════════════════
class StartMenuBanner(QWidget):
    """Animowany banner z tytułem, gwiazdami, mgławicą i shooting stars."""
    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._tick  = 0
        # gwiazdy: (x, y, brightness, speed, size)
        self._stars = [(random.randint(0,1200), random.randint(0,400),
                        random.uniform(0.2, 1.0), random.uniform(0.015, 0.09),
                        random.choice([1,1,1,2,2,3]))
                       for _ in range(200)]
        # shooting stars: (x, y, vx, vy, life, max_life)
        self._shoots: list = []
        self._timer = QTimer(self); self._timer.timeout.connect(self._on_tick)
        self._timer.start(40)
        self.setMinimumHeight(240)

    def _on_tick(self):
        self._tick += 1
        # losowo generuj shooting stars
        if random.random() < 0.04:
            self._shoots.append([
                random.randint(0, 800), random.randint(0, 80),
                random.uniform(4, 9), random.uniform(1.5, 3.5),
                0, random.randint(18, 35)
            ])
        # aktualizuj
        for s in self._shoots:
            s[0] += s[2]; s[1] += s[3]; s[4] += 1
        self._shoots = [s for s in self._shoots if s[4] < s[5]]
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self._theme; W = self.width(); H = self.height()
        t = self._tick

        # ── głęboki kosmos gradient ───────────────────────────────────────
        g = QLinearGradient(0, 0, 0, H)
        g.setColorAt(0.0, QColor("#020208"))
        g.setColorAt(0.3, QColor("#060318"))
        g.setColorAt(0.7, QColor("#080420"))
        g.setColorAt(1.0, QColor("#0a0618"))
        p.fillRect(0, 0, W, H, QBrush(g))

        # ── mgławica (radial glow w tle) ──────────────────────────────────
        for cx_frac, cy_frac, r_frac, col, alpha in [
            (0.25, 0.4, 0.35, "#3020a0", 22),
            (0.75, 0.3, 0.3,  "#200860", 18),
            (0.5,  0.6, 0.45, "#180840", 30),
            (0.5,  0.38, 0.22, th['acc'], 14),
        ]:
            neb = QRadialGradient(W * cx_frac, H * cy_frac, max(W,H) * r_frac)
            nc = QColor(col); nc.setAlpha(alpha)
            neb.setColorAt(0.0, nc)
            neb.setColorAt(1.0, QColor(0,0,0,0))
            p.fillRect(0, 0, W, H, QBrush(neb))

        # ── perspektywiczna siatka ────────────────────────────────────────
        draw_perspective_grid(p, W, H, t, "#14123a")

        # ── gwiazdy ───────────────────────────────────────────────────────
        for sx, sy, brightness, speed, sz in self._stars:
            twinkle = (m.sin(t * speed + sx * 0.01) + 1) / 2
            pulse   = (m.cos(t * speed * 0.7 + sy * 0.01) + 1) / 2
            a = int(40 + 180 * brightness * twinkle)
            r_val = int(180 + 60 * pulse)
            g_val = int(180 + 60 * (1-pulse))
            col = QColor(r_val, g_val, 255, a)
            px = sx % W; py = sy % H
            if sz == 1:
                p.fillRect(px, py, 1, 1, col)
            elif sz == 2:
                p.fillRect(px, py, 2, 2, col)
                # cross flare dla jaśniejszych gwiazd
                if brightness > 0.7:
                    fc = QColor(r_val, g_val, 255, a // 3)
                    p.fillRect(px-2, py, 6, 1, fc)
                    p.fillRect(px, py-2, 1, 6, fc)
            else:
                p.fillRect(px-1, py-1, 4, 4, col)
                fc = QColor(255, 255, 255, a // 2)
                p.fillRect(px-3, py+1, 8, 1, fc)
                p.fillRect(px+1, py-3, 1, 8, fc)

        # ── shooting stars ────────────────────────────────────────────────
        for s in self._shoots:
            x, y, vx, vy, life, max_life = s
            progress = life / max_life
            tail_len = int(40 * (1 - progress * 0.5))
            for i in range(tail_len):
                frac = i / tail_len
                alpha = int(200 * (1 - frac) * (1 - progress))
                sc = QColor(220, 220, 255, alpha)
                tx = int(x - vx * frac * 3)
                ty = int(y - vy * frac * 3)
                p.fillRect(tx, ty, 2, 1, sc)

        # ── dolna mgła ────────────────────────────────────────────────────
        bottom_g = QLinearGradient(0, H-60, 0, H)
        bottom_g.setColorAt(0, QColor(0,0,0,0))
        bottom_g.setColorAt(1, QColor("#0a0618"))
        p.fillRect(0, H-60, W, 60, QBrush(bottom_g))

        # ── główny tytuł ──────────────────────────────────────────────────
        pulse  = m.sin(t * 0.05)
        pulse2 = m.sin(t * 0.035 + 1.2)
        title_y = H // 2 - 55

        # wielowarstwowy glow tytuł
        title = "Retro Game's"
        for layer, alpha, extra_sz in [(8, 8, 14), (5, 16, 9), (3, 28, 5), (1, 55, 2)]:
            gc = QColor(th['acc']); gc.setAlpha(alpha)
            p.setFont(QFont("Courier New", 58 + extra_sz, QFont.Weight.Bold))
            p.setPen(gc)
            p.drawText(QRect(-layer, title_y-layer, W+layer*2, 110),
                       Qt.AlignmentFlag.AlignCenter, title)

        # chromatic aberration na tytule
        ca_r = QColor(255, 80, 80, 22)
        p.setFont(QFont("Courier New", 58, QFont.Weight.Bold))
        p.setPen(ca_r)
        p.drawText(QRect(-3, title_y, W, 100), Qt.AlignmentFlag.AlignCenter, title)
        ca_b = QColor(80, 80, 255, 22)
        p.setPen(ca_b)
        p.drawText(QRect(3, title_y, W, 100), Qt.AlignmentFlag.AlignCenter, title)

        # główny tekst — biały neon
        p.setFont(QFont("Courier New", 58, QFont.Weight.Bold))
        p.setPen(QColor("#f2f2ff"))
        p.drawText(QRect(0, title_y, W, 100), Qt.AlignmentFlag.AlignCenter, title)

        # ── podtytuł z pulsowaniem ────────────────────────────────────────
        sub_a = int(140 + 100 * pulse2)
        sc = QColor(th['acc']); sc.setAlpha(sub_a)
        p.setFont(QFont("Courier New", 13))
        p.setPen(sc)
        p.drawText(QRect(0, title_y + 92, W, 32),
                   Qt.AlignmentFlag.AlignCenter,
                   f"▸  {APP_META['company']}  ◂")

        # ── pulsująca linia dekoracyjna z gradientem ──────────────────────
        line_a = int(100 + 120 * pulse)
        lw = int(W * 0.36 + W * 0.09 * pulse)
        lx = (W - lw) // 2
        line_g = QLinearGradient(lx, 0, lx + lw, 0)
        lc1 = QColor(th['acc']); lc1.setAlpha(0)
        lc2 = QColor(th['acc']); lc2.setAlpha(line_a)
        lc3 = QColor(th['lav']); lc3.setAlpha(line_a)
        line_g.setColorAt(0, lc1); line_g.setColorAt(0.4, lc2)
        line_g.setColorAt(0.6, lc3); line_g.setColorAt(1, lc1)
        p.setPen(QPen(QBrush(line_g), 2))
        p.drawLine(lx, title_y + 136, lx + lw, title_y + 136)

        # dodatkowa cieńsza linia
        lw2 = int(lw * 0.6)
        lx2 = (W - lw2) // 2
        line_g2 = QLinearGradient(lx2, 0, lx2 + lw2, 0)
        lc4 = QColor(th['mnt']); lc4.setAlpha(0)
        lc5 = QColor(th['mnt']); lc5.setAlpha(line_a // 2)
        line_g2.setColorAt(0, lc4); line_g2.setColorAt(0.5, lc5); line_g2.setColorAt(1, lc4)
        p.setPen(QPen(QBrush(line_g2), 1))
        p.drawLine(lx2, title_y + 140, lx2 + lw2, title_y + 140)

        # ── wersja + copyright ────────────────────────────────────────────
        p.setFont(QFont("Courier New", 8))
        p.setPen(QColor(th['dim']))
        p.drawText(QRect(0, H-24, W, 20),
                   Qt.AlignmentFlag.AlignCenter,
                   f"v{APP_META['version']}  ▪  {APP_META['copyright']}")

        draw_scanlines(p, W, H, 14)
        draw_vignette(p, W, H)


class StartMenuButton(QWidget):
    """Jeden przycisk menu — neonowy, z animacją hover."""
    clicked = pyqtSignal()

    def __init__(self, icon: str, label: str, sublabel: str, theme: dict,
                 accent: str = None, parent=None):
        super().__init__(parent)
        self._theme    = theme
        self._icon     = icon
        self._label    = label
        self._sublabel = sublabel
        self._accent   = accent or theme['acc']
        self._hovered  = False
        self._pressed  = False
        self._anim     = 0.0
        self._timer    = QTimer(self); self._timer.timeout.connect(self._step)
        self._timer.start(16)
        self.setFixedHeight(88)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _step(self):
        target = 1.0 if self._hovered else 0.0
        self._anim += (target - self._anim) * 0.18
        self.update()

    def enterEvent(self, e): self._hovered = True
    def leaveEvent(self, e): self._hovered = False
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._pressed = True; self.update()
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self._pressed:
            self._pressed = False; self.clicked.emit(); self.update()

    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        th = self._theme; W = self.width(); H = self.height()
        a = self._anim

        # ── drop shadow (intensywniejszy przy hover) ─────────────────────
        shadow_alpha = int(80 + 80 * a)
        draw_drop_shadow(p, 4, 3, W-8, H-6, 12, blur=int(6 + 10*a),
                         color=self._accent, alpha=int(30 * a))
        draw_drop_shadow(p, 4, 3, W-8, H-6, 12, blur=6,
                         color="#000000", alpha=shadow_alpha)

        # ── aero glass panel ──────────────────────────────────────────────
        glass_opacity = 0.06 + 0.06 * a
        if self._pressed:
            # ciemniejszy gdy wciśnięty
            p.setBrush(QBrush(QColor(self._accent).darker(160)))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(4, 3, W-8, H-6, 12, 12)
        else:
            draw_aero_glass(p, 4, 3, W-8, H-6, r=12,
                            base_color=self._accent,
                            opacity=glass_opacity,
                            border_color=self._accent,
                            border_alpha=int(50 + 180*a))

        # ── inner glow przy hover ─────────────────────────────────────────
        if a > 0.1:
            draw_inner_glow(p, 4, 3, W-8, H-6, 12, self._accent,
                            alpha=int(55 * a))

        # ── lewa kolorowa krawędź akcentu ─────────────────────────────────
        edge_h = int((H - 18) * (0.25 + 0.75 * a))
        edge_g = QLinearGradient(4, (H-edge_h)//2, 4, (H+edge_h)//2)
        eg1 = QColor(self._accent); eg2 = QColor(self._accent); eg2.setAlpha(80)
        edge_g.setColorAt(0, eg2); edge_g.setColorAt(0.5, eg1); edge_g.setColorAt(1, eg2)
        p.setBrush(QBrush(edge_g)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(4, (H-edge_h)//2, 4, edge_h, 2, 2)

        # ── ikona ─────────────────────────────────────────────────────────
        icon_x = 20
        p.setFont(QFont("Segoe UI Emoji", 32))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawText(QRect(icon_x, 0, 58, H), Qt.AlignmentFlag.AlignVCenter, self._icon)

        # ── label główny ──────────────────────────────────────────────────
        label_col = QColor(self._accent) if a > 0.2 else QColor(th['fg'])
        p.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        p.setPen(label_col)
        # glow pod labelem przy hover
        if a > 0.1:
            gc = QColor(self._accent); gc.setAlpha(int(40 * a))
            p.setPen(gc)
            p.drawText(QRect(92, 10, W-108, 36), Qt.AlignmentFlag.AlignVCenter, self._label)
            p.setPen(label_col)
        p.drawText(QRect(92, 10, W-108, 36), Qt.AlignmentFlag.AlignVCenter, self._label)

        # ── sublabel ──────────────────────────────────────────────────────
        p.setFont(QFont("Courier New", 9))
        p.setPen(QColor(th['dim']))
        p.drawText(QRect(92, 48, W-108, 28), Qt.AlignmentFlag.AlignVCenter, self._sublabel)

        # ── strzałka ──────────────────────────────────────────────────────
        if a > 0.05:
            ac2 = QColor(self._accent); ac2.setAlphaF(min(1.0, a * 1.5))
            p.setPen(ac2)
            p.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
            offset_x = int(4 * a)
            p.drawText(QRect(W - 34 + offset_x, 0, 26, H), Qt.AlignmentFlag.AlignVCenter, "▶")


class StartMenu(QWidget):
    """Pełnoekranowe menu startowe."""
    # Sygnały przejść
    open_games      = pyqtSignal()
    open_hiscore    = pyqtSignal()
    open_cartridge  = pyqtSignal()
    open_about      = pyqtSignal()
    open_help       = pyqtSignal()
    lang_changed_from_menu = pyqtSignal()

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._build()

    def _build(self):
        th = self._theme
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # banner z tytułem
        self._banner = StartMenuBanner(th)
        root.addWidget(self._banner)

        # obszar przycisków
        btn_area = QWidget()
        btn_area.setStyleSheet(f"background:{th['bg']};")
        bl = QVBoxLayout(btn_area)
        bl.setContentsMargins(0, 10, 0, 10); bl.setSpacing(8)

        # container na przyciski (wyśrodkowany)
        btn_col = QWidget(); btn_col.setMaximumWidth(520)
        btn_col.setStyleSheet("background:transparent;")
        bcl = QVBoxLayout(btn_col)
        bcl.setContentsMargins(0, 0, 0, 0); bcl.setSpacing(7)

        accent_colors = [th['acc'], th['grn'], th['mnt'], th['ylw'], "#f97316"]
        buttons_def = [
            ("🎮", tr("menu_games"),
             tr("menu_games_sub").format(n=len(GAMES)),
             self.open_games, accent_colors[0]),
            ("🏆", tr("menu_hiscore"),
             tr("menu_hiscore_sub"),
             self.open_hiscore, accent_colors[1]),
            ("🎮", tr("menu_cartridge"),
             tr("menu_cartridge_sub").format(n=len(PLUGINS)),
             self.open_cartridge, accent_colors[4]),
            ("ℹ️",  tr("menu_about"),
             tr("menu_about_sub").format(company=APP_META['company']),
             self.open_about, accent_colors[2]),
            ("❓", tr("menu_help"),
             tr("menu_help_sub"),
             self.open_help, accent_colors[3]),
        ]
        for icon, label, sublabel, signal, accent in buttons_def:
            btn = StartMenuButton(icon, label, sublabel, th, accent)
            btn.clicked.connect(signal)
            bcl.addWidget(btn)

        hl = QHBoxLayout(); hl.addStretch()
        hl.addWidget(btn_col, stretch=1)
        hl.addStretch()
        bl.addLayout(hl)
        root.addWidget(btn_area, stretch=1)

        # stopka
        foot = QWidget(); foot.setFixedHeight(38)
        foot.setStyleSheet(f"background:{th['card']};border-top:1px solid {th['brd']};")
        fl = QHBoxLayout(foot); fl.setContentsMargins(16, 0, 16, 0); fl.setSpacing(12)

        foot_lbl = QLabel(f"© 2026 {APP_META['author']}  ▪  {APP_META['company']}  ▪  {APP_META['email']}")
        foot_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';font-size:8pt;")

        # ── Przełącznik języka — wyraźny przycisk w stopce ────────────────
        lang_btn = QPushButton(f"🌐  {tr('lang_switch')}")
        lang_btn.setToolTip(tr("lang_tooltip"))
        lang_btn.setFixedSize(90, 28)
        lang_btn.setStyleSheet(
            f"QPushButton{{background:{th['card2']};color:{th['grn']};"
            f"border:2px solid {th['grn']};padding:2px 8px;"
            f"border-radius:7px;font-family:'Courier New';font-size:9pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:{th['grn']};color:{th['bg']};}}"
            f"QPushButton:pressed{{background:{th['card']};}}"
        )
        def _menu_toggle_lang():
            new_lang = "pl" if get_lang() == "en" else "en"
            set_lang(new_lang)
            lang_btn.setText(f"🌐  {tr('lang_switch')}")
            lang_btn.setToolTip(tr("lang_tooltip"))
            self.lang_changed_from_menu.emit()
        lang_btn.clicked.connect(_menu_toggle_lang)

        fl.addWidget(lang_btn)
        fl.addStretch(); fl.addWidget(foot_lbl); fl.addStretch()
        root.addWidget(foot)


# ════════════════════════════════════════════════════════════════════════════
#  HI-SCORE WINDOW (pełny ekran)
# ════════════════════════════════════════════════════════════════════════════
class HiScoreWindow(QWidget):
    back = pyqtSignal()

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._all_rows: dict = {}   # tab_key -> list of (row_widget, gid, loader)
        self._build()

    def showEvent(self, e):
        super().showEvent(e)
        self._refresh()

    def _refresh(self):
        for tab_key, row_list in self._all_rows.items():
            for row_w, gid, loader in row_list:
                d     = loader()
                best  = hs_get_best(d, gid)
                lbl   = row_w.findChild(QLabel, "score_lbl")
                if lbl:
                    lbl.setText(f"★ {best}" if best > 0 else "—")

    def _build(self):
        th = self._theme
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # header
        hdr = QWidget(); hdr.setFixedHeight(70)
        hdr.setStyleSheet(f"background:{th['card']};border-bottom:1px solid {th['acc']};")
        hl = QHBoxLayout(hdr); hl.setContentsMargins(24, 0, 24, 0)
        back_btn = QPushButton(tr("btn_back"))
        back_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{th['acc']};"
            f"border:1px solid {th['acc']};padding:6px 16px;"
            f"border-radius:7px;font-family:'Courier New';font-size:10pt;}}"
            f"QPushButton:hover{{background:{th['acc']};color:{th['bg']};}}"
        )
        back_btn.clicked.connect(self.back)
        title_lbl = QLabel(tr("hdr_hiscore"))
        title_lbl.setStyleSheet(
            f"color:{th['ylw']};font-family:'Courier New';"
            f"font-size:16pt;font-weight:bold;background:transparent;"
        )
        hl.addWidget(back_btn); hl.addStretch()
        hl.addWidget(title_lbl); hl.addStretch()
        root.addWidget(hdr)

        # zakładki
        tabs = QTabWidget()
        tab_ss = (
            f"QTabWidget::pane{{border:none;background:{th['bg']};}}"
            f"QTabBar::tab{{background:{th['card2']};color:{th['dim']};"
            f"padding:10px 16px;font-family:'Courier New';font-size:9pt;"
            f"border:1px solid {th['brd']};border-bottom:none;"
            f"border-top-left-radius:6px;border-top-right-radius:6px;margin-right:2px;}}"
            f"QTabBar::tab:selected{{background:{th['card']};color:{th['acc']};"
            f"border-color:{th['acc']};}}"
            f"QTabBar::tab:hover{{color:{th['fg']};}}"
        )
        tabs.setStyleSheet(tab_ss)

        # zakładka bazowych gier
        base_tab = self._build_score_tab("base", GAMES, ICONS, load_hs, th, th['acc'])
        tabs.addTab(base_tab, tr("hs_tab_base"))

        # zakładki pluginów
        for meta in PLUGINS:
            pid   = meta["id"]
            games = PLUGIN_GAME_LISTS.get(pid, [])
            icons = PLUGIN_ICON_MAPS.get(pid, {})
            acc   = meta.get("color", th["acc"])
            loader = lambda p=pid: load_plugin_hs(p)
            ptab  = self._build_score_tab(pid, games, icons, loader, th, acc)
            tabs.addTab(ptab, f"{meta.get('icon','🎮')}  {meta['name']}")

        root.addWidget(tabs, stretch=1)

        # stopka reset (resetuje aktywną zakładkę)
        foot = QWidget(); foot.setFixedHeight(50)
        foot.setStyleSheet(f"background:{th['card']};border-top:1px solid {th['brd']};")
        fl = QHBoxLayout(foot); fl.setContentsMargins(20, 0, 20, 0)
        reset_btn = QPushButton(tr("btn_reset_scores"))
        reset_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{th['red']};"
            f"border:1px solid {th['red']};padding:6px 16px;"
            f"border-radius:7px;font-family:'Courier New';font-size:9pt;}}"
            f"QPushButton:hover{{background:{th['red']};color:{th['bg']};}}"
        )
        self._tabs_ref = tabs
        def _reset():
            idx = self._tabs_ref.currentIndex()
            if idx == 0:
                save_hs({}); self._refresh()
            else:
                pid2 = PLUGINS[idx-1]["id"]
                save_plugin_hs(pid2, {}); self._refresh()
        reset_btn.clicked.connect(_reset)
        fl.addStretch(); fl.addWidget(reset_btn); fl.addStretch()
        root.addWidget(foot)

    def _build_score_tab(self, tab_key, games, icons, loader, th, acc):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            f"QScrollArea{{border:none;background:{th['bg']};}}"
            f"QScrollBar:vertical{{background:{th['card2']};width:8px;border-radius:4px;}}"
            f"QScrollBar::handle:vertical{{background:{acc};border-radius:4px;}}"
        )
        inner = QWidget(); inner.setStyleSheet(f"background:{th['bg']};")
        il = QVBoxLayout(inner); il.setContentsMargins(24, 16, 24, 16); il.setSpacing(10)

        rows = []
        hs_data = loader()
        medals = ["🥇","🥈","🥉","4.","5.","6.","7.","8.","9.","10."]

        for gi, (gid, gname, _) in enumerate(games):
            icon     = icons.get(gid, "🎮")
            entries  = hs_data.get(gid, [])
            best_sc  = hs_get_best(hs_data, gid)

            # nagłówek gry — klikalny (rozwijalny)
            hdr_card = QWidget()
            alt_bg   = th['card2'] if gi % 2 == 0 else th['card']
            hdr_card.setStyleSheet(
                f"background:{alt_bg};border:1px solid {th['brd']};"
                f"border-radius:10px;"
            )
            hdr_layout = QVBoxLayout(hdr_card)
            hdr_layout.setContentsMargins(14, 10, 14, 10); hdr_layout.setSpacing(6)

            # górny wiersz: ikona + nazwa + rekord
            top_row = QHBoxLayout(); top_row.setSpacing(8)
            ic_lbl = QLabel(icon); ic_lbl.setFixedWidth(36)
            ic_lbl.setStyleSheet("background:transparent;font-size:20pt;")
            nm_lbl = QLabel(get_game_name(gid, gname))
            nm_lbl.setStyleSheet(f"color:{th['fg']};font-family:'Courier New';"
                                 f"font-size:11pt;font-weight:bold;background:transparent;")
            cnt_lbl = QLabel(tr("hs_players").format(n=len(entries)))
            cnt_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                                  f"font-size:8pt;background:transparent;")
            best_lbl = QLabel(f"★ {best_sc}" if best_sc > 0 else "—")
            best_col = acc if best_sc > 0 else th['dim']
            best_lbl.setStyleSheet(f"color:{best_col};font-family:'Courier New';"
                                   f"font-size:12pt;font-weight:bold;background:transparent;")
            best_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            best_lbl.setObjectName("score_lbl")  # for _refresh()
            top_row.addWidget(ic_lbl); top_row.addWidget(nm_lbl, stretch=1)
            top_row.addWidget(cnt_lbl); top_row.addWidget(best_lbl)
            hdr_layout.addLayout(top_row)

            # ranking (max 10 wierszy)
            if entries:
                rank_widget = QWidget()
                rank_widget.setStyleSheet("background:transparent;")
                rv = QVBoxLayout(rank_widget)
                rv.setContentsMargins(0, 4, 0, 0); rv.setSpacing(2)
                for ri, entry in enumerate(entries[:10]):
                    rrow = QWidget()
                    rrow_bg = QColor(th['bg']); rrow_bg.setAlpha(80)
                    rrow.setStyleSheet(
                        f"background:rgba({rrow_bg.red()},{rrow_bg.green()},{rrow_bg.blue()},80);"
                        f"border-radius:4px;"
                    )
                    rl2 = QHBoxLayout(rrow); rl2.setContentsMargins(8, 3, 8, 3); rl2.setSpacing(6)

                    medal_s = medals[ri] if ri < len(medals) else f"{ri+1}."
                    med_lbl = QLabel(medal_s); med_lbl.setFixedWidth(28)
                    med_col = th['ylw'] if ri == 0 else (th['dim'] if ri > 2 else th['fg'])
                    med_lbl.setStyleSheet(f"color:{med_col};font-family:'Courier New';"
                                         f"font-size:9pt;background:transparent;")

                    pname = entry.get("name","---"); pdate = entry.get("date","")
                    pscore = entry.get("score", 0)
                    pn_lbl = QLabel(pname)
                    pn_col = th['ylw'] if ri == 0 else th['fg']
                    pn_lbl.setStyleSheet(f"color:{pn_col};font-family:'Courier New';"
                                        f"font-size:10pt;font-weight:bold;background:transparent;")
                    pd_lbl = QLabel(pdate)
                    pd_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                                        f"font-size:7pt;background:transparent;")
                    pd_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    ps_lbl = QLabel(str(pscore))
                    ps_col = th['grn'] if ri == 0 else (th['acc'] if ri < 3 else th['dim'])
                    ps_lbl.setStyleSheet(f"color:{ps_col};font-family:'Courier New';"
                                        f"font-size:10pt;font-weight:bold;background:transparent;")
                    ps_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

                    rl2.addWidget(med_lbl)
                    rl2.addWidget(pn_lbl, stretch=1)
                    rl2.addWidget(pd_lbl)
                    rl2.addWidget(ps_lbl)
                    rv.addWidget(rrow)
                hdr_layout.addWidget(rank_widget)
            else:
                empty_lbl = QLabel(tr("hs_no_records"))
                empty_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                                        f"font-size:9pt;font-style:italic;background:transparent;")
                hdr_layout.addWidget(empty_lbl)

            il.addWidget(hdr_card)
            rows.append((hdr_card, gid, loader))

        il.addStretch()
        scroll.setWidget(inner)
        self._all_rows[tab_key] = rows
        return scroll


# ════════════════════════════════════════════════════════════════════════════
#  HELP WINDOW — zakładki z opisami gier
# ════════════════════════════════════════════════════════════════════════════
class HelpWindow(QWidget):
    back = pyqtSignal()

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._build()

    def _build(self):
        th = self._theme
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # header
        hdr = QWidget(); hdr.setFixedHeight(70)
        hdr.setStyleSheet(f"background:{th['card']};border-bottom:1px solid {th['acc']};")
        hl = QHBoxLayout(hdr); hl.setContentsMargins(24, 0, 24, 0)
        back_btn = QPushButton(tr("btn_back"))
        back_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{th['acc']};"
            f"border:1px solid {th['acc']};padding:6px 16px;"
            f"border-radius:7px;font-family:'Courier New';font-size:10pt;}}"
            f"QPushButton:hover{{background:{th['acc']};color:{th['bg']};}}"
        )
        back_btn.clicked.connect(self.back)
        title_lbl = QLabel(tr("hdr_help"))
        title_lbl.setStyleSheet(
            f"color:{th['ylw']};font-family:'Courier New';"
            f"font-size:16pt;font-weight:bold;background:transparent;"
        )
        hl.addWidget(back_btn); hl.addStretch()
        hl.addWidget(title_lbl); hl.addStretch()
        root.addWidget(hdr)

        # zakładki
        tabs = QTabWidget()
        tabs.setStyleSheet(
            f"QTabWidget::pane{{border:none;background:{th['bg']};}}"
            f"QTabBar::tab{{background:{th['card2']};color:{th['dim']};"
            f"padding:10px 14px;font-family:'Courier New';font-size:9pt;"
            f"border:1px solid {th['brd']};border-bottom:none;"
            f"border-top-left-radius:6px;border-top-right-radius:6px;margin-right:2px;}}"
            f"QTabBar::tab:selected{{background:{th['card']};color:{th['acc']};"
            f"border-color:{th['acc']};}}"
            f"QTabBar::tab:hover{{color:{th['fg']};}}"
        )

        # ── zakładka 0: O programie ──────────────────────────────────────────
        prog_tab = self._make_scroll_tab(th, self._program_text(th))
        tabs.addTab(prog_tab, tr("help_tab_program"))

        # ── zakładki gier ────────────────────────────────────────────────────
        for gid, name, _ in GAMES:
            if gid not in GAME_HELP: continue
            icon = ICONS.get(gid, "🎮")
            game_title, game_desc = GAME_HELP[gid]
            tab = self._make_game_tab(th, game_title, game_desc)
            tabs.addTab(tab, f"{icon} {get_game_name(gid, name)}")

        root.addWidget(tabs, stretch=1)

    def _program_text(self, th):
        lines = [
            (tr("help_prog_title"), th['acc'], 14, True),
            ("", th['dim'], 9, False),
            (tr("help_prog_desc"), th['fg'], 11, False),
            (tr("help_prog_pyqt"), th['fg'], 11, False),
            ("", th['dim'], 9, False),
            ("──────────────────────────────────────────────────", th['brd'], 9, False),
            (tr("help_sysreq"), th['ylw'], 11, True),
            ("  Python 3.9+", th['fg'], 10, False),
            ("  PyQt6 >= 6.4", th['fg'], 10, False),
            ("  pip install PyQt6", th['mnt'], 10, False),
            ("", th['dim'], 9, False),
            ("──────────────────────────────────────────────────", th['brd'], 9, False),
            (tr("help_controls_gen"), th['ylw'], 11, True),
            (tr("help_ctrl_p"), th['fg'], 10, False),
            (tr("help_ctrl_r"), th['fg'], 10, False),
            (tr("help_ctrl_esc"), th['fg'], 10, False),
            ("", th['dim'], 9, False),
            ("──────────────────────────────────────────────────", th['brd'], 9, False),
            (tr("help_scoring"), th['ylw'], 11, True),
            (tr("help_scoring1"), th['fg'], 10, False),
            (tr("help_scoring2"), th['fg'], 10, False),
            (tr("help_scoring3"), th['mnt'], 10, False),
            ("", th['dim'], 9, False),
            ("──────────────────────────────────────────────────", th['brd'], 9, False),
            (tr("help_navigation"), th['ylw'], 11, True),
            (tr("help_nav1"), th['fg'], 10, False),
            (tr("help_nav2"), th['fg'], 10, False),
            (tr("help_nav3"), th['fg'], 10, False),
            (tr("help_nav4"), th['fg'], 10, False),
            (tr("help_nav5"), th['fg'], 10, False),
        ]
        return lines

    def _make_scroll_tab(self, th, lines):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            f"QScrollArea{{border:none;background:{th['bg']};}}"
            f"QScrollBar:vertical{{background:{th['card2']};width:8px;border-radius:4px;}}"
            f"QScrollBar::handle:vertical{{background:{th['acc']};border-radius:4px;}}"
        )
        inner = QWidget(); inner.setStyleSheet(f"background:{th['bg']};")
        il = QVBoxLayout(inner); il.setContentsMargins(30, 20, 30, 20); il.setSpacing(4)

        for text, color, size, bold in lines:
            if not text:
                il.addSpacing(6); continue
            lbl = QLabel(text)
            w = "bold" if bold else "normal"
            lbl.setStyleSheet(
                f"color:{color};font-family:'Courier New';"
                f"font-size:{size}pt;font-weight:{w};background:transparent;"
            )
            lbl.setWordWrap(True)
            il.addWidget(lbl)

        il.addStretch()
        scroll.setWidget(inner)
        return scroll

    def _make_game_tab(self, th, title: str, desc: str):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            f"QScrollArea{{border:none;background:{th['bg']};}}"
            f"QScrollBar:vertical{{background:{th['card2']};width:8px;border-radius:4px;}}"
            f"QScrollBar::handle:vertical{{background:{th['acc']};border-radius:4px;}}"
        )
        inner = QWidget(); inner.setStyleSheet(f"background:{th['bg']};")
        il = QVBoxLayout(inner); il.setContentsMargins(30, 24, 30, 24); il.setSpacing(10)

        # tytuł gry
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet(
            f"color:{th['acc']};font-family:'Courier New';"
            f"font-size:15pt;font-weight:bold;background:transparent;"
        )
        il.addWidget(t_lbl)

        # separator
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{th['acc']};max-height:1px;")
        il.addWidget(sep)
        il.addSpacing(4)

        # opis — każda linia osobno (obsługa \n)
        for para in desc.split("\n"):
            if not para.strip():
                il.addSpacing(6); continue
            lbl = QLabel(para)
            # linie sterowania — w innym kolorze
            is_ctrl = any(k in para for k in ["Sterowanie:", "Sterowanie", "=", "◀", "▶"])
            col = th['mnt'] if ":" in para and len(para) < 60 else th['fg']
            lbl.setStyleSheet(
                f"color:{col};font-family:'Courier New';"
                f"font-size:10pt;background:transparent;"
            )
            lbl.setWordWrap(True)
            il.addWidget(lbl)

        il.addStretch()
        scroll.setWidget(inner)
        return scroll



# ════════════════════════════════════════════════════════════════════════════
#  CARTRIDGE WINDOW — przeglądarka pluginów
# ════════════════════════════════════════════════════════════════════════════
class CartridgeWindow(QWidget):
    """Ekran przeglądania i uruchamiania pluginów (kaset z grami)."""
    back         = pyqtSignal()
    launch_game  = pyqtSignal(str, int)   # plugin_id, game_index

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._build()

    def _build(self):
        th = self._theme
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # header
        hdr = QWidget(); hdr.setFixedHeight(70)
        hdr.setStyleSheet(f"background:{th['card']};border-bottom:1px solid #f97316;")
        hl = QHBoxLayout(hdr); hl.setContentsMargins(24, 0, 24, 0)
        back_btn = QPushButton(tr("btn_back"))
        back_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:#f97316;"
            f"border:1px solid #f97316;padding:6px 16px;"
            f"border-radius:7px;font-family:'Courier New';font-size:10pt;}}"
            f"QPushButton:hover{{background:#f97316;color:{th['bg']};}}"
        )
        back_btn.clicked.connect(self.back)
        title_lbl = QLabel(tr("hdr_cartridge"))
        title_lbl.setStyleSheet(
            f"color:#f97316;font-family:'Courier New';"
            f"font-size:16pt;font-weight:bold;background:transparent;"
        )
        sub_lbl = QLabel(tr("cart_loaded").format(n=len(PLUGINS)))
        sub_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                              f"font-size:9pt;background:transparent;")
        hl.addWidget(back_btn); hl.addStretch()
        hl.addWidget(title_lbl); hl.addWidget(sub_lbl); hl.addStretch()
        root.addWidget(hdr)

        # brak pluginów
        if not PLUGINS:
            empty = QLabel(tr("cart_no_plugins"))
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                                f"font-size:12pt;background:{th['bg']};")
            root.addWidget(empty, stretch=1)
            return

        # zakładki pluginów
        tabs = QTabWidget()
        tabs.setStyleSheet(
            f"QTabWidget::pane{{border:none;background:{th['bg']};}}"
            f"QTabBar::tab{{background:{th['card2']};color:{th['dim']};"
            f"padding:10px 18px;font-family:'Courier New';font-size:10pt;"
            f"border:1px solid {th['brd']};border-bottom:none;"
            f"border-top-left-radius:6px;border-top-right-radius:6px;margin-right:2px;}}"
            f"QTabBar::tab:selected{{background:{th['card']};color:#f97316;"
            f"border-color:#f97316;}}"
            f"QTabBar::tab:hover{{color:{th['fg']};}}"
        )

        for meta in PLUGINS:
            pid   = meta["id"]
            games = PLUGIN_GAME_LISTS.get(pid, [])
            icons = PLUGIN_ICON_MAPS.get(pid, {})
            tab   = self._build_plugin_tab(meta, games, icons, th)
            tabs.addTab(tab, f"{meta.get('icon','🎮')} {meta['name']}")

        root.addWidget(tabs, stretch=1)

    def _build_plugin_tab(self, meta, games, icons, th):
        pid = meta["id"]
        acc = meta.get("color", th["acc"])

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            f"QScrollArea{{border:none;background:{th['bg']};}}"
            f"QScrollBar:vertical{{background:{th['card2']};width:8px;border-radius:4px;}}"
            f"QScrollBar::handle:vertical{{background:{acc};border-radius:4px;}}"
        )
        inner = QWidget(); inner.setStyleSheet(f"background:{th['bg']};")
        il = QVBoxLayout(inner); il.setContentsMargins(24, 16, 24, 16); il.setSpacing(12)

        # nagłówek pluginu — karta info
        info_card = QWidget()
        info_card.setStyleSheet(
            f"background:{th['card']};border:2px solid {acc};"
            f"border-radius:12px;"
        )
        ic_lay = QHBoxLayout(info_card); ic_lay.setContentsMargins(20, 16, 20, 16)

        icon_lbl = QLabel(meta.get("icon","🎮"))
        icon_lbl.setStyleSheet("font-size:40pt;background:transparent;")
        ic_lay.addWidget(icon_lbl)

        desc_lay = QVBoxLayout(); ic_lay.addLayout(desc_lay, stretch=1)
        name_lbl = QLabel(meta["name"] + f"  v{meta.get('version','?')}")
        name_lbl.setStyleSheet(f"color:{acc};font-family:'Courier New';"
                               f"font-size:14pt;font-weight:bold;background:transparent;")
        auth_lbl = QLabel(f"autor: {meta.get('author','?')}")
        auth_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                               f"font-size:9pt;background:transparent;")
        desc_txt = QLabel(meta.get("description",""))
        desc_txt.setWordWrap(True)
        desc_txt.setStyleSheet(f"color:{th['fg']};font-family:'Courier New';"
                               f"font-size:10pt;background:transparent;")
        desc_lay.addWidget(name_lbl); desc_lay.addWidget(auth_lbl); desc_lay.addWidget(desc_txt)

        game_count_lbl = QLabel(f"{len(games)} gier")
        game_count_lbl.setStyleSheet(f"color:{acc};font-family:'Courier New';"
                                     f"font-size:18pt;font-weight:bold;background:transparent;")
        game_count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        ic_lay.addWidget(game_count_lbl)
        il.addWidget(info_card)

        # separator
        sep = QWidget(); sep.setFixedHeight(2)
        sep.setStyleSheet(f"background:{acc};border-radius:1px;")
        il.addWidget(sep)

        # lista gier
        hs = load_plugin_hs(pid)
        for idx, (gid, gname, _) in enumerate(games):
            icon  = icons.get(gid, "🎮")
            score = hs.get(gid, 0)
            card  = self._build_game_card(pid, idx, gid, gname, icon, score, acc, th)
            il.addWidget(card)

        il.addStretch()
        scroll.setWidget(inner)
        return scroll

    def _build_game_card(self, pid, idx, gid, gname, icon, score, acc, th):
        card = QWidget()
        card.setStyleSheet(
            f"QWidget{{background:{th['card2']};border:1px solid {th['brd']};"
            f"border-radius:10px;}}"
            f"QWidget:hover{{border-color:{acc};}}"
        )
        cl = QHBoxLayout(card); cl.setContentsMargins(16, 12, 16, 12)

        # ikona
        ic = QLabel(icon); ic.setFixedWidth(48)
        ic.setStyleSheet("font-size:26pt;background:transparent;")
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(ic)

        # nazwa + info
        nl = QVBoxLayout(); cl.addLayout(nl, stretch=1)
        n_lbl = QLabel(gname)
        n_lbl.setStyleSheet(f"color:{th['fg']};font-family:'Courier New';"
                            f"font-size:12pt;font-weight:bold;background:transparent;")
        id_lbl = QLabel(f"ID: {gid}")
        id_lbl.setStyleSheet(f"color:{th['dim']};font-family:'Courier New';"
                             f"font-size:8pt;background:transparent;")
        nl.addWidget(n_lbl); nl.addWidget(id_lbl)

        # hi-score
        sc_lbl = QLabel(f"{'★ ' if score > 0 else ''}{score:>8}")
        sc_col = th['grn'] if score > 0 else th['dim']
        sc_lbl.setStyleSheet(f"color:{sc_col};font-family:'Courier New';"
                             f"font-size:13pt;font-weight:bold;background:transparent;")
        sc_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        cl.addWidget(sc_lbl)

        # przycisk GRAJ
        play_btn = QPushButton(tr("cart_play"))
        play_btn.setFixedWidth(100)
        play_btn.setStyleSheet(
            f"QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {acc},stop:1 #ea580c);"
            f"color:#ffffff;border:none;padding:8px 4px;"
            f"border-radius:7px;font-family:'Courier New';font-size:9pt;font-weight:bold;}}"
            f"QPushButton:hover{{background:#ea580c;}}"
            f"QPushButton:pressed{{background:#c2410c;}}"
        )
        play_btn.clicked.connect(lambda _, p=pid, i=idx: self.launch_game.emit(p, i))
        cl.addWidget(play_btn)

        return card


# ════════════════════════════════════════════════════════════════════════════
#  GŁÓWNE OKNO APLIKACJI
# ════════════════════════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    # Indeksy w głównym QStackedWidget
    PAGE_MENU       = 0
    PAGE_GAME       = 1
    PAGE_HISCORE    = 2
    PAGE_HELP       = 3
    PAGE_CARTRIDGE  = 4
    PAGE_PLUGIN_GAME = 5

    def __init__(self):
        super().__init__()
        self.theme = THEME
        self.setWindowTitle(
            f"◈  {APP_META['name']}  v{APP_META['version']}"
            f"  —  {APP_META['company']}"
        )
        self.setStyleSheet(
            f"background:{THEME['bg']}; color:{THEME['fg']};"
            f"font-family:'Courier New';"
        )
        self._current_game_idx = 0
        self._containers: list = []
        self._cur_plug_cont = None
        self._build_ui()

    # ────────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        th = self.theme
        central = QWidget(); self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # Główny stack stron
        self._pages = QStackedWidget()
        self._pages.setStyleSheet(f"background:{th['bg']};")
        root.addWidget(self._pages)

        # ── STRONA 0: Menu startowe ──────────────────────────────────────────
        self._menu = StartMenu(th)
        self._menu.open_games.connect(self._show_game_picker)
        self._menu.open_hiscore.connect(lambda: self._pages.setCurrentIndex(self.PAGE_HISCORE))
        self._menu.open_cartridge.connect(lambda: self._pages.setCurrentIndex(self.PAGE_CARTRIDGE))
        self._menu.open_about.connect(self._show_about_dialog)
        self._menu.open_help.connect(lambda: self._pages.setCurrentIndex(self.PAGE_HELP))
        self._menu.lang_changed_from_menu.connect(self._on_lang_changed)
        self._pages.addWidget(self._menu)          # index 0

        # ── STRONA 1: Obszar gier (header + games stack) ─────────────────────
        game_page = QWidget(); game_page.setStyleSheet(f"background:{th['bg']};")
        gp_layout = QVBoxLayout(game_page)
        gp_layout.setContentsMargins(0, 0, 0, 0); gp_layout.setSpacing(0)

        # neonowy header w grze
        self._hdr = NeonHeader(th)
        self._hdr.pick_clicked.connect(self._open_picker)
        self._hdr.hs_clicked.connect(lambda: self._nav_to(self.PAGE_HISCORE))
        self._hdr.about_clicked.connect(self._show_about_dialog)
        self._hdr.lang_changed.connect(self._on_lang_changed)
        gp_layout.addWidget(self._hdr)

        # przycisk "Menu" w headerze (wróć do Start Menu)
        self._menu_btn = QPushButton("◈ Menu", self._hdr)
        self._menu_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{th['dim']};"
            f"border:1px solid {th['brd']};padding:4px 10px;"
            f"border-radius:6px;font-family:'Courier New';font-size:8pt;}}"
            f"QPushButton:hover{{color:{th['fg']};border-color:{th['fg']};}}"
        )
        self._menu_btn.move(4, 7); self._menu_btn.resize(78, 28)
        self._menu_btn.clicked.connect(self._go_to_menu)
        self._menu_btn.raise_()

        # stack gier
        self._game_stack = QStackedWidget()
        self._game_stack.setStyleSheet(f"background:{th['bg']};")

        for gid, name, cls in GAMES:
            game_w = cls(th)
            container = GameContainer(game_w, th)
            container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self._game_stack.addWidget(container)
            self._containers.append(container)

        gp_layout.addWidget(self._game_stack, stretch=1)
        self._pages.addWidget(game_page)           # index 1

        # ── STRONA 2: Hi-Score ───────────────────────────────────────────────
        self._hiscore_win = HiScoreWindow(th)
        self._hiscore_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._pages.addWidget(self._hiscore_win)   # index 2

        # ── STRONA 3: Help ───────────────────────────────────────────────────
        self._help_win = HelpWindow(th)
        self._help_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._pages.addWidget(self._help_win)      # index 3

        # ── STRONA 4: Cartridge ─────────────────────────────────────────────
        self._cartridge_win = CartridgeWindow(th)
        self._cartridge_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._cartridge_win.launch_game.connect(self._launch_plugin_game)
        self._pages.addWidget(self._cartridge_win)  # index 4

        # ── STRONA 5: Plugin game area ───────────────────────────────────────
        plug_page = QWidget(); plug_page.setStyleSheet(f"background:{th['bg']};")
        pp_layout = QVBoxLayout(plug_page)
        pp_layout.setContentsMargins(0, 0, 0, 0); pp_layout.setSpacing(0)

        # header dla gier pluginu (taki sam jak główny ale inny kolor)
        self._plug_hdr = NeonHeader(th)
        self._plug_hdr.pick_clicked.connect(
            lambda: self._pages.setCurrentIndex(self.PAGE_CARTRIDGE))
        self._plug_hdr.hs_clicked.connect(
            lambda: self._nav_to(self.PAGE_HISCORE))
        self._plug_hdr.about_clicked.connect(self._show_about_dialog)
        self._plug_hdr.lang_changed.connect(self._on_lang_changed)
        pp_layout.addWidget(self._plug_hdr)

        # przycisk powrotu do Cartridge
        self._plug_back_btn = QPushButton("🎮 Cartridge", self._plug_hdr)
        self._plug_back_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:#f97316;"
            f"border:1px solid #f97316;padding:4px 10px;"
            f"border-radius:6px;font-family:'Courier New';font-size:8pt;}}"
            f"QPushButton:hover{{color:{th['fg']};border-color:{th['fg']};}}"
        )
        self._plug_back_btn.move(4, 7); self._plug_back_btn.resize(96, 28)
        self._plug_back_btn.clicked.connect(
            lambda: self._pages.setCurrentIndex(self.PAGE_CARTRIDGE))
        self._plug_back_btn.raise_()

        # stack gier pluginu
        self._plug_stack = QStackedWidget()
        self._plug_stack.setStyleSheet(f"background:{th['bg']};")
        self._plug_containers: dict = {}   # (plugin_id, game_idx) -> GameContainer

        # Wstępne załadowanie gier ze wszystkich pluginów
        self._plug_all: list = []  # (plugin_id, game_idx, GameContainer)
        for meta in PLUGINS:
            pid   = meta["id"]
            games = PLUGIN_GAME_LISTS.get(pid, [])
            hints = PLUGIN_HINT_MAPS.get(pid, {})
            icons = PLUGIN_ICON_MAPS.get(pid, {})
            for gi, (gid, gname, gcls) in enumerate(games):
                game_w = gcls(th)
                cont   = GameContainer(game_w, th,
                                       hs_loader=lambda p=pid: load_plugin_hs(p),
                                       hs_saver=lambda d, p=pid: save_plugin_hs(p, d))
                cont.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                self._plug_stack.addWidget(cont)
                self._plug_containers[(pid, gi)] = (cont, len(self._plug_all))
                self._plug_all.append((pid, gi, cont))

        pp_layout.addWidget(self._plug_stack, stretch=1)
        self._pages.addWidget(plug_page)   # index 5

        # Start na menu
        self._pages.setCurrentIndex(self.PAGE_MENU)

    # ────────────────────────────────────────────────────────────────────────
    def _nav_to(self, page: int):
        """Przejdź do strony — zatrzymaj aktualną grę jeśli wychodzimy z gry."""
        cur = self._pages.currentIndex()
        if cur == self.PAGE_GAME and page != self.PAGE_GAME:
            if self._containers:
                self._containers[self._current_game_idx].game.stop_game()
        if cur == self.PAGE_PLUGIN_GAME and page != self.PAGE_PLUGIN_GAME:
            if hasattr(self, '_cur_plug_cont') and self._cur_plug_cont:
                self._cur_plug_cont.game.stop_game()
        if page == self.PAGE_HISCORE:
            self._hiscore_win._refresh()
        self._pages.setCurrentIndex(page)

    def _launch_plugin_game(self, plugin_id: str, game_idx: int):
        """Uruchom grę z pluginu."""
        key = (plugin_id, game_idx)
        if key not in self._plug_containers:
            return
        cont, stack_idx = self._plug_containers[key]
        # zatrzymaj poprzednią grę pluginu
        if hasattr(self, '_cur_plug_cont') and self._cur_plug_cont:
            self._cur_plug_cont.game.stop_game()
        self._cur_plug_cont = cont
        self._plug_stack.setCurrentIndex(stack_idx)

        meta  = next((m for m in PLUGINS if m["id"] == plugin_id), {})
        games = PLUGIN_GAME_LISTS.get(plugin_id, [])
        icons = PLUGIN_ICON_MAPS.get(plugin_id, {})
        gid, gname, _ = games[game_idx]
        icon = icons.get(gid, "🎮")
        self._plug_hdr.set_game(f"{icon} {gname}")

        self._pages.setCurrentIndex(self.PAGE_PLUGIN_GAME)
        cont._start()

    def _go_to_menu(self):
        self._nav_to(self.PAGE_MENU)

    def _on_lang_changed(self):
        """Przebuduj menu startowe, hi-score, help i cartridge po zmianie języka."""
        th = self.theme
        cur_page = self._pages.currentIndex()

        # Sync lang button on both headers
        for hdr in (self._hdr, self._plug_hdr):
            hdr._lang_btn.setText(tr("lang_switch"))
            hdr._lang_btn.setToolTip(tr("lang_tooltip"))
            hdr._pick_btn.setText(tr("hdr_pick_btn"))

        # Przebuduj StartMenu
        old_menu = self._menu
        self._menu = StartMenu(th)
        self._menu.open_games.connect(self._show_game_picker)
        self._menu.open_hiscore.connect(lambda: self._pages.setCurrentIndex(self.PAGE_HISCORE))
        self._menu.open_cartridge.connect(lambda: self._pages.setCurrentIndex(self.PAGE_CARTRIDGE))
        self._menu.open_about.connect(self._show_about_dialog)
        self._menu.open_help.connect(lambda: self._pages.setCurrentIndex(self.PAGE_HELP))
        self._menu.lang_changed_from_menu.connect(self._on_lang_changed)
        self._pages.insertWidget(self.PAGE_MENU, self._menu)
        self._pages.removeWidget(old_menu)
        old_menu.deleteLater()

        # Przebuduj HiScoreWindow
        old_hs = self._hiscore_win
        self._hiscore_win = HiScoreWindow(th)
        self._hiscore_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._pages.insertWidget(self.PAGE_HISCORE, self._hiscore_win)
        self._pages.removeWidget(old_hs)
        old_hs.deleteLater()

        # Przebuduj HelpWindow
        old_help = self._help_win
        self._help_win = HelpWindow(th)
        self._help_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._pages.insertWidget(self.PAGE_HELP, self._help_win)
        self._pages.removeWidget(old_help)
        old_help.deleteLater()

        # Przebuduj CartridgeWindow
        old_cart = self._cartridge_win
        self._cartridge_win = CartridgeWindow(th)
        self._cartridge_win.back.connect(lambda: self._pages.setCurrentIndex(self.PAGE_MENU))
        self._cartridge_win.launch_game.connect(self._launch_plugin_game)
        self._pages.insertWidget(self.PAGE_CARTRIDGE, self._cartridge_win)
        self._pages.removeWidget(old_cart)
        old_cart.deleteLater()

        self._pages.setCurrentIndex(cur_page)

    def _show_game_picker(self):
        """Pokaż popup wyboru gry, a po wyborze przejdź do gry."""
        # Tymczasowo pokaż stronę gier żeby popup miał gdzie wskoczyć
        self._pages.setCurrentIndex(self.PAGE_GAME)
        popup = GamePickerPopup(self.theme, self._hdr._pick_btn, self)
        popup.game_selected.connect(self._switch_to_game)
        # Jeśli użytkownik zamknie popup bez wyboru — wróć do menu
        popup.finished.connect(
            lambda result: (self._go_to_menu()
                            if self._pages.currentIndex() == self.PAGE_GAME
                            and not getattr(self, '_game_started', False) else None)
        )
        self._game_started = False
        popup.exec()

    def _open_picker(self):
        popup = GamePickerPopup(self.theme, self._hdr._pick_btn, self)
        popup.game_selected.connect(self._switch_to_game)
        popup.exec()

    def _switch_to_game(self, idx: int):
        self._game_started = True
        if self._containers:
            self._containers[self._current_game_idx].game.stop_game()
        self._current_game_idx = idx
        self._game_stack.setCurrentIndex(idx)
        gid, name, _ = GAMES[idx]
        icon = ICONS.get(gid, "🎮")
        self._hdr.set_game(f"{icon} {get_game_name(gid, name)}")
        self._pages.setCurrentIndex(self.PAGE_GAME)
        self._containers[idx]._start()

    def _show_about_dialog(self):
        dlg = AboutDialog(self.theme, self)
        dlg.exec()


# ════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════
def main():
    # ── HiDPI — MUSI być przed QApplication ──────────────────────────────
    try:
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except AttributeError:
        pass

    app = QApplication(sys.argv)

    # ── Metadane aplikacji ────────────────────────────────────────────────
    app.setApplicationName(APP_META["name"])
    app.setApplicationVersion(APP_META["version"])
    app.setOrganizationName(APP_META["company"])
    app.setOrganizationDomain("polsoft.its")

    # ── Ikona ─────────────────────────────────────────────────────────────
    app.setWindowIcon(make_app_icon())

    win = MainWindow()
    win.setWindowIcon(make_app_icon())
    win.setWindowTitle(
        f"◈  {APP_META['name']}  v{APP_META['version']}"
        f"  —  {APP_META['company']}"
    )
    win.setMinimumSize(900, 620)
    win.resize(1100, 720)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
