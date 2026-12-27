# Pips flaskor

En butik för vattenflaskor för barn med Pip och vännerna. Öppna `index.html` i en webbläsare.

| Fil | Vad den är |
| --- | --- |
| `index.html` | Butiken |
| `installningar.js` | Pris, frakt, dina uppgifter och betallänkar |
| `bygg.py` | Gör motiven och tryckfilerna (`python3 bygg.py`). Tryckfilerna hamnar i `tryck/`, som inte sparas i git |
| `figurer.py` | Figurerna |
| `texter.md` | Färdiga texter: mejl till tryckfirman, inlägg och prisräkning |

## Innan du öppnar

1. **Skaffa konto hos [Gooten](https://www.gooten.com/print-on-demand/camelbak-eddy-kids-water-bottles-14oz)** (flaskan CamelBak Eddy+ Kids 14 oz) och fråga det som står i `texter.md`. Pris, leverans till Sverige och tryckmått stod inte på produktsidan. Som säljare är du ansvarig för att flaskan får säljas i EU.
2. **Beställ ett provexemplar.** Kontrollera trycket, locket och att flaskan inte läcker.
3. **Sätt priset** efter firmans pris, frakt, betalavgift och moms.
4. **Ändra `WIDTH` och `HEIGHT`** i `bygg.py` till firmans tryckyta och kör den igen. De nuvarande måtten är ett antagande.
5. **Registrera företag** med F-skatt och eventuellt moms (verksamt.se).
6. **Skapa betallänkar** som samlar in leveransadress och tar ut frakten, och klistra in dem i `installningar.js`.
7. **Lägg upp mappen** hos ett webbhotell som tillåter butiker.

Betallänkar skickar ingen order till tryckfirman. Det gör du själv för varje köp. Vill du ha det automatiskt behövs en butiksplattform som tryckfirman kan kopplas till.
