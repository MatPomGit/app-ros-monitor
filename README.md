# ROS Monitor

Uniwersalne narzędzie do monitorowania i diagnostyki systemów ROS 2, niezależne od modelu robota. Korzysta z [lib-ros](https://github.com/MatPomGit/lib-ros).

Wersja 0.1.0 w rozwoju: odczyt grafu, diagnostyka lokalna, inspekcja pojedynczej wiadomości oraz TF2 w CLI. Tryb mock działa bez ROS. Interfejs graficzny, rejestracja i odtwarzanie są planowane.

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
