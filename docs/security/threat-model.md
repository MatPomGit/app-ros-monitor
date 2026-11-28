# Model zagrożeń

Ocena wstępna, bez audytu runtime. Dane ROS mogą zawierać informacje wrażliwe lub nadmiernie duże komunikaty. CLI ogranicza długość prezentowanej reprezentacji, nie gwarantuje limitu zasobów DDS. Nie wysyła komend; zapis danych wymaga jawnego uruchomienia rejestracji lub eksportu; tryb native wymaga zaufanej domeny ROS i autoryzacji operatora. Brak własnego uwierzytelniania; SROS2 i segmentacja sieci należą do środowiska. Zależność lib-ros przypięta do SHA, licencje i audyt supply chain pozostają otwarte. CI wyłącznie na danych syntetycznych. Przed rejestracją wymagana ocena retencji i dostępu.

GUI nie interpretuje komunikatów jako HTML, używa QPlainTextEdit i przechowuje ograniczoną historię lokalną. Qt Widgets dodaje zależność do audytu; testy offscreen nie dowodzą izolacji natywnej domeny ROS 2.

Bufor liczbowy jest ograniczony do 2000 próbek; CSV zapisywany wyłącznie na żądanie, bez nadpisywania pliku. Eksport nie szyfruje danych, a ścieżka pozostaje decyzją operatora. Ryzyko dużych komunikatów i nieautoryzowanego dostępu do plików nadal wymaga oceny.

Rejestrator używa listy argumentów bez shell, wyłącznie jawnych absolutnych topiców, nowego katalogu i kontrolowanego zakończenia procesu. Limit czasu i miękki limit rozmiaru ograniczają obciążenie, ale nie są twardą kwotą dyskową. Pełne komunikaty i metadane mogą być wrażliwe; lokalny operator odpowiada za uprawnienia, retencję i kontrolę przestrzeni dyskowej. Offline export nie tworzy publishera; nie implementujemy bag play.
