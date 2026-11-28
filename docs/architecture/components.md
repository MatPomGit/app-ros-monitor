# Komponenty

`src/ros_monitor.py`: funkcje graph, health, transform i CLI; korzystają wyłącznie z publicznych metod RosClient. Mock zawiera przykładowy graf i transformację. `tests/test_monitor.py`: integracyjne testy syntetyczne. src/ros_monitor_gui.py: Explorer Qt Widgets, graf, health i podgląd subskrypcji. tests/gui/test_explorer.py: testy offscreen z rzeczywistym MockBackend. Zapis i wykresy nie są jeszcze zaimplementowane.
