# Macierz zgodności

Dowód historyczny aplikacji 0.2.0-rc.1: SHA `956867dab939be98ac66c7e53ac8a87dabfca28c`, lib-ros SHA `302ea868aaece3732a7d8bbb1fd1ef57989c7c03`. PR #1 scalony; nie jest to wydanie.

| Środowisko | Dowód | Status |
| --- | --- | --- |
| Python 3.11, mock, Qt offscreen i wheel | [CI](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46157414747/job/141017031448) | PASS |
| Python 3.12, struktura i testy jednostkowe | [CI](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46157414743) | PASS |
| ROS 2 Jazzy, syntetyczny rosbag2 | [CI](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46157414747/job/141017031242) | PASS |
| ROS 2 Jazzy, lib-ros discovery/read/subscription/TF2/write guard | ten sam job natywny | PASS |
| Fizyczny robot, natywne GUI, Windows, inne dystrybucje ROS 2 | brak | NOT_RUN |
| Gazebo Harmonic + ROS 2 Jazzy, headless | [historyczny test](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46160863248/job/141027639708), SHA 75370332fbad691aa3c6b783bbca454ac1619883 | PASS historyczny |
| Zewnętrzny app-ros-sim, nowy kontener | gazebo-e2e, przypięty SHA | NOT_RUN |
| ROS 1 | poza zakresem | UNSUPPORTED |

Wyniki odnoszą się do wskazanych SHA. Bieżące poprawki wymagają ponownego CI. Brak gwarancji kompletności DDS, czasu rzeczywistego i wydajności sprzętowej.
