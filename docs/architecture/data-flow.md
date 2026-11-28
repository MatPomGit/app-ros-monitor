# Przepływ danych

Użytkownik wybiera backend i komendę. RosClient zwraca graf, diagnostykę, transformację lub wiadomość. CLI formatuje wynik jako JSON na stdout. Natywny ROS używa domeny DDS i może ujawniać obecność węzła. Uruchomienie wymaga autoryzowanego środowiska; mock używa danych syntetycznych.

GUI pokazuje graf i ostatnią wiadomość (do 2000 znaków repr), a wybrane pole liczbowe przechowuje w buforze do 2000 próbek. QTimer co 100 ms wykonuje maksymalnie 16 wywołań spin_once(0), odświeża wykres i estymator callbacków. Nie gwarantuje kompletności DDS ani przepustowości; czas callbacku nie jest czasem źródłowym sensora. CSV to jawny lokalny eksport aktualnego bufora, bez nadpisywania pliku. Rozłączenie usuwa dane z pamięci i zamyka klienta. Brak automatycznej rejestracji i zewnętrznego uploadu. Natywna rejestracja syntetyczna: historyczny PASS; bieżący kandydat wymaga CI.

CLI sesji uruchamia rosbag2 tylko dla podanych topiców i zapisuje lokalnie w nowym katalogu. Zatrzymanie po limicie czasu, miękkim limicie rozmiaru lub Ctrl+C wysyła SIGINT do własnej grupy procesu; wymuszone zakończenie oznacza niekompletną sesję. Odczyt offline nie publikuje komunikatów.

Session Manager używa osobnego procesu CLI dla rosbag2. Podgląd z bag korzysta z lokalnego tymczasowego CSV usuwanego po wczytaniu. W pamięci pozostają najwyżej dwie serie po 10 000 próbek; brak wysyłania do DDS podczas odtwarzania.

Profile są lokalnymi plikami konfiguracyjnymi; wczytanie nie uruchamia komunikacji. TF2 worker odczytuje parę ramek przez lib-ros, wysyła lokalny JSON do GUI; pamięć ograniczona do 2000 punktów. Nie zapisuje śladu automatycznie.
