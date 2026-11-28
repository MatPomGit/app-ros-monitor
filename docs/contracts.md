# Kontrakt CLI

Komendy graph i health zwracają lokalny graf i liczniki; tf zwraca translation_m i quaternion_xyzw, read zwraca ograniczoną reprezentację pojedynczej wiadomości oraz flagę truncated. Wynik to JSON na stdout; błędy są zgłaszane na stderr z kodem 1, nieprawidłowe argumenty z kodem 2. To eksperymentalny interfejs, nie format archiwizacji pomiarowej. Schemat events.schema.json pozostaje dla przyszłego rejestratora. Brak gwarancji kompletności DDS oraz synchronizacji zegarów.

GUI korzysta z tych samych funkcji grafu i health oraz publicznego subscribe. Podgląd nie jest pełnym zrzutem komunikatu; pokazuje do 2000 znaków repr, bez historii i gwarancji kompletności. Tryb native jest jawnie wybierany, połączenie wymaga kliknięcia Connect.
