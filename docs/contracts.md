# Kontrakt CLI

Komendy graph i health zwracają lokalny graf i liczniki; tf zwraca translation_m i quaternion_xyzw, read zwraca ograniczoną reprezentację pojedynczej wiadomości oraz flagę truncated. Wynik to JSON na stdout; błędy są zgłaszane na stderr z kodem 1, nieprawidłowe argumenty z kodem 2. To eksperymentalny interfejs, nie format archiwizacji pomiarowej. Schemat events.schema.json pozostaje dla przyszłego rejestratora. Brak gwarancji kompletności DDS oraz synchronizacji zegarów.
