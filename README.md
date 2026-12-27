# app-och-youtube-video-for-pengar

Barnfilmer om kycklingen Pip, färdiga att lägga upp på YouTube, och säljappen Kundfinnaren.

## Nyaste filmen: Old MacDonald Had a Farm

En sjungen engelsk barnvisa på knappt fyra minuter med Pip och alla sju djuren. Allt som behövs för YouTube finns här:

| Vad | Fil |
| --- | --- |
| Filmen, 3 minuter och 54 sekunder | [old-macdonald-en-mindre.mp4](pip-farm/klart/old-macdonald-en-mindre.mp4?raw=true) |
| Short med grisen, 18 sekunder | [old-macdonald-short-grisen.mp4](pip-farm/klart/old-macdonald-short-grisen.mp4?raw=true) |
| Short med elefanten, 18 sekunder | [old-macdonald-short-elefanten.mp4](pip-farm/klart/old-macdonald-short-elefanten.mp4?raw=true) |
| Miniatyrbild | [old-macdonald-miniatyr.jpg](pip-farm/leverans/old-macdonald-miniatyr.jpg?raw=true) |
| Titel, beskrivning och taggar | [old-macdonald-texter.txt](pip-farm/leverans/old-macdonald-texter.txt) |
| Undertexter | [old-macdonald-undertexter.srt](pip-farm/leverans/old-macdonald-undertexter.srt?raw=true) |
| Ny kanalbild och banner i samma stil | [ny-kanalbild.png](pip-farm/leverans/ny-kanalbild.png?raw=true), [ny-kanalbanner.jpg](pip-farm/leverans/ny-kanalbanner.jpg?raw=true) |

Filmen är hårdare komprimerad här, eftersom GitHub inte tar emot filer över 100 MB. Versionen på 265 MB har högre bildkvalitet och passar bättre för YouTube. Den skapas av `bygg.sh`.

Hur filmen är gjord står längst ner, under "Bygga om bondgårdsfilmen".

## Det här finns här

| Mapp | Innehåll |
| --- | --- |
| [pip-farm](pip-farm) | Bondgårdsfilmen: färdiga filer i `klart` och `leverans`, resten är programmen som gör den |
| [pip-video/klart](pip-video/klart) | De färdiga filmerna: "Vem är i ägget?" på svenska och engelska (3 minuter) och fyra Shorts |
| [pip-video/leverans](pip-video/leverans) | Miniatyrbilder, kanalbild, banner, undertexter och alla texter till YouTube |
| [pip-video/sida](pip-video/sida) | Sidan "Publicera Pip", som visar steg för steg hur filmerna läggs upp. Öppna `index.html` i en webbläsare |
| [pip-video](pip-video) | Programmen som gör filmerna |
| [barnvideo](barnvideo) | De första filmerna, i enkel 2D: räkna med ballonger |
| [kundfinnaren](kundfinnaren) | Appen som hjälper dig att hitta kunder. Öppna `index.html` i en webbläsare. Det du skriver sparas bara i den webbläsaren |

## Hämta filmerna

Tryck på en länk, så laddas filmen ner.

| Film | Svenska | Engelska |
| --- | --- | --- |
| Långfilmen, 3 minuter | [vem-ar-i-agget-sv-mindre.mp4](pip-video/klart/vem-ar-i-agget-sv-mindre.mp4?raw=true) | [whos-in-the-egg-en-mindre.mp4](pip-video/klart/whos-in-the-egg-en-mindre.mp4?raw=true) |
| Short med elefanten, 28 sekunder | [short-elefant-sv.mp4](pip-video/klart/short-elefant-sv.mp4?raw=true) | [short-elefant-en.mp4](pip-video/klart/short-elefant-en.mp4?raw=true) |
| Short med lejonet, 16 sekunder | [short-lejon-sv.mp4](pip-video/klart/short-lejon-sv.mp4?raw=true) | [short-lejon-en.mp4](pip-video/klart/short-lejon-en.mp4?raw=true) |

Långfilmerna är hårdare komprimerade här, eftersom GitHub inte tar emot filer över 100 MB. Originalen är på 270 MB, och `bygg.sh` skapar dem igen.

