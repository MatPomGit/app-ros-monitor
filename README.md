# REPLACE_APP_TITLE

**Rodzaj:** `app-*` · **Etap:** scaffold · **Status pomiarowy:** NOT_VERIFIED.

## Funkcja i odbiorcy

REPLACE: zdefiniuj pojedynczą funkcję aplikacji, odbiorców, środowiska wykonania i granicę odpowiedzialności.

## Integracja

Interfejsy i formaty danych: [docs/contracts.md](docs/contracts.md). 

Aparatura: [docs/hardware.md](docs/hardware.md).


Programy badawcze i projekty `msc-*` instalują określone wydanie, nigdy nie kopiują całego źródła.

## Stan

`config/component.json` określa docelową platformę i transport danych; `config/release-gate.json` blokuje wydanie do zakończenia testów.

## Walidacja szkieletu

```bash
python -m pip install -r requirements-ci.txt
python scripts/validate_repository.py --phase scaffold
python -m unittest discover -s tests -v

# Po skonfigurowaniu aplikacji można wykonać smoke test CLI:
python src/example_cli.py --output outputs/example.synthetic.json
```

Konfiguracja metadanych: `python scripts/init_app.py --help`. Wzorcowe CLI `src/example_cli.py` emituje wyłącznie zdarzenie syntetyczne; nie jest aplikacją produkcyjną ani adapterem sprzętu.

Rozpocznij od [TEMPLATE_SETUP.md](TEMPLATE_SETUP.md). Strukturę dokumentów oraz automatyczne limity znaków opisuje [standard dokumentacji](docs/documentation.md). 

Architektura, zagrożenia i ADR pozostają w stanie scaffold do czasu opracowania rzeczywistego projektu. Strona Pages jest opcjonalna i korzysta tylko z odrębnego `pages/`; nie jest bazą danych.