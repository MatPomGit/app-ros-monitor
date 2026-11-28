# Przepływ danych

Użytkownik wybiera backend i komendę. RosClient zwraca graf, diagnostykę, transformację lub wiadomość. Aplikacja formatuje wynik jako JSON na stdout; treść komunikatu jest ograniczona do 2000 znaków reprezentacji. Nie ma zapisu do pliku, telemetrii do usług zewnętrznych ani autoryzacji własnej. Natywny ROS używa domeny DDS i może ujawniać obecność węzła. Uruchomienie wymaga autoryzowanego środowiska; mock używa wyłącznie danych syntetycznych. Testy natywne: NOT_RUN.

GUI pokazuje graf i ostatnią wiadomość w pamięci, bez historii. QTimer wywołuje spin_once(0) co 100 ms; podgląd jest odświeżany po callbacku. Nie gwarantuje obsługi wszystkich wiadomości przy dużych częstotliwościach. Przy rozłączeniu zatrzymuje timer i zamyka subskrypcję oraz klienta.
