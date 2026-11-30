# PrawoDrive — standard wyjaśnień i podstaw prawnych

Oficjalny arkusz Ministerstwa zawiera pytania, warianty odpowiedzi, wskazanie odpowiedzi prawidłowej, punktację, kategorie i nazwy plików multimedialnych. Nie zawiera gotowych uzasadnień ani przypisanych artykułów ustaw. Dlatego nie wolno automatycznie dopisywać fikcyjnych podstaw prawnych.

## Format wpisu

Plik `data/explanations.json` przechowuje redakcyjne uzupełnienia według identyfikatora pytania:

```json
{
  "schemaVersion": 1,
  "lastReviewed": "2026-11-30",
  "explanations": {
    "ID_PYTANIA": {
      "explanation": "Wyjaśnienie własnymi słowami, dlaczego odpowiedź jest prawidłowa.",
      "legalBasis": "Nazwa aktu, artykuł, ustęp i punkt.",
      "sourceUrl": "https://isap.sejm.gov.pl/...",
      "status": "verified",
      "verifiedAt": "2026-11-30",
      "reviewer": "PrawoDrive editorial"
    }
  }
}
```

Status `verified` może być użyty dopiero po sprawdzeniu przepisu w aktualnym tekście aktu. Wpisy robocze powinny mieć status `draft` lub `needs-review`. Pytania sytuacyjne wymagające interpretacji filmu lub zdjęcia powinny być sprawdzane razem z właściwym materiałem. Nie wolno oznaczać wpisu jako zweryfikowanego tylko dlatego, że temat pytania pasuje do ogólnego artykułu — trzeba potwierdzić, że konkretny przepis uzasadnia konkretną odpowiedź.

## Kontrola jakości

Przed dodaniem wpisów uruchom:

```bash
python scripts/validate_explanations.py
python scripts/export_explanation_review.py
```

Walidator dopuszcza statusy robocze, ale wpis `verified` musi mieć treść wyjaśnienia, dokładną podstawę prawną, datę weryfikacji i bezpośredni adres HTTPS do oficjalnego źródła (ISAP/ELI/gov.pl/Sejm). CI uruchamia walidator przy każdej zmianie. Licznik w aplikacji obejmuje wyłącznie wpisy ze statusem `verified`.

## Zakres prac

Oficjalny arkusz obejmuje 3 518 pytań i nie zawiera gotowych uzasadnień. Sam import bazy nie tworzy wyjaśnień. Wpisy trzeba opracować i sprawdzić względem aktualnego prawa; nie będziemy automatycznie przypisywać artykułów na podstawie samej kategorii ani generować pozornie pewnych cytowań. Do czasu weryfikacji aplikacja jasno oznacza brak uzasadnienia.

## Oficjalne źródła prawa

- [Prawo o ruchu drogowym — ISAP, Dz.U. 2024 poz. 1251 z późniejszymi zmianami](https://isap.sejm.gov.pl/isap.Nsf/DocDetails.xsp?id=WDU20240001251)
- [Ustawa o kierujących pojazdami — ISAP, Dz.U. 2025 poz. 1226](https://isap.sejm.gov.pl/isap.nsf/download.xsp/WDU20250001226/O/D20251226.pdf)
- [Ministerstwo Infrastruktury — oficjalna baza pytań i multimedia](https://www.gov.pl/web/infrastruktura/prawo-jazdy)

Nie wszystkie pytania mają jedną podstawę w ustawie — część wymaga odwołania do rozporządzeń, znaków i sygnałów, zasad pierwszej pomocy albo analizy konkretnej sytuacji drogowej.
