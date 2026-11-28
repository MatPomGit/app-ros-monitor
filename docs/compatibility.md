# Macierz zgodności

| Środowisko | Dowód historyczny (SHA a32081e74c6963799ef6d109b15287ef60ed42a8) | Status |
| --- | --- | --- |
| Linux hosted Python 3.11, mock i Qt offscreen | [Monitor integration](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46156360459) | PASS, historyczny |
| Linux hosted Python 3.12, struktura i testy jednostkowe | [Template quality](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46156360454) | PASS, historyczny |
| ROS 2 Jazzy, syntetyczny rosbag2 w kontenerze | [Monitor integration](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46156360459) | PASS, historyczny |
| Jazzy, rzeczywiste API lib-ros (graf, read, TF2) | nowy job natywny | NOT_RUN dla kandydata |
| Fizyczny robot, GUI native, Windows, inne dystrybucje ROS 2 | brak | NOT_RUN |
| ROS 1 | poza zakresem | UNSUPPORTED |

Wyniki historyczne nie zastępują CI bieżącego kandydata. Brak gwarancji kompletności DDS, czasu rzeczywistego i wydajności sprzętowej.
