"""Everything YouTube asks for in words: subtitles, titles, descriptions, tags. Writes pub/*.srt, pub/*.txt and pub/texter.json (used by the publishing page)."""
import json, os, soundfile as sf
from tl import *
from lines import L

from paths import ROOT as R
P = f'{R}/pub'; os.makedirs(P, exist_ok=True)

# ------------------------------------------------------------------ subtitles
SND = dict(  # animal calls that no narrator line covers: (scene, local time, length, Swedish, English)
    red=[(10.25, 1.2, 'Nöff!', 'Oink!'), (14.98, .9, 'Nöff! Nöff!', 'Oink! Oink!')],
    blue=[(10.2, 1.5, 'Muuu!', 'Mooo!'), (14.98, .9, 'Muuu!', 'Mooo!')],
    green=[(10.6, 1.2, 'Kvack!', 'Ribbit!'), (14.98, .9, 'Kvack! Kvack!', 'Ribbit! Ribbit!')],
    orange=[(6.5, 1.3, 'ROAAAR!', 'ROAAAR!'), (10.55, 1.0, 'Rawr!', 'Rawr!'), (14.98, .9, 'Rawr! Rawr!', 'Rawr! Rawr!')],
    purple=[(10.4, 1.2, 'Bäää!', 'Baaa!'), (14.95, .9, 'Bäää!', 'Baaa!')],
    pink=[(6.8, 1.0, 'Atjoo!', 'Achoo!'), (10.25, 1.2, 'Mjau!', 'Meow!'), (14.98, .9, 'Mjau! Mjau!', 'Meow! Meow!')],
    yellow=[(13.35, 1.7, 'Tuuut!', 'Toooot!'), (22.98, 1., 'Tuuut!', 'Toooot!'), (26.98, .9, 'Tuuut!', 'Toooot!')])


def cues(lang, short=None):
    """(start, end, text) on the film's clock, or on the Short's own clock"""
    i = dict(sv=0, en=1)[lang]; out = []
    for sc, t, k, g in V:
        if short and (sc != short or k.startswith('c_')): continue
        d = 1.75 if k == 'knock' else sf.info(f'{R}/vo/{lang}/{k}.wav').duration
        t0 = (0 if short else T[sc]) + t; out.append([t0, t0 + max(d + .30, 1.0 if not (k[0] == 'n' and k[1:].isdigit()) else .92), L[k][i]])
    if short: d = sf.info(f'{R}/vo/{lang}/title.wav').duration; out.append([.22, .22 + d + .5, L['title'][i]])
    for sc, q in SND.items():
        if short and sc != short: continue
        for t, d, a, b in q: t0 = (0 if short else T[sc]) + t; out.append([t0, t0 + d, f'[{(a, b)[i]}]'])
    out.sort()
    for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .04)
    assert all(b - a > .35 for a, b, _ in out), [c for c in out if c[1] - c[0] <= .35]
    return out


