# Testy i dowody

**Walidacja szkieletu:** zainstaluj zależności w izolowanym środowisku i uruchom:

```bash
python -m pip install -r requirements-ci.txt
python scripts/validate_repository.py --phase scaffold
python scripts/validate_documentation.py
python -m pip check
python -m unittest discover -s tests -v
python src/example_cli.py --output outputs/example.synthetic.json
```

Walidator dokumentacji wymusza liczbę znaków Unicode zgodnie z [polityką](../config/documentation-policy.json); przekroczenie limitu, zły format polityki lub brak wymaganej dokumentacji powodują FAIL. Sama długość i obecność dokumentów nie potwierdzają kompletności architektury, weryfikacji zagrożeń ani prawdziwości deklaracji.

Walidator sprawdza JSON Schema Draft 2020-12, format `date-time` przykładowego zdarzenia syntetycznego, zgodność metadanych, autorstwo oraz wybrane sygnatury sekretów i ryzykowne ścieżki. Skaner nie zastępuje audytu prywatności ani badania rzeczywistych danych. Walidacja strukturalna jest niezależna od testów sprzętowych.

**Hierarchy dowodów:** test strukturalny, jednostkowy, kontraktowy, integracyjny, instalacyjny, kompatybilności oraz walidacja fizycznego urządzenia (gdy dotyczy). Test na emulatorze nie jest dowodem walidacji fizycznej. Dla każdego raportu zapisz exact SHA, runtime, środowisko, wersje, parametry, wynik i ograniczenia. `NOT_RUN` nie znaczy `PASS`.

Testy wykonuj w izolowanym środowisku, z minimalnymi uprawnieniami i bez ujawniania sekretów. Wydanie jest odrębną czynnością, patrz [Wydania](releases.md).


## Kontrola publicznej witryny

CI buduje stronę statyczną bez publikacji: `python -m mkdocs build --strict` oraz `python scripts/validate_pages.py --site-dir site`. Sprawdza zgodność kodu z bieżącym SHA `pull_request.head.sha` (lub SHA zdarzenia push); poprawny test PR nie jest testem konfiguracji GitHub Pages ani zgodą na publikację.

## Test aplikacji

Po instalacji requirements-ros.txt uruchom `python -m unittest discover -s tests -p test_monitor.py -v` oraz `python src/ros_monitor.py --backend mock graph`. CI sprawdza commit z metadanych VCS. Natywna sesja rosbag2 była testowana; test natywnego klienta lib-ros jest dodany dla kandydata.

GUI: po instalacji requirements-gui.txt uruchom `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests/gui -v`. Test obejmuje połączenie mock, subskrypcję, podgląd i rozłączenie. Nie jest to dowód pracy z rzeczywistym DDS ani test manualny GUI.

Telemetria: `python -m unittest discover -s tests -p test_telemetry.py -v`. Testy obejmują wartości nieliczbowe, częstotliwość, limit bufora, CSV i odmowę nadpisania. Test offscreen weryfikuje wykres i czyszczenie stanu. Brak pomiaru wydajności natywnego DDS.

Sesje: `python -m unittest discover -s tests -p test_sessions.py -v` sprawdza granice listy topiców, zakończenie, manifest i brak nadpisania. Osobny job natywny uruchamia `tests/native_sessions.py` w przypiętym kontenerze Jazzy bez sieci zewnętrznej: syntetyczny Float64, rejestracja, odczyt i eksport. Wyniki należy weryfikować dla bieżącego SHA; brak testu fizycznego sprzętu.

Testy analizy offline sprawdzają precyzję timestampów, limit próbek, statystyki i niepoprawne CSV. Test offscreen sprawdza porównanie, kursor i pauzę. Natywne sesje z poprzedniego SHA a334de29faf0d65daf05a61439af95ccf6f4adca uzyskały [PASS](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46156080302/job/141012918506); nowy SHA wymaga własnego wyniku. Nie oznacza to walidacji GUI z fizycznym robotem.

Profile/TF2: test_profiles_tf.py sprawdza JSON, walidację, brak nadpisania, lookup na MockBackend i ograniczony ślad. GUI offscreen sprawdza konfigurację bez połączenia oraz renderowanie. Natywny lookup TF2 w kodzie aplikacji jest objęty nowym testem; GUI native na fizycznym robocie pozostaje NOT_RUN.

Kandydat: CI buduje wheel i instaluje go w środowisku testowym, uruchamia entrypointy poza katalogiem źródeł. Natywny job instaluje przypięty wheel lib-ros bez sieci w kontenerze Jazzy i wykonuje tests/native_monitor.py: graf, read, subskrypcja, TF2 i blokada publish. Wynik bieżącego SHA wymaga sprawdzenia w Actions.

Odbiór poprzedniego kandydata: SHA 956867dab939be98ac66c7e53ac8a87dabfca28c, oba workflow PASS. Regresja zatrzymania sesji sprawdza kooperacyjne żądanie SIGINT, pojedynczą finalizację procesu i ochronę przed powtórnym sygnałem GUI. Bieżąca zmiana wymaga ponownego CI.

## Walidacja symulacyjna

Model i supervisor należą do [app-ros-sim](https://github.com/MatPomGit/app-ros-sim), SHA `1fe49abfb70288b9df21ece37d4cc13035165b5b` w config/simulation-revision.txt. Job gazebo-e2e buduje jego kanoniczny Dockerfile, dodaje wyłącznie rosbag2 i przypięty wheel lib-ros potrzebne konsumentowi, używa sieci wewnętrznej bez routingu zewnętrznego. Test korzysta z Simulator, nie duplikuje SDF, bridge ani sterowania procesami. Kryteria: IMU, odometria, TF2, >=30 callbacków przez 15 s, zmienna odometria, timeout po przerwaniu mostu, odzyskanie komunikacji, rosbag2 i eksport. Raportuje CPU/RSS procesu testowego, nie całego symulatora. Historyczny [PASS](https://github.com/MatPomGit/app-ros-monitor/actions/runs/46160863248/job/141027639708) dotyczy SHA 75370332fbad691aa3c6b783bbca454ac1619883 przed migracją. Nowe połączenie wymaga CI; fizyczny robot i GUI native pozostają NOT_RUN.
