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

Na Ubuntu GUI może wymagać systemowych bibliotek libegl1, libgl1, libxkbcommon0 i libdbus-1-3. CI instaluje je na izolowanym runnerze. PyQtGraph i NumPy są przypięte w requirements-gui.txt.

Sesje natywne wymagają ROS 2 Jazzy, rosbag2 CLI, rosbag2_py, wtyczki SQLite3 oraz zainstalowanych typów komunikatów dla eksportu. Na referencyjnym Ubuntu 24.04 pakiety ROS to ros-jazzy-rosbag2 i ros-jazzy-rosbag2-storage-default-plugins. Nie instalujemy ich automatycznie na urządzeniu.

Kandydat instalowalny: po zainstalowaniu requirements-ros.txt oraz opcjonalnego requirements-gui.txt uruchom `python -m pip install --no-deps .`. Polecenia: ros-monitor, ros-monitor-gui, ros-monitor-sessions. Natywny Jazzy na Ubuntu 24.04 używa systemowego Python 3.12; venv powinien mieć dostęp do pakietów ROS systemu. Nie używaj przypadkowej wersji interpretera do rclpy.