## Bygga om filmen

Det behövs bara om något ska ändras, eller för ett nytt avsnitt. Kräver Linux och tar ungefär två och en halv timme på en dator med fyra kärnor.

```bash
cd pip-video
bash setup.sh   # hämtar paket, röster, typsnitt och ljud
bash bygg.sh    # bygger filmerna och lägger dem i klart/
```

| Fil | Vad den styr |
| --- | --- |
| `lines.py` | Berättarens repliker på svenska och engelska |
| `tl.py` | Tidslinjen: när varje scen, replik och ljud kommer |
| `anim.py` | Regin: vad figurerna gör i varje scen |
| `meshes.py`, `sprites.py` | Hur figurerna ser ut |
| `sets.py`, `plates.py` | Bakgrunderna |
| `engine.py` | Ritar figurerna med päls och ljus |
| `titles.py`, `short.py` | Texten i bild och de stående filmerna |
| `sfx.py`, `music.py`, `mix.py` | Ljudeffekter, musik och ljudmix |
| `texts.py` | Titlar, beskrivningar, taggar och undertexter |
| `thumb.py` | Miniatyrbilder (`thumb.py 0 --final`), kanalbild (`2`) och banner (`3`) |
| `granska.py`, `synk.py`, `skarvar.py`, `asrfile.py` | Kontroller av en färdig film. `asrfile.py` kräver `bash setup.sh check` |

Berättarens färdiga repliker ligger i `pip-video/vo`. De är utvalda och justerade för hand, så därför är de sparade här. Nya repliker görs med `tts.py` och `voproc.py`.

## Bygga om bondgårdsfilmen

Tar ungefär åtta timmar på en dator med fyra kärnor och 16 GB minne. Med `SUNG=1` används den färdiga sången (`song.flac`), annars sjungs den in på nytt och låter då lite annorlunda.

```bash
cd pip-farm
SUNG=1 bash bygg.sh
```

| Fil | Vad den styr |
| --- | --- |
| `song.py`, `story.py` | Sången: ord, toner, takter och när allt händer |
| `sing.py`, `singmodel.py`, `takes.py`, `vocals.py` | Rösterna: sjunger varje rad på flera sätt och behåller den tydligaste |
| `band.py`, `mix.py` | Orkestern och ljudmixen |
| `models.py`, `actor.py`, `moves.py`, `lips.py` | Figurerna: utseende, rörelser, dans och läppar |
| `places.py`, `props.py`, `blib.py`, `world.py` | Bondgårdens åtta platser |
| `scenes.py`, `stage.py`, `rend.py` | Regi, kamera och ljus |
| `overlay.py`, `badge.py` | Sångtexten i bild och kanalens märke |
| `film.py`, `finish.py`, `short.py`, `thumb.py`, `kanal.py`, `texts.py` | Gör filmen, Shorts, miniatyrbilden, kanalens bilder och texterna |
| `mindre.sh`, `visning.sh` | Kopian under 100 MB och de små kopiorna till sidan Publicera Pip |
| `granska.py`, `sheet.py`, `still.py`, `kant.py`, `blink.py`, `kolla.py`, `singtest.py`, `vq.py` | Kontroller av film, bild och sång |

## Röster, ljud och licenser

- **Svensk röst:** datorrösten [Alma](https://huggingface.co/yeagersthlm/piper-voice-sv-alma), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tonhöjden är ändrad. Licensen kräver att rösten nämns där filmen läggs upp, och det står redan i beskrivningarna.
- **Engelsk röst:** datorrösten Kokoro, Apache 2.0. Den sjunger också i bondgårdsfilmen.
- **Instrument i bondgårdsfilmen:** inspelade instrument från [VCSL](https://github.com/sgossner/VCSL) och [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), CC0. "Old MacDonald Had a Farm" är en gammal folkvisa.
- **Ljudeffekter:** inspelningar märkta CC0 från [ESC-50](https://github.com/karolpiczak/ESC-50), resten är skapade i `sfx.py`.
- **Musik:** skriven för filmen i `music.py` och spelad med ljudbanken FluidR3 GM (MIT).
- **Typsnitt i bild:** Fredoka och Baloo 2 (SIL Open Font License).
