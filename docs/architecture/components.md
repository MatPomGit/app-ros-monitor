# Komponenty

`src/ros_monitor.py`: funkcje graph, health, transform i CLI; korzystają wyłącznie z publicznych metod RosClient. Mock zawiera przykładowy graf i transformację. `tests/test_monitor.py`: integracyjne testy syntetyczne. src/ros_monitor_gui.py: Explorer Qt Widgets, graf, health i podgląd subskrypcji. tests/gui/test_explorer.py: testy offscreen z rzeczywistym MockBackend. src/telemetry.py: ograniczony bufor liczbowy, estymator częstotliwości callbacków i eksport CSV. PyQtGraph wizualizuje próbki. src/ros_sessions.py: jawna rejestracja sesji rosbag2 SQLite3 i strumieniowy odczyt offline. tests/native_sessions.py: syntetyczny test natywny. src/session_gui.py: QProcess, kontrola sesji i wizualizacja offline. src/session_analysis.py: walidacja CSV, statystyki i względna oś czasu.

`src/device_profiles.py`: walidacja i lokalny JSON. `src/tf_track.py`: odczyt transformacji i model śladu. `src/tf_gui.py`: QProcess, wykres XY i orientacja yaw.
