---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus komennolla `uv run python src/web.py`
2. Sovellus toimii osoitteessa `http://127.0.0.1:5001`.


Testaa ainakin seuraavat:

1. Etusivu avautuu oikein.
2. Kaikki pelimuodot toimivat:
   - Player vs Player
   - Player vs AI
   - Player vs Improved AI
3. Kiven, paperin ja saksien valitseminen toimii.
4. Kierroksen voittaja ja pistetilanne näytetään oikein.
5. Peli päättyy, kun toisella pelaajalla on vähintään kolme voittoa ja kahden voiton etumatka.
6. Virheelliset syötteet käsitellään asianmukaisesti.

Raportointi:

Raportoi testauksen tulokset seuraavassa muodossa:

- Testattu toiminto tai tilanne
- Lopputulos
- PASS / FAIL