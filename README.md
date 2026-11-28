# ROS Monitor

Uniwersalne narzędzie do monitorowania i diagnostyki systemów ROS 2, niezależne od modelu robota. Korzysta z [lib-ros](https://github.com/MatPomGit/lib-ros).

Wersja 0.1.0 w rozwoju: odczyt grafu, diagnostyka lokalna, inspekcja pojedynczej wiadomości oraz TF2 w CLI. Tryb mock działa bez ROS. Graficzny Explorer umożliwia przegląd grafu, lokalnych liczników i podgląd subskrypcji. Live Plotter wyświetla wybrane pola liczbowe, estymuje częstotliwość callbacków i eksportuje ograniczony bufor do CSV. Pełny rejestrator rosbag2 i odtwarzanie są planowane. ROS oznacza wyłącznie ROS 2.

## Interfejs graficzny

```bash
python -m pip install -r requirements-ros.txt -r requirements-gui.txt
python src/ros_monitor_gui.py
```

Wybierz mock lub native, domenę ROS i Connect. Wybierz topic oraz QoS, następnie Subscribe. Do wykresu wpisz ścieżkę pola, np. data lub linear_acceleration.x. W mock wybierz /demo/value. Eksport CSV zapisuje wyłącznie bieżący bufor do nowego pliku. Tryb native nie łączy się automatycznie po uruchomieniu.

## Szybki start

```bash
python -m pip install -r requirements-ros.txt
python src/ros_monitor.py --backend mock graph
python src/ros_monitor.py --backend mock health
python src/ros_monitor.py --backend mock tf map base_link
```

W autoryzowanym środowisku ROS 2, po aktywacji zgodnego runtime:

```bash
python src/ros_monitor.py --backend native graph
python src/ros_monitor.py --backend native read /scan --type sensor_msgs/msg/LaserScan --qos sensor_data
```

Domyślnie działa mock. Aplikacja nie wysyła komend do robota, nie zapisuje telemetrii automatycznie i nie korzysta z zewnętrznych usług. Dane terminala mogą być wrażliwe. Walidacja sprzętowa, licencja i wydanie pozostają otwarte.

[Plan](docs/roadmap.md) | [Instalacja](docs/installation.md) | [Architektura](ARCHITECTURE.md) | [Testy](docs/testing.md)
