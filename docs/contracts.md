# Kontrakt CLI

Komendy graph i health zwracają lokalny graf i liczniki; tf zwraca translation_m i quaternion_xyzw, read zwraca ograniczoną reprezentację pojedynczej wiadomości oraz flagę truncated. Wynik to JSON na stdout; błędy są zgłaszane na stderr z kodem 1, nieprawidłowe argumenty z kodem 2. To eksperymentalny interfejs, nie format archiwizacji pomiarowej. Schemat events.schema.json pozostaje dla przyszłego rejestratora. Brak gwarancji kompletności DDS oraz synchronizacji zegarów.

GUI korzysta z tych samych funkcji grafu i health oraz publicznego subscribe. Podgląd nie jest pełnym zrzutem komunikatu; pokazuje do 2000 znaków repr, bez historii i gwarancji kompletności. Tryb native jest jawnie wybierany, połączenie wymaga kliknięcia Connect.

## Telemetria liczbowa

Ścieżka pola to nazwy publicznych atrybutów oddzielone kropkami, bez indeksowania tablic. Akceptowane są skończone wartości liczbowe, nie bool. Bufor obejmuje ostatnich maksymalnie 2000 poprawnych próbek jednego pola; liczniki invalid i evicted informują o odrzuceniach. Częstotliwość to (n-1)/rozpiętość czasowa callbacków w ostatnich 5 s, przy maksymalnie 2000 timestampach, nie częstotliwość publikacji ani straty DDS. CSV zawiera backend, topic, message_type, field, received_monotonic_ns, received_wall_utc_ns, value. Czas odbioru jest lokalny; jednostki pozostają źródłowe. Eksport jest migawką, nie pełnym rejestrem badawczym.

## Sesja rosbag2

Nowy katalog sesji zawiera session.json (schema_version=1, lista topiców, domena, dystrybucja, czas UTC rozpoczęcia i zakończenia, limit czasu/rozmiaru, kod i powód zakończenia, status) oraz bag/ w formacie SQLite3 rosbag2. Complete oznacza oczekiwane zatrzymanie bez wymuszenia, kod 0 i obecność metadata.yaml, nie brak strat wiadomości. Info odczytuje listę topiców, typów i serializacji. Export strumieniowo skanuje maksymalnie wskazaną liczbę wiadomości ze wszystkich topiców, zapisuje wybrany skalarny field i bag_timestamp_ns (czas zapisany przez rosbag2, niekoniecznie źródłowy). Brak publikacji DDS. CSV nie nadpisuje pliku.

## Podgląd offline

Session Manager otwiera finalizowany bag SQLite3 i wybiera topic oraz pole; eksport pomocniczy skanuje do 100 000 wiadomości, wykres obejmuje pierwszych do 10 000 poprawnych wartości. Obsługuje również istniejące CSV formatu bag. Wymaga jednorodnego typu, topicu i pola w serii, skończonych wartości oraz niemalejących timestampów. Porównanie wymaga zgodności typu i pola, nie potwierdza zgodności jednostek lub kalibracji. Czas każdej serii jest względny względem pierwszej próbki. Statystyki opisują tylko wczytany zakres (odchylenie populacyjne). Replay to przesuwanie kursora po wykresie, bez publikacji.

## Profile i TF2

JSON schema_version=1: name, backend (mock/native), domain (-1 dziedziczy środowisko), qos, field, topics (jawna lista), target_frame, source_frame. Wczytanie jedynie ustawia pola; wymaga nieaktywnej sesji. TF2 zwraca XYZ w metrach, quaternion xyzw i yaw z normalizowanego kwaternionu. Znacznik źródłowy pochodzi z header.stamp, jeśli istnieje. Ślad XY przechowuje do 2000 punktów, pomija powtórzony timestamp i resetuje historię przy cofnięciu zegara. Nie jest pełną trajektorią 3D ani dowodem ciągłości pomiaru.
