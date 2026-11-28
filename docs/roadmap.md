# Plan rozwoju

| Etap | Zakres | Kryterium odbioru |
| --- | --- | --- |
| 0.1.0 | CLI i PySide6: graf ROS 2, inspektor topiców, stan połączenia; TF2 w CLI | Mock i natywny syntetyczny Jazzy, testy instalacji i GUI; bez komend wykonawczych |
| 0.2.0 | Live Plotter (PyQtGraph), pomiar częstotliwości, migawka CSV; CLI i GUI rejestracji rosbag2, eksport CSV offline, podgląd i porównanie serii; następnie eksport JSON | Ograniczony bufor, jawny wybór topiców, kontrola zapisu, odtwarzalna sesja |
| 1.0.0 | Rozszerzony replay offline, profile robotów, widok TF2/XY (implementacja), opcjonalny Parquet; stabilizacja | Testy integracyjne, audyt zależności, prywatności i licencji, zgoda na wydanie |

Rozszerzenia dopiero po stabilizacji poprzedniego etapu. Nie powielać DDS ani kodu lib-ros; wykresy i eksport pozostają odpowiedzialnością aplikacji. Brak automatycznej publikacji i sterowania robotem.
