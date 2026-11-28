# Prywatność, pochodzenie danych i aparatury

Żadne rzeczywiste dane uczestników, nagrania, sekrety, zrzuty twarzy i wrażliwe wyniki nie należą do kodu Git.
W `config/component.json` podaj klasę danych i informacje, czy komponent działa offline, czy wysyła dane na serwer.
Rejestr urządzeń pomiarowych i kontraktów: `MatPomGit/research-autopilot/catalog/equipment/` i `docs/equipment/`.
Rejestr komputerów i sieci: `MatPomGit/homeserver-infra/docs/infrastructure/network/`.
Dla adapterów zachowaj `equipment_id`, typ/wersję SDK, jednostki, współrzędne, źródła timestampów, kalibrację, parametry i status pomiarowy.
Numer seryjny jest właściwością kanonicznego, kontrolowanego rejestru; nie publikuj go w publicznej dokumentacji bez decyzji właściciela.

GUI przechowuje maksymalnie 2000 próbek wybranego pola w pamięci, usuwa je przy rozłączeniu i nie zapisuje ich automatycznie. Lokalny eksport CSV wymaga jawnego wyboru pliku. Nie umieszczaj rzeczywistej telemetrii w publicznym repozytorium ani logach CI.

Sesje rosbag2 zawierają pełne komunikaty wybranych topiców, mogą zawierać dane osobowe i identyfikatory. Przed zapisem operator wybiera autoryzowany zakres, lokalny katalog poza repozytorium i reguły retencji. Brak szyfrowania aplikacyjnego; limit rozmiaru jest miękki, a zapis po awarii może wymagać odzyskania. Nie udostępniaj rzeczywistych bagów ani manifestów publicznie.

Podgląd bag tworzy lokalny plik tymczasowy z wybranymi wartościami, usuwany po zakończeniu operacji. Po awarii procesu plik może pozostać; stosuj kontrolowane lokalne miejsce tymczasowe. Porównywanie nie wykonuje transferu danych.

Profile mogą ujawniać domeny, nazwy topiców i ramek. Zapisuj je lokalnie, nie publikuj konfiguracji rzeczywistych stanowisk. Ślad TF2 może ujawnić pozycję robota, pozostaje w pamięci GUI.
