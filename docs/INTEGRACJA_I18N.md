# 🌐 System dwujęzyczności EN/PL — Retro Games Pack v4.0

> Pełna obsługa języka **angielskiego** (domyślny) i **polskiego** z przełącznikiem w UI.

---

## Pliki

| Plik | Opis |
|------|------|
| `i18n_patch.py` | Moduł i18n — wklej do głównego pliku przed klasami UI |

---

## Architektura systemu

```
LANG (singleton _Lang)
  ├── .lang          → "en" | "pl"
  ├── .set("pl")     → zmień język + powiadom słuchaczy
  ├── .toggle()      → przełącz EN↔PL
  └── .on_change(cb) → zarejestruj callback

T("klucz")           → przetłumaczony napis (aktualny język)
T("klucz", n=17)     → z podstawianiem zmiennych

GAME_HELP_I18N       → słownik pomocy dla 20 gier (EN + PL)
get_game_help(gid)   → (tytuł, opis) dla aktualnego języka

LangToggle(theme)    → widget QWidget z przyciskami EN / PL
```

---

## Kroki integracji

### 1. Wklej moduł

Otwórz `retro_games_standalone.py` i wklej zawartość `i18n_patch.py` **bezpośrednio przed klasą `StartMenuBanner`** (około linii 8873).

---

### 2. Zastąp GAME_HELP

Znajdź w pliku:
```python
game_title, game_desc = GAME_HELP[gid]
```
Zamień na:
```python
game_title, game_desc = get_game_help(gid)
```
Usuń lub zostaw oryginalny `GAME_HELP` — `GAME_HELP_I18N` go zastępuje.

---

### 3. Zaktualizuj StartMenu

W metodzie `_build()` klasy `StartMenu` zmień `buttons_def`:

```python
buttons_def = [
    ("🎮", T("menu.games.label"),
           T("menu.games.sub",     n=len(GAMES)),
           self.open_games,     accent_colors[0]),
    ("🏆", T("menu.hiscore.label"),
           T("menu.hiscore.sub"),
           self.open_hiscore,   accent_colors[1]),
    ("🎮", T("menu.cartridge.label"),
           T("menu.cartridge.sub", n=len(PLUGINS)),
           self.open_cartridge, accent_colors[4]),
    ("ℹ️",  T("menu.about.label"),
           T("menu.about.sub",     company=APP_META['company']),
           self.open_about,     accent_colors[2]),
    ("❓", T("menu.help.label"),
           T("menu.help.sub"),
           self.open_help,      accent_colors[3]),
]
```

Dodaj przełącznik do stopki — znajdź blok stopki (`foot_lbl`) i dodaj:

```python
self._lang_btn = LangToggle(th, rebuild=self._rebuild_labels)
fl.insertWidget(0, self._lang_btn)   # fl = layout stopki
```

Dodaj metodę `_rebuild_labels`:
```python
def _rebuild_labels(self):
    """Odśwież napisy przycisków menu po zmianie języka."""
    labels = [
        (T("menu.games.label"),     T("menu.games.sub",     n=len(GAMES))),
        (T("menu.hiscore.label"),   T("menu.hiscore.sub")),
        (T("menu.cartridge.label"), T("menu.cartridge.sub", n=len(PLUGINS))),
        (T("menu.about.label"),     T("menu.about.sub",     company=APP_META['company'])),
        (T("menu.help.label"),      T("menu.help.sub")),
    ]
    for btn, (lbl, sub) in zip(self._btns, labels):
        btn._label    = lbl
        btn._sublabel = sub
        btn.update()
```

Zapisz referencje do przycisków na końcu pętli `for`:
```python
self._btns = []
for icon, label, sublabel, signal, accent in buttons_def:
    btn = StartMenuButton(icon, label, sublabel, th, accent)
    btn.clicked.connect(signal)
    bcl.addWidget(btn)
    self._btns.append(btn)    # ← dodaj tę linię
```

---

### 4. Zaktualizuj HiScoreWindow

