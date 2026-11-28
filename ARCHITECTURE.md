# Architektura ROS Monitor

Aplikacja lokalna dla operatora, inżyniera i badacza systemów robotycznych. Dostarcza diagnostykę odczytową na wspólnym API lib-ros. Nie zastępuje sterownika, DDS, RViz ani rosbag2.

```text
CLI / PySide6 Explorer
        |
diagnostyka: graf, health, odczyt, TF2
        |
lib-ros RosClient
        |
mock w pamięci / natywny ROS 2
```

Kod diagnostyki i CLI znajduje się w src/ros_monitor.py. Backend wybrany jawnie; domyślny mock nie otwiera kontekstu ROS. Natywny klient powstaje z allow_writes=False. GUI w src/ros_monitor_gui.py używa QTimer i spin_once(0) na wątku właściciela klienta. Subskrypcje są zamykane przed klientem; brak blokującego read w GUI. CLI zwraca JSON na stdout; GUI przechowuje do 2000 próbek jednego pola w src/telemetry.py i pozwala jawnie wyeksportować CSV; brak automatycznego zapisu. Kontrakt zdarzeń szablonu nie opisuje formatu rosbag2.

[Komponenty](docs/architecture/components.md) | [Przepływ danych](docs/architecture/data-flow.md) | [Model zagrożeń](docs/security/threat-model.md) | [Plan](docs/roadmap.md)

Rejestracja sesji (`src/ros_sessions.py`) używa natywnego rosbag2 jako odrębnego procesu z własną grupą procesów, nie duplikuje transportu w lib-ros. Odczyt offline używa SequentialReader i deserializacji wybranego typu, bez węzła i publikacji. Schemat zdarzeń szablonu nie opisuje formatu bag.

Zakładka Sessions (`src/session_gui.py`) uruchamia CLI sesji przez QProcess. Nie zamyka okna przed zakończeniem operacji; odczyt/eksport odbywa się w procesie bez węzła ROS. `src/session_analysis.py` waliduje i ogranicza CSV do 10 000 próbek, przechowuje tylko dwie serie; kursor odtwarzania działa lokalnie. Eksport pomocniczy jest tymczasowy i usuwany po wczytaniu.

Profile JSON (`src/device_profiles.py`) konfigurują trzy zakładki bez automatycznych połączeń. TF2 (`src/tf_gui.py`, `src/tf_track.py`) używa osobnego procesu z własnym RosClient, odczyt przez lib-ros; okno nie blokuje się na lookup. Ślad XY ograniczony do 2000 próbek. Brak publikacji TF.

Pakiet Python udostępnia trzy entrypointy z pyproject.toml; GUI pozostaje opcjonalną zależnością. ROS 2 wyłącznie, bez ROS 1. Rejestrator i TF2 pracują w odrębnych procesach lokalnych.
