# Zależności

- lib-ros 0.2.0, SHA 302ea868aaece3732a7d8bbb1fd1ef57989c7c03 w requirements-ros.txt. PR #2 scalony, przypięty SHA pozostaje bez publicznego wydania; licencja nieustalona, blokuje dystrybucję.
- PySide6-Essentials 6.8.3, NumPy 1.26.4, PyQtGraph 0.13.7 (requirements-gui.txt). Zależności przechodnie nie są zamrożone hashami.
- ROS 2 Jazzy, rclpy, tf2_ros, rosbag2_py, rosbag2 SQLite3; pakiety systemowe instalowane osobno, nie kopiowane do wheel.
- CI: obraz ROS przypięty digestem, pakiety APT niezamrożone; requirements-ci.txt przypina bezpośrednie zależności walidatorów.
- Build: setuptools>=68. Wersja i audyt dystrybucji zależności pozostają do potwierdzenia.

Nie deklarujemy zgodności licencyjnej ani braku podatności bez audytu. PySide6 wymaga osobnego sprawdzenia warunków dystrybucji Qt; biblioteka i aplikacja wymagają decyzji właściciela o licencji.

Testy symulacyjne używają app-ros-sim (SHA 1fe49abfb70288b9df21ece37d4cc13035165b5b, config/simulation-revision.txt) i jego obrazu. Nie jest to zależność wykonawcza ROS Monitor. Lokalny model SDF został usunięty z tego PR; kanoniczny model znajduje się w app-ros-sim.

Kod własny app-ros-monitor podlega Apache-2.0. Qt/PySide, ROS 2 i pozostałe zależności zachowują odrębne licencje. Wymogi redystrybucji gotowego pakietu oraz licencjonowana rewizja lib-ros wymagają weryfikacji.
