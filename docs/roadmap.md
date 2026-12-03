# Plan rozwoju ROS Monitor

Wersja planu: 1.1.1, 3 grudnia 2026 r.

## Stan i granice

| Etap | Zakres | Stan |
| --- | --- | --- |
| 0.1.0 | CLI i Explorer ROS 2 | Implementacja, bez wydania |
| 0.2.0-rc.1 | Telemetria, CSV, rosbag2, sesje offline, profile, TF2/XY i instalowalny pakiet | Kandydat, bez wydania |
| 1.0.0 | Stabilny kontrakt i odbiór deklarowanego zakresu | HOLD: audyty, niezależna recenzja i zgoda wydawnicza |

Monitor odczytuje graf, telemetrię i TF2. Rejestruje wyłącznie jawnie wybrane topiki i nie odtwarza rosbag2 do DDS. Transport dostarcza [lib-ros](https://github.com/MatPomGit/lib-ros); [przypięty commit](../requirements-ros.txt) to `302ea868aaece3732a7d8bbb1fd1ef57989c7c03`. [ROS Sim](https://github.com/MatPomGit/app-ros-sim) jest źródłem scenariuszy CI, nie zależnością wykonawczą. Model i most należą do symulatora; analizę nagrań RGB, głębi i LWIR prowadzi [Robo Perception](https://github.com/MatPomGit/app-robo-perception).

[CI Monitora](https://github.com/MatPomGit/app-ros-monitor/actions/runs/47085021638) i [kontrola szkieletu](https://github.com/MatPomGit/app-ros-monitor/actions/runs/47085021648) przeszły na `67a4d096ef20b6a551eda2c0d01c13883b9c4a5d`. Obejmują pakiet, GUI offscreen, syntetyczny Jazzy i Gazebo z [pinem ROS Sim](../config/simulation-revision.txt) `1fe49abfb70288b9df21ece37d4cc13035165b5b`. Nie potwierdzają manualnej obsługi GUI ani pracy fizycznego robota.

Osobny [scenariusz integracyjny ARC-Robo](https://github.com/MatPomGit/arc-robo/blob/be0edc50002a6245af8c92f9e5d0aced970c1f5c/docs/integration.md) przypina inne rewizje Monitora, ROS Sim (`d4f07fbc…`) i lib-ros (`083923ea…`). Odbiór tego zestawu wymaga osobnego przebiegu, bez zmieniania pinów historycznego badania.

## Priorytety i kryteria odbioru

| Priorytet | Zadanie | Kryterium odbioru |
| --- | --- | --- |
| P0 | Utrzymać regresję kandydata z własnymi pinami i odbierać piny ARC osobno. | Przy zmianie oprogramowania lub pinu powtórzyć test wheel, mock CLI/GUI, sesję Jazzy i test utraty oraz odzyskania strumienia. Do odbioru ARC zapisać osobny wynik odometrii, IMU, TF2 i awarii mostu na przypiętym zestawie; nie dziedziczy on statusu CI APP. |
| P1 | Sprawdzić stabilność rejestracji, buforów i eksportu offline w dłuższym scenariuszu. | Zapisać czas, tempo callbacków, CPU/RSS i sposób zakończenia na jawnie określonym środowisku. Zweryfikować limity, brak nadpisania i brak publikacji DDS. Odróżnić czas odbioru, zapis bag i czas źródłowy. |
| P1 | Zamknąć bramki wydania 1.0.0. | Zweryfikować przypiętą rewizję lib-ros, licencje i redystrybucję Qt, prywatny kanał bezpieczeństwa, zakres kompatybilności, niezależną recenzję oraz zgodę właściciela. |
| P2 | Rozszerzyć analizę dopiero po uzasadnionej potrzebie. | Wielokanałowe wykresy, JSON/Parquet i pełne drzewo TF2 nie blokują kandydata. Nie rozszerzać funkcji o sterowanie ani odtwarzanie bag do DDS. |

Odbiór fizyczny pozostaje `NOT_RUN`. Jest osobnym dowodem wymaganym do deklaracji zgodności konkretnego urządzenia, nie warunkiem wydania w zakresie ograniczonym do potwierdzonego środowiska. Zobacz [testy](testing.md), [kontrakty](contracts.md) i [wydania](releases.md).