def srt(q):
    f = lambda s: '%02d:%02d:%02d,%03d' % (s // 3600, s // 60 % 60, int(s) % 60, round((s - int(s)) * 1000) % 1000)
    return '\n'.join(f'{i}\n{f(a)} --> {f(b)}\n{x}\n' for i, (a, b, x) in enumerate(q, 1))


for lang in ('sv', 'en'):
    open(f'{P}/undertexter-{lang}.srt', 'w').write(srt(cues(lang)))

# ------------------------------------------------------------------ titles, descriptions, tags
CH = dict(sv=['Pip hittar sju ägg', 'Rött ägg', 'Blått ägg', 'Grönt ägg', 'Orange ägg', 'Lila ägg', 'Rosa ägg', 'Det minsta ägget', 'Vi räknar till sju', 'Nu dansar vi!', 'Hej då!'],
          en=['Pip finds seven eggs', 'Red egg', 'Blue egg', 'Green egg', 'Orange egg', 'Purple egg', 'Pink egg', 'The tiniest egg', 'Count to seven', 'Everybody dance!', 'Bye bye!'])
chapters = lambda l: '\n'.join(f'{T[s] // 60}:{T[s] % 60:02d} {n}' for s, n in zip(ORDER, CH[l]))
assert all(DUR[s] >= 10 for s in ORDER) and T[ORDER[0]] == 0

KIT = dict(
    sv=dict(
        channel='Kycklingen Pip', alt=['Pips Äggäventyr', 'Pip & Äggvännerna'],
        about='Knack, knack! Vem är i ägget? 🐣 Här får du följa den nyfikna kycklingen Pip, som hittar färgglada ägg med djur i. Vi gissar, räknar, härmar djurläten och dansar tillsammans. Snälla tecknade filmer på svenska för små barn.',
        title='Vem är i ägget? 🥚 Överraskningsägg med Pip | Färger och djurläten för barn på svenska',
        description=f'''Knack, knack, knack! Vem är i ägget? 🥚 Kycklingen Pip hittar sju färgglada överraskningsägg, och i varje ägg gömmer sig ett djur. Hinner ditt barn gissa vilket innan ägget spricker? Det allra minsta ägget har den största överraskningen!

I filmen övar vi på:
🎨 Färger: rött, blått, grönt, orange, lila, rosa och gult
🐷 Djur och djurläten: gris, ko, groda, lejon, får, katt och elefant
🔢 Att räkna till sju
💃 Att dansa tillsammans

Tips till dig som tittar med ditt barn: pausa när ägget knackar och fråga "Vem tror du är där?"

{chapters('sv')}

Berättarröst: datorrösten Alma, https://huggingface.co/yeagersthlm/piper-voice-sv-alma (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Tonhöjden är ändrad.

#barnfilm #djurläten #överraskningsägg''',
        tags=['vem är i ägget', 'överraskningsägg', 'överraskningsägg svenska', 'kycklingen pip', 'gissa djuret', 'barnfilm', 'barnfilm på svenska', 'tecknat för barn', 'tecknat på svenska', 'lär dig färger', 'färger för barn', 'djurläten', 'djurläten för barn', 'djur för barn', 'räkna till sju', 'lär dig räkna', 'småbarn', 'förskola', 'dans för barn', 'elefant', 'lejon'],
        shorts=dict(
            yellow=dict(title='Vem är i det lilla ägget? 🥚😮 #shorts', description='Det pyttelilla ägget har en JÄTTESTOR överraskning! Titta på hela filmen med alla sju äggen på kanalen. 🐣\n\nBerättarröst: datorrösten Alma, https://huggingface.co/yeagersthlm/piper-voice-sv-alma (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Tonhöjden är ändrad.\n\n#shorts #barn #djurläten'),
            orange=dict(title='Vem ryter i ägget? 🥚🙈 #shorts', description='Pip knackar på det orangea ägget ... och något RYTER! Titta på hela filmen med alla sju äggen på kanalen. 🐣\n\nBerättarröst: datorrösten Alma, https://huggingface.co/yeagersthlm/piper-voice-sv-alma (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Tonhöjden är ändrad.\n\n#shorts #barn #djurläten'))),
    en=dict(
        channel='Knock Knock Pip', alt=['Knock Knock Eggs', 'Pip Egg Parade'],
        about="Knock, knock! Who's in the egg? 🐣 Join Pip, a curious little chick who finds colorful eggs with animals inside. We guess, count, make animal sounds and dance together. Gentle 3D cartoons for toddlers and preschoolers.",
        title="Who's in the Egg? 🥚 Surprise Eggs with Pip | Colors & Animal Sounds for Kids",
        description=f'''Knock, knock, knock! Who's in the egg? 🥚 Pip the chick finds seven colorful surprise eggs, and an animal is hiding in every one. Can your little one guess who it is before the egg cracks? The tiniest egg has the BIGGEST surprise!

In this video we practice:
🎨 Colors: red, blue, green, orange, purple, pink and yellow
🐷 Animals and animal sounds: pig, cow, frog, lion, sheep, cat and elephant
🔢 Counting to seven
💃 Dancing together

Tip for grown-ups: pause when the egg knocks and ask, "Who do you think is in there?"

{chapters('en')}

The narrator is a computer-generated voice.

#kidsvideos #animalsounds #surpriseeggs''',
        tags=['whos in the egg', 'surprise eggs', 'surprise eggs for kids', 'knock knock pip', 'guess the animal', 'animal sounds', 'animal sounds for kids', 'learn colors', 'colors for kids', 'learn colors for toddlers', 'learn animals', 'count to seven', 'learn to count', 'toddler videos', 'toddler learning', 'preschool learning', 'kids cartoon', '3d cartoon for kids', 'kids dance', 'elephant', 'lion'],
        shorts=dict(
            yellow=dict(title="Who's in the TINY egg? 🥚😮 #shorts", description="The tiniest egg has the BIGGEST surprise! Watch the full video with all seven eggs on our channel. 🐣\n\nThe narrator is a computer-generated voice.\n\n#shorts #kids #animalsounds"),
            orange=dict(title="Who's ROARING in the egg? 🥚🙈 #shorts", description="Pip knocks on the orange egg ... and something ROARS! Watch the full video with all seven eggs on our channel. 🐣\n\nThe narrator is a computer-generated voice.\n\n#shorts #kids #animalsounds"))))

for l, k in KIT.items():
    assert len(k['title']) <= 100 and len(k['description']) <= 5000 and len(k['about']) <= 1000, l
    assert len(','.join(k['tags'])) <= 480, (l, len(','.join(k['tags'])))
    assert all(len(s['title']) <= 100 for s in k['shorts'].values()) and '<' not in k['description'] and '>' not in k['description']
    k['tagline'] = ', '.join(k['tags'])
    print(l, 'title', len(k['title']), 'description', len(k['description']), 'tags', len(','.join(k['tags'])), 'cues', len(cues(l)))
json.dump(KIT, open(f'{P}/texter.json', 'w'), ensure_ascii=False, indent=1)
for l, k in KIT.items():
    H = dict(sv=('KANALNAMN', 'OM KANALEN', 'TITEL', 'BESKRIVNING', 'TAGGAR', 'SHORT 1 (elefanten): TITEL', 'SHORT 1: BESKRIVNING', 'SHORT 2 (lejonet): TITEL', 'SHORT 2: BESKRIVNING'), en=('CHANNEL NAME', 'ABOUT THE CHANNEL', 'TITLE', 'DESCRIPTION', 'TAGS', 'SHORT 1 (elephant): TITLE', 'SHORT 1: DESCRIPTION', 'SHORT 2 (lion): TITLE', 'SHORT 2: DESCRIPTION'))[l]
    q = k['shorts']; B = (k['channel'], k['about'], k['title'], k['description'], k['tagline'], q['yellow']['title'], q['yellow']['description'], q['orange']['title'], q['orange']['description'])
    open(f'{P}/texter-{l}.txt', 'w').write('\n\n'.join(f'=== {h} ===\n{b}' for h, b in zip(H, B)) + '\n')
