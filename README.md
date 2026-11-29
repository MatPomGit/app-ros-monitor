# ROS Monitor

Uniwersalne narzędzie do monitorowania i diagnostyki systemów ROS 2, niezależne od modelu robota. Korzysta z [lib-ros](https://github.com/MatPomGit/lib-ros).

Kandydat 0.2.0-rc.1 (bez wydania): odczyt grafu, diagnostyka lokalna, inspekcja pojedynczej wiadomości oraz TF2 w CLI. Tryb mock działa bez ROS. Graficzny Explorer umożliwia przegląd grafu, lokalnych liczników i podgląd subskrypcji. Live Plotter wyświetla wybrane pola liczbowe, estymuje częstotliwość callbacków i eksportuje ograniczony bufor do CSV. Rejestrator rosbag2 zapisuje jawnie wskazane topiki; przegląd i eksport offline nie publikują komunikatów. ROS oznacza wyłącznie ROS 2.

## Instalacja i uruchomienie

W izolowanym środowisku Python 3.11+ (natywny Jazzy: systemowy Python 3.12 na Ubuntu 24.04):

```bash
python run.py --cli graph
python run.py
```

Pakiet korzysta z przypiętego kandydata lib-ros. Nie jest publicznie wydanym pakietem. Tryb native wymaga wcześniej aktywowanego ROS 2.

## Interfejs graficzny

```bash
python run.py
```

Wybierz mock lub native, domenę ROS i Connect. Wybierz topic oraz QoS, następnie Subscribe. Do wykresu wpisz ścieżkę pola, np. data lub linear_acceleration.x. W mock wybierz /demo/value. Eksport CSV zapisuje wyłącznie bieżący bufor do nowego pliku. Tryb native nie łączy się automatycznie po uruchomieniu.

## Profile i TF2

Load/Save profile zapisuje lokalny JSON z backendem, domeną, QoS, polem, listą topiców i parą ramek. Wczytanie nie uruchamia żadnego połączenia. Zakładka TF2 / Trajectory pokazuje pozycję XYZ, orientację yaw i ślad XY dla wybranej pary ramek; uruchom Start TF2 tracking. Tryb mock pokazuje statyczną transformację map/base_link. To diagnostyka 2D, nie pełne drzewo TF ani mapa SLAM.

## Sesje pomiarowe ROS 2

W autoryzowanym, aktywnym środowisku ROS 2 Jazzy z rosbag2:

```bash
python src/ros_sessions.py record /path/to/new-session /imu /scan --duration 60 --max-mib 1024
python src/ros_sessions.py info /path/to/new-session/bag
python src/ros_sessions.py export /path/to/new-session/bag /imu linear_acceleration.x /path/to/new.csv
```

Katalog nadrzędny musi istnieć. Ctrl+C kończy sesję; pliki nie są nadpisywane. Limit rozmiaru jest miękki. Brak odtwarzania do DDS. Zakładka Sessions pozwala również rozpocząć i zatrzymać rejestrację, otworzyć bag, załadować wybrane pole, porównać dwa eksporty CSV i odtworzyć kursor czasu offline. Podgląd obejmuje do 10 000 próbek; porównanie wyrównuje początki serii, nie synchronizuje zegarów.

## Szybki start

```bash
python run.py --cli --backend mock graph
python run.py --cli --backend mock health
python run.py --cli --backend mock tf map base_link
```

W autoryzowanym środowisku ROS 2, po aktywacji zgodnego runtime:

```bash
python src/ros_monitor.py --backend native graph
python src/ros_monitor.py --backend native read /scan --type sensor_msgs/msg/LaserScan --qos sensor_data
```

Domyślnie działa mock. Aplikacja nie wysyła komend do robota, nie zapisuje telemetrii automatycznie i nie korzysta z zewnętrznych usług. Dane terminala mogą być wrażliwe. Walidacja sprzętowa i wydanie pozostają otwarte. Kod własny: [Apache-2.0](LICENSE). Zewnętrzne zależności, w tym Qt/PySide, zachowują własne warunki.

[Plan](docs/roadmap.md) | [Instalacja](docs/installation.md) | [Architektura](ARCHITECTURE.md) | [Testy](docs/testing.md)

Launcher automatycznie tworzy `.venv`, instaluje przypięte zależności GUI i lib-ros. Tryb native nadal wymaga aktywowanego systemowego ROS 2 Jazzy i zgodnego Pythona; nie instaluje ROS na hoście.


Linux: uruchom `run.sh` dwuklikiem (jeśli menedżer plików wykonuje skrypty) albo `./run.sh` w terminalu. Skrypt jest wykonywalny i domyślnie otwiera GUI; argumenty CLI są przekazywane do `run.py`. Jeśli menedżer otwiera tekst, wybierz Uruchom lub uruchom w terminalu.
