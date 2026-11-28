# Przepływ danych

Użytkownik wybiera backend i komendę. RosClient zwraca graf, diagnostykę, transformację lub wiadomość. CLI formatuje wynik jako JSON na stdout. Natywny ROS używa domeny DDS i może ujawniać obecność węzła. Uruchomienie wymaga autoryzowanego środowiska; mock używa danych syntetycznych.

GUI pokazuje graf i ostatnią wiadomość (do 2000 znaków repr), a wybrane pole liczbowe przechowuje w buforze do 2000 próbek. QTimer co 100 ms wykonuje maksymalnie 16 wywołań spin_once(0), odświeża wykres i estymator callbacków. Nie gwarantuje kompletności DDS ani przepustowości; czas callbacku nie jest czasem źródłowym sensora. CSV to jawny lokalny eksport aktualnego bufora, bez nadpisywania pliku. Rozłączenie usuwa dane z pamięci i zamyka klienta. Brak automatycznej rejestracji i zewnętrznego uploadu. Testy natywne: NOT_RUN.

CLI sesji uruchamia rosbag2 tylko dla podanych topiców i zapisuje lokalnie w nowym katalogu. Zatrzymanie po limicie czasu, miękkim limicie rozmiaru lub Ctrl+C wysyła SIGINT do własnej grupy procesu; wymuszone zakończenie oznacza niekompletną sesję. Odczyt offline nie publikuje komunikatów.
