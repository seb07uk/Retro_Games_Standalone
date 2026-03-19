# 🕹️ Retro Games Pack v4.0

> **Samodzielna aplikacja desktopowa z 17 klasycznymi grami retro — zbudowana w PyQt6 i skompilowana do natywnego pliku wykonywalnego (.exe) dla systemu Windows.**

---

## 📋 Spis treści

- [O aplikacji](#-o-aplikacji)
- [Lista gier](#-lista-gier)
- [Instalacja i uruchomienie](#-instalacja-i-uruchomienie)
- [Budowanie pliku EXE](#-budowanie-pliku-exe)
- [System kaset z grami (Cartridge Plugin)](#-system-kaset-z-grami-cartridge-plugin)
  - [Czym jest Cartridge Slot?](#czym-jest-cartridge-slot)
  - [Lokalizacje plików pluginów](#lokalizacje-plików-pluginów)
  - [Tworzenie pluginu Python](#tworzenie-pluginu-python)
  - [Tworzenie pluginu EXE](#tworzenie-pluginu-exe)
  - [Tabela metadanych pluginu](#tabela-metadanych-pluginu)
  - [Przechowywanie wyników dla pluginów](#przechowywanie-wyników-dla-pluginów)
- [Struktura aplikacji](#-struktura-aplikacji)
- [System rekordów](#-system-rekordów)
- [Motywy kolorystyczne](#-motywy-kolorystyczne)
- [Autor i licencja](#-autor-i-licencja)

---

## 🎮 O aplikacji

**Retro Games Pack** to w pełni samodzielna aplikacja desktopowa, która łączy 17 klasycznych gier zręcznościowych i planszowych w jednym oknie z dopracowanym, retro-stylizowanym interfejsem. Dystrybuowana jest jako skompilowany plik **`.exe` dla systemu Windows** — bez konieczności instalowania Pythona, bibliotek ani żadnej dodatkowej konfiguracji po stronie użytkownika. Wystarczy dwukrotnie kliknąć i grać.

Aplikacja zbudowana jest w Pythonie z wykorzystaniem **PyQt6** jako silnika graficznego. Każda gra rysowana jest za pomocą własnej logiki opartej na `QPainter`. Interfejs użytkownika zawiera animowane menu główne z kafelkami nawigacyjnymi, wbudowany menedżer rekordów oraz dedykowaną stronę **Cartridge Slot** do ładowania zewnętrznych pluginów z grami w trakcie działania aplikacji.

Najważniejsze cechy techniczne:

- Jednoplikowe źródło Pythona (kompilowane do standalone `.exe` przez PyInstaller)
- Ikona aplikacji wbudowana w kod źródłowy (zakodowana w base64 jako ICO — bez zewnętrznych plików)
- Obsługa HiDPI (`Qt.HighDpiScaleFactorRoundingPolicy.PassThrough`)
- Zapis rekordów per gra (`~/.retro_games/highscores.json`)
- Rozszerzalna architektura pluginów — dodawaj nowe gry bez rekompilowania głównego EXE

---

## 🎯 Lista gier

Poniższe 17 gier wbudowanych jest bezpośrednio w plik wykonywalny:

| # | Gra | ID | Opis |
|---|-----|----|------|
| 1 | **Snake** | `snake` | Klasyczny wąż — jedz, rośnij, nie ugryź własnego ogona |
| 2 | **Tetris** | `tetris` | Spadające tetromina, zbieraj linie i zdobywaj punkty |
| 3 | **Pong** | `pong` | Pong dla jednego gracza przeciwko paletce AI |
| 4 | **Saper** | `mines` | Odkrywaj pola, unikaj min |
| 5 | **Breakout** | `breakout` | Zbij wszystkie cegły piłką i paletką |
| 6 | **2048** | `g2048` | Przesuwaj kafelki i łącz je, by osiągnąć 2048 |
| 7 | **Space Invaders** | `space_inv` | Broń Ziemi przed falami kosmitów |
| 8 | **Frogger** | `frogger` | Przeprowadź żabę bezpiecznie przez ruch i rzekę |
| 9 | **Flappy Bird** | `flappy` | Kliknij by latać — omijaj rury |
| 10 | **Simon Says** | `simon` | Powtarzaj sekwencje kolorów z pamięci |
| 11 | **Asteroids** | `asteroids` | Strzelaj do asteroid, zanim cię dosięgną |
| 12 | **Statki (Battleship)** | `battleship` | Zatop flotę wroga, nim zatopi twoją |
| 13 | **Memory** | `memory` | Odwracaj karty i znajdź wszystkie pary |
| 14 | **Warcaby (Checkers)** | `checkers` | Klasyczne warcaby na planszy 8×8 |
| 15 | **Typing Speed** | `typing` | Ścigaj się z czasem — jak szybko piszesz? |
| 16 | **Pong 2P** | `pong2p` | Pong dla dwóch graczy na jednej klawiaturze |
| 17 | **Sokoban** | `sokoban` | Pchaj skrzynie na miejsca docelowe w tej zagadce logicznej |

---

## 🚀 Instalacja i uruchomienie

### Uruchamianie skompilowanego EXE (zalecane dla użytkowników)

Pobierz plik `retro_games.exe` i dwukrotnie go kliknij. Instalacja nie jest wymagana.

```
retro_games.exe
```

Przy pierwszym uruchomieniu aplikacja automatycznie tworzy katalog danych użytkownika:

```
Windows:  C:\Users\<nazwa>\AppData\Roaming\retro_games\
Linux:    ~/.retro_games/
```

W tym katalogu przechowywane są rekordy oraz automatycznie wyszukiwane pliki pluginów.

### Uruchamianie ze źródła (dla deweloperów)

**Wymagania:** Python 3.10+ oraz PyQt6.

```bash
pip install PyQt6
python retro_games_standalone.py
```

---

## 🔧 Budowanie pliku EXE

Aplikacja jest przygotowana do kompilacji za pomocą **PyInstaller** do postaci pojedynczego, samodzielnego pliku wykonywalnego. Użyj flagi `--onefile`, by spakować wszystko razem:

```bash
pip install pyinstaller PyQt6
pyinstaller --onefile --windowed --name retro_games retro_games_standalone.py
```

Wynikowy plik `dist/retro_games.exe` zawiera środowisko uruchomieniowe Pythona, wszystkie biblioteki Qt oraz wszystkie 17 gier — żadne zewnętrzne pliki nie są potrzebne. Ikona aplikacji jest osadzona bezpośrednio w kodzie źródłowym jako ciąg base64, więc żaden zewnętrzny plik `.ico` nie jest wymagany podczas kompilacji.

Dla bardziej zaawansowanego builda z własnym manifestem wersji (tylko Windows):

```bash
pyinstaller --onefile --windowed --name retro_games \
            --version-file version.txt \
            retro_games_standalone.py
```

---

## 🎰 System kaset z grami (Cartridge Plugin)

### Czym jest Cartridge Slot?

**Cartridge Slot** (przycisk `🎮 CARTRIDGE` w menu głównym) to system pluginów działający w czasie rzeczywistym, który pozwala rozszerzać aplikację o zupełnie nowe gry — bez modyfikowania ani rekompilowania głównego pliku EXE.

Działa jak fizyczny slot na kartridże w retro-konsoli: wrzuć plik pluginu do odpowiedniego folderu, uruchom aplikację, a nowe gry pojawią się w osobnej zakładce na ekranie Cartridge Slot. Każda kaseta może zawierać jedną lub więcej gier, posiada własny plik rekordów i w pełni integruje się z istniejącym kontenerem gry oraz obsługą klawiatury.

Liczba załadowanych pluginów wyświetlana jest na przycisku w menu głównym: `Pluginy z grami (N załadowanych)`.

### Lokalizacje plików pluginów

Aplikacja skanuje **dwa katalogi** przy starcie, w podanej kolejności:

| Lokalizacja | Ścieżka |
|-------------|---------|
| Obok pliku EXE | Ten sam folder co `retro_games.exe` |
| Folder danych użytkownika | `~/.retro_games/plugins/` (tworzony automatycznie) |

Umieść plik pluginu w jednym z powyższych miejsc. Zasady nazewnictwa plików:

- Pluginy Python muszą kończyć się na `_plugin.py` — np. `arcade_plugin.py`
- Pluginy EXE muszą kończyć się na `_plugin.exe` — np. `arcade_plugin.exe`

Zduplikowane identyfikatory pluginów są ignorowane — pierwszy znaleziony wygrywa.

### Tworzenie pluginu Python

Plugin Python to zwykły plik `.py`, który eksportuje cztery zmienne na poziomie modułu. Aplikacja importuje go bezpośrednio przy użyciu `importlib`.

```python
# moje_gry_plugin.py

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPainter, QColor

# ── Wymagane metadane ────────────────────────────────────────────────────────
PLUGIN_META = {
    "id":           "moje_gry",          # unikalny identyfikator pluginu (str)
    "name":         "Moje Dodatkowe Gry",# nazwa wyświetlana w zakładce
    "version":      "1.0",
    "author":       "Twoje Imię",
    "hs_namespace": "moje_gry",          # prefix nazwy pliku z rekordami
}

# ── Opcjonalne ikony emoji per ID gry ────────────────────────────────────────
PLUGIN_ICONS = {
    "mojagra1": "🚀",
    "mojagra2": "🧩",
}

# ── Opcjonalne podpowiedzi klawiaturowe per ID gry ───────────────────────────
PLUGIN_HINTS = {
    "mojagra1": "Strzałki do poruszania się",
    "mojagra2": "Myszką kliknij pole",
}

# ── Klasy gier — każda musi być podklasą QWidget ─────────────────────────────
class MojaGra1Widget(QWidget):
    GAME_ID   = "mojagra1"
    GAME_NAME = "Moja Gra 1"

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._running = False

    def start_game(self):
        self._running = True
        # uruchom QTimer, zresetuj stan gry itp.

    def stop_game(self):
        self._running = False
        # zatrzymaj timery, zapisz stan itp.

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(self._theme["bg"]))
        # tutaj rysuj swoją grę

    def keyPressEvent(self, event):
        pass  # obsługa klawiatury


class MojaGra2Widget(QWidget):
    GAME_ID   = "mojagra2"
    GAME_NAME = "Moja Gra 2"

    def __init__(self, theme: dict, parent=None):
        super().__init__(parent)

    def start_game(self): pass
    def stop_game(self):  pass


# ── Lista gier — kolejność determinuje kolejność wyświetlania w zakładce ──────
PLUGIN_GAMES = [
    ("mojagra1", "Moja Gra 1", MojaGra1Widget),
    ("mojagra2", "Moja Gra 2", MojaGra2Widget),
]
```

**Zasady dla klas widgetów gry:**

- Muszą być podklasą `QWidget`
- Sygnatura konstruktora: `__init__(self, theme: dict, parent=None)`
- Muszą implementować `start_game(self)` — wywoływana po uruchomieniu gry przez użytkownika
- Muszą implementować `stop_game(self)` — wywoływana przy przejściu do innego ekranu
- Atrybuty klasy `GAME_ID` (str) i `GAME_NAME` (str) są wymagane

### Tworzenie pluginu EXE

Plugin EXE to skompilowany plik wykonywalny, który komunikuje się z główną aplikacją za pośrednictwem **JSON na standardowym wyjściu (stdout)**. Dzięki temu pluginy mogą być pisane w dowolnym języku (C++, Rust, Go, C# itd.) — wystarczy obsłużyć protokół komunikacji.

**Protokół:** Przy starcie aplikacja wywołuje twój EXE z argumentem `--meta`:

```
arcade_plugin.exe --meta
```

Twój EXE musi wypisać na stdout pojedynczy obiekt JSON (w ciągu 5 sekund) i zakończyć działanie:

```json
{
  "meta": {
    "id":           "arcade_pack",
    "name":         "Arcade Pack",
    "version":      "1.0",
    "author":       "Twoje Imię",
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
    "invaders2": "Strzałki + Spacja do strzelania",
    "racer":     "Lewo/Prawo do skręcania"
  }
}
```

**Podczas rozgrywki:** Gdy użytkownik uruchamia grę z twojego pluginu EXE, główna aplikacja uruchamia twój EXE ponownie z ID gry jako argumentem i osadza jego okno wewnątrz kontenera Qt:

```
arcade_plugin.exe invaders2
```

Twój EXE powinien w odpowiedzi otworzyć okno gry bez ramki (bezramkowe, osadzalne). Główna aplikacja podłączy je za pomocą systemowego API Windows `SetParent` (przez wewnętrzną klasę `ExeGameWidget`).

**Minimalne wymagania interfejsu pluginu EXE:**

| Wywołanie | Oczekiwane zachowanie |
|-----------|----------------------|
| `plugin.exe --meta` | Wypisz JSON metadanych na stdout, zakończ z kodem 0 |
| `plugin.exe <game_id>` | Uruchom okno gry i pozostań aktywny do zamknięcia przez aplikację |

### Tabela metadanych pluginu

| Klucz | Typ | Wymagany | Opis |
|-------|-----|----------|------|
| `id` | str | ✅ | Unikalny identyfikator pluginu — bez spacji, małe litery |
| `name` | str | ✅ | Czytelna dla człowieka nazwa wyświetlana w zakładce Cartridge |
| `version` | str | ❌ | Wersja (tylko do wyświetlenia) |
| `author` | str | ❌ | Nazwa autora (tylko do wyświetlenia) |
| `hs_namespace` | str | ❌ | Prefix nazwy pliku JSON z rekordami. Domyślnie równy `id` |

### Przechowywanie wyników dla pluginów

Każdy plugin posiada własny plik rekordów zapisywany w katalogu danych użytkownika:

```
~/.retro_games/highscores_<hs_namespace>.json
```

Główna aplikacja ładuje i zapisuje ten plik automatycznie, korzystając z tego samego formatu kompatybilnego z migracją co wbudowane gry. Widgety gier pluginu otrzymują od kontenera `GameContainer` gotowe callbacki `hs_loader` i `hs_saver` — nie muszą samodzielnie zarządzać operacjami na plikach.

Aby zresetować rekordy konkretnego pluginu, użyj przycisku 🗑️ na ekranie Rekordów (dostępnym z menu głównego).

---

## 🏗️ Struktura aplikacji

```
retro_games_standalone.py
│
├── APP_META              — metadane aplikacji (nazwa, wersja, autor itp.)
├── DATA_DIR              — katalog danych użytkownika (~/.retro_games/)
│
├── Klasy gier            — jedna podklasa QWidget na grę (linie ~4500–8836)
│   ├── SnakeWidget
│   ├── TetrisWidget
│   ├── PongWidget
│   └── ... (17 łącznie)
│
├── Lista GAMES           — rejestr gier [(id, nazwa, klasa), ...]
├── Słownik ICONS         — ikony emoji per ID gry
│
├── System pluginów       — ładowanie pluginów w czasie rzeczywistym (~linia 4096)
│   ├── _load_py_plugin() — importuje pliki pluginów Python
│   ├── _load_exe_plugin()— uruchamia pluginy EXE z argumentem --meta
│   ├── _register_plugin()— dodaje plugin do globalnych rejestrów
│   └── _load_plugins()   — skanuje katalogi pluginów przy starcie
│
├── Komponenty UI
│   ├── MainWindow        — QMainWindow, QStackedWidget z 6 stronami
│   ├── MenuPage          — animowana siatka kafelków (menu główne)
│   ├── GameContainer     — opakowuje dowolny widget gry z kontrolkami i wynikiem
│   ├── CartridgeWindow   — przeglądarka pluginów (zakładka per plugin z przyciskami gier)
│   ├── HiScoreWindow     — podgląd i reset rekordów
│   └── AboutDialog       — dialog z informacjami o wersji
│
└── main()                — punkt wejścia (HiDPI → QApplication → wyświetl okno)
```

---

## 🏆 System rekordów

Rekordy 17 wbudowanych gier zapisywane są do pliku:

```
~/.retro_games/highscores.json
```

Plik przechowuje słownik kluczowany po ID gry, obsługując różne formaty wyników (pojedyncza wartość, lista top-N itp.). Funkcja migracji schematu zapewnia kompatybilność wsteczną przy wczytywaniu rekordów ze starszych wersji aplikacji.

Gry pluginów korzystają z osobnych plików: `highscores_<plugin_ns>.json` w tym samym katalogu.

---

## 🎨 Motywy kolorystyczne

Aplikacja dostarcza wbudowany ciemny motyw retro. Aktywny słownik motywu przekazywany jest do każdego widgetu gry oraz komponentu UI, zapewniając spójną paletę kolorów we wszystkich grach i grach ładowanych przez pluginy.

Klucze motywu używane przez framework to między innymi: `bg`, `fg`, `accent`, `panel`, `border` oraz kolory akcentów per gra. Widgety gier pluginu otrzymują aktualny słownik motywu jako pierwszy argument konstruktora i powinny używać go we wszystkich operacjach rysowania.

---

## 👤 Autor i licencja

| | |
|-|--|
| **Programista** | Sebastian Januchowski |
| **Firma** | polsoft.ITS™ Group |
| **E-mail** | polsoft.its@fastservice.com |
| **GitHub** | https://github.com/seb07uk |
| **Copyright** | © 2026 Sebastian Januchowski & polsoft.ITS™ |
| **Licencja** | Wszelkie prawa zastrzeżone |

> Redystrybucja lub komercyjne wykorzystanie niniejszego oprogramowania lub jego kodu źródłowego bez pisemnej zgody autora jest zabronione.
