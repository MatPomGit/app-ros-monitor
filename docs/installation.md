# Instalacja

Python 3.11 lub nowszy, izolowane venv. W katalogu repozytorium:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ros.txt
python src/ros_monitor.py --backend mock graph
```

Tryb native wymaga aktywnego ROS 2 i interpretera zgodnego z jego ABI. Nie uruchamiaj go w nieautoryzowanej domenie DDS. Brak instalatora i wydania.

GUI: `python -m pip install -r requirements-gui.txt`, następnie `python src/ros_monitor_gui.py`. Wersja Qt Widgets jest przypięta; zależności przechodnie nie są zamrożone hashami. Linux jest platformą referencyjną; Windows niezweryfikowany.
