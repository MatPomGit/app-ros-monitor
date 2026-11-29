# Integracja sprzętowa i ograniczenia

Gdy `hardware_required=false`, zanotuj `NOT_APPLICABLE`.
Jeśli wymagana jest aparatura, powiąż `equipment_id` z kanonicznym katalogiem [Devices](https://github.com/MatPomGit/devices); wskaż SDK, transport, tryb połączenia, identyfikator wersji oraz ograniczenia licencji i pomiarów.
Opisz wykrywanie urządzenia, konfigurację, synchronizację, sprawdzenie i procedurę przerwania. Nie zakładaj, że wirtualne testy zastępują realny test urządzenia.

## Rzeczywista aparatura
Przy rzeczywistym połączeniu korzystaj z uprawnionej lokalnej kopii [Devices](https://github.com/MatPomGit/devices), przypiętego SHA i zatwierdzonego `equipment_id`. Tam utrzymywane są specyfikacje, procedury kalibracji, kontrakty połączeń i sondy diagnostyczne. Nie kopiuj prywatnego inwentarza. Testy offline, mock oraz CI nie wymagają Devices. Brak sprzętu lub dostępu oznacza NOT_RUN; nie potwierdza kompatybilności.
