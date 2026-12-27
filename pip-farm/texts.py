"""Everything that is pasted into YouTube, and the subtitles: texts.py -> leverans/old-macdonald-texter.txt, leverans/old-macdonald-undertexter.srt"""
import overlay; from story import V,F,O; from song import Q,END,BAR
tc=lambda b:(lambda s:f'{s//60}:{s%60:02d}')(int(round((b*Q))))
NAME=dict(cow='Cow',pig='Pig',sheep='Sheep',frog='Frog',cat='Cat',lion='Lion',elephant='Elephant'); SND=dict(cow='moo',pig='oink',sheep='baa',frog='ribbit',cat='meow',lion='roar',elephant='toot')
an=lambda w:('an ' if w[0] in'aeio' else 'a ')+w
C_=[(0 if a=='cow' else b,NAME[a]) for a,b in V.items()]+[(F,'Everybody sing!')]; assert all((b[0]-a[0])*Q>=10 for a,b in zip(C_,C_[1:]+[(END*BAR/Q,'')])),'YouTube shows no chapters at all if one of them is shorter than ten seconds'
CH='\n'.join(f'{tc(b)} {n}' for b,n in C_)
def verse(a): s=SND[a]; return f"Old MacDonald had a farm, E-I-E-I-O!\nAnd on that farm he had {an(a)}, E-I-E-I-O!\nWith {an(s)} {s} here, and {an(s)} {s} there,\nHere {an(s)}, there {an(s)}, everywhere {an(s)} {s}!"
T=f"""=== TITLE ===
Old MacDonald Had a Farm 🐮 Animal Sounds Song for Kids | Knock Knock Pip

=== DESCRIPTION ===
Old MacDonald had a farm, E-I-E-I-O! 🚜 Sing along with Pip the chick and find seven animals hiding on the farm. Knock, knock, knock! Who's behind the barn door? Who's in the mud? And ... is that an ELEPHANT?

Can your little one guess who it is before Pip does?

In this song we practice:
🐷 Animals and animal sounds: cow, pig, sheep, frog, cat, lion and elephant
🎵 Singing along: every word lights up when it is sung
💃 Dancing together

{CH}

LYRICS
{verse('cow')}

(... then the pig, the sheep, the frog, the cat, the lion and the elephant!)

"Old MacDonald Had a Farm" is a traditional song. This recording and this animation are our own. The voices are computer-generated.

#nurseryrhymes #oldmacdonald #kidssongs

=== TAGS ===
old macdonald had a farm, old macdonald, nursery rhymes, kids songs, animal sounds song, animal sounds for kids, farm animals, farm animals for kids, songs for toddlers, songs for kids, toddler songs, preschool songs, sing along songs, childrens songs, e i e i o, learn animals, 3d cartoon for kids, knock knock pip, cow, pig, sheep, frog, cat, lion, elephant

=== SETTINGS ===
Audience: Yes, it's made for kids
Category: Education
Language: English
Subtitles: old-macdonald-undertexter.srt

=== SHORT 1 (pig): TITLE ===
Who's in the MUD? 🐷💦 Old MacDonald #shorts

=== SHORT 1: DESCRIPTION ===
Splash! Somebody is hiding in Pip's mud puddle ... Sing the whole song with all seven animals on our channel. 🐣

"Old MacDonald Had a Farm" is a traditional song. The voices are computer-generated.

#shorts #nurseryrhymes #kidssongs

=== SHORT 2 (elephant): TITLE ===
An ELEPHANT on the farm?! 🐘😮 Old MacDonald #shorts

=== SHORT 2: DESCRIPTION ===
Knock, knock! The barn door opens and ... that is NOT a cow! Sing the whole song with all seven animals on our channel. 🐣

"Old MacDonald Had a Farm" is a traditional song. The voices are computer-generated.

#shorts #nurseryrhymes #kidssongs
"""
def srt():
    ts=lambda s:f'{int(s)//3600:02d}:{int(s)//60%60:02d}:{int(s)%60:02d},{int(round(s*1000))%1000:03d}'; P=overlay.phrases(); o=[]
    for i,p in enumerate(P): a=max(0,p['w'][0][1]*Q-.10); b=min(p['w'][-1][2]*Q+.25,P[i+1]['w'][0][1]*Q-.12 if i+1<len(P) else 1e9); o.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{('-' if p['eio'] else ' ').join(w[0] for w in p['w'])}\n")
    return '\n'.join(o)
if __name__=='__main__':
    t=T.split('=== TITLE ===\n')[1].split('\n')[0]; tags=T.split('=== TAGS ===\n')[1].split('\n')[0]; d=T.split('=== DESCRIPTION ===\n')[1].split('\n=== TAGS')[0]; assert len(t)<=100 and len(tags)<=500 and len(d)<=5000 and '<' not in d and '>' not in d,(len(t),len(tags),len(d)); open('leverans/old-macdonald-texter.txt','w').write(T); open('leverans/old-macdonald-undertexter.srt','w').write(srt()); print('titel',len(t),'taggar',len(tags),'beskrivning',len(d))