```python
back_btn.setText(T("btn.back"))
title_lbl.setText(T("hiscore.title"))
tabs.addTab(base_tab, T("hiscore.tab.base"))
reset_btn.setText(T("btn.reset_scores"))

# w _build_score_tab():
cnt_lbl.setText(T("hiscore.players", n=len(entries)))
empty_lbl.setText(T("hiscore.empty"))
```

---

### 5. Zaktualizuj HelpWindow

```python
back_btn.setText(T("btn.back"))
title_lbl.setText(T("help.title"))
tabs.addTab(prog_tab, T("help.tab.program"))
```

W metodzie `_program_text()` zamień każdą linię na odpowiedni klucz `T("help.prog.*")` — pełna lista kluczy jest w `i18n_patch.py`.

---

### 6. Zaktualizuj CartridgeWindow

```python
title_lbl.setText(T("cartridge.title"))
sub_lbl.setText(T("cartridge.loaded", n=len(PLUGINS)))
# przycisk wróć:
back_btn.setText(T("btn.back"))
# przycisk graj:
play_btn.setText(T("cartridge.play"))
# komunikat braku pluginów:
empty.setText(T("cartridge.empty"))
```

---

### 7. Reaktywne odświeżanie w MainWindow

W `_build_ui()` lub `__init__`:
```python
LANG.on_change(self._on_lang_change)
```

Dodaj metodę:
```python
def _on_lang_change(self):
    self._menu._rebuild_labels()
    # opcjonalnie przebuduj ekrany które są aktualnie widoczne
    cur = self._pages.currentIndex()
    if cur == self.PAGE_HISCORE:
        self._hiscore_win._build()
    elif cur == self.PAGE_HELP:
        self._help_win._build()
```

---

### 8. Zapis języka do konfiguracji (opcjonalnie)

Aby aplikacja zapamiętywała wybrany język między sesjami, dodaj do `main()` przed `win.show()`:

```python
cfg_path = DATA_DIR / "config.json"
if cfg_path.exists():
    try:
        cfg = json.loads(cfg_path.read_text())
        LANG.set(cfg.get("lang", "en"))
    except Exception:
        pass
```

Oraz zapis przy zmianie — w `LangToggle._switch()`:

```python
def _switch(self, lang: str):
    LANG.set(lang)
    cfg_path = DATA_DIR / "config.json"
    try:
        cfg = {}
        if cfg_path.exists():
            cfg = json.loads(cfg_path.read_text())
        cfg["lang"] = lang
        cfg_path.write_text(json.dumps(cfg, indent=2))
    except Exception:
        pass
```

---

## Dodawanie własnych tłumaczeń

Aby dodać nowy przetłumaczony napis, wystarczy dodać wpis do słownika `_TRANSLATIONS` w `i18n_patch.py`:

```python
"moj.klucz": {"en": "English text", "pl": "Polski tekst"},
```

A następnie użyć go w kodzie:
```python
my_label.setText(T("moj.klucz"))
```

Dla tłumaczeń z parametrami:
```python
"welcome.msg": {"en": "Welcome, {name}!", "pl": "Witaj, {name}!"},

# użycie:
lbl.setText(T("welcome.msg", name="Sebastian"))
```

---

## Widget LangToggle — wygląd

```
┌────────────────────────────────────────────┐
│  ◈ Menu  ▸ Snake  🏆 Hi-Score  ℹ About   │
│                              ┌────┐ ┌────┐ │
│                              │ EN │ │ PL │ │  ← aktywny podświetlony kolorem akcentu
│                              └────┘ └────┘ │
└────────────────────────────────────────────┘
```

Widget `LangToggle` jest samodzielnym `QWidget` — można go umieścić w dowolnym miejscu layoutu (stopka, header, pasek boczny).

---

## Obsługiwane klucze tłumaczeń

| Zakres | Liczba kluczy |
|--------|--------------|
| Menu główne | 10 |
| Przyciski nawigacyjne | 4 |
| Hi-Score | 5 |
| Help / Pomoc | 14 |
| Cartridge | 6 |
| About | 7 |
| GameContainer | 9 |
| Nazwy gier | 4 |
| Picker / wybór gry | 4 |
| NeonHeader | 3 |
| **Razem** | **66** |

Opisy gier (`GAME_HELP_I18N`) pokrywają wszystkie **20 gier** w obu językach.
