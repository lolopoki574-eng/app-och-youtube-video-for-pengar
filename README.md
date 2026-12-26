# app-och-youtube-video-for-pengar

Barnfilmer om kycklingen Pip, färdiga att lägga upp på YouTube, och säljappen Kundfinnaren.

## Det här finns här

| Mapp | Innehåll |
| --- | --- |
| [pip-video/klart](pip-video/klart) | De färdiga filmerna: "Vem är i ägget?" på svenska och engelska (3 minuter) och fyra Shorts |
| [pip-video/leverans](pip-video/leverans) | Miniatyrbilder, kanalbild, banner, undertexter och alla texter till YouTube |
| [pip-video/sida](pip-video/sida) | Sidan "Publicera Pip", som visar steg för steg hur filmerna läggs upp. Öppna `index.html` i en webbläsare |
| [pip-video](pip-video) | Programmen som gör filmerna |
| [barnvideo](barnvideo) | De första filmerna, i enkel 2D: räkna med ballonger |
| [kundfinnaren](kundfinnaren) | Appen som hjälper dig att hitta kunder. Öppna `index.html` i en webbläsare. Det du skriver sparas bara i den webbläsaren |

## Hämta filmerna

Öppna filmen i `pip-video/klart` här på GitHub och tryck på nedladdningsknappen. De färdiga filmerna ligger i Git LFS. Har du klonat förrådet med git hämtar du dem med `git lfs pull`.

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

## Röster, ljud och licenser

- **Svensk röst:** datorrösten [Alma](https://huggingface.co/yeagersthlm/piper-voice-sv-alma), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tonhöjden är ändrad. Licensen kräver att rösten nämns där filmen läggs upp, och det står redan i beskrivningarna.
- **Engelsk röst:** datorrösten Kokoro, Apache 2.0.
- **Ljudeffekter:** inspelningar märkta CC0 från [ESC-50](https://github.com/karolpiczak/ESC-50), resten är skapade i `sfx.py`.
- **Musik:** skriven för filmen i `music.py` och spelad med ljudbanken FluidR3 GM (MIT).
- **Typsnitt i bild:** Fredoka och Baloo 2 (SIL Open Font License).
