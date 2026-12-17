"""Little Kingdom Chess v1.5 - gets the voice folder ready to record the 78 new lines.
1. Checks that the game one folder up is v1.5 and that refs/ has every voice needed.
2. Saves copies: lines-before-v1.5.json and new-lines-before-v1.5.txt.
3. Adds the new lines to lines.json, giving each one the same voice settings
   (exaggeration and cfg) that speaker already uses most in your lines.json.
4. Writes new-lines.txt with the 78 new line ids, so embed.py adds only those.
Running it twice is harmless: lines already in lines.json are skipped."""
import json, os, re, shutil, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

def stop(msg):
    print('\n  STOPPED: ' + msg + '\n')
    sys.exit(1)

new = json.load(open('v1.5-lines.json', encoding='utf-8'))
if not os.path.exists('lines.json'):
    stop('lines.json is not in this folder. Put these files in the same folder as gen.py, embed.py and run-me.bat.')

game = os.path.join(HERE, '..', 'Little-Kingdom-Chess.html')
if not os.path.exists(game):
    stop('No Little-Kingdom-Chess.html in the folder above this one. Put the v1.5 game there with that exact name.')
head = open(game, encoding='utf-8', errors='ignore').read(400000)
m = re.search(r"const APP_VERSION='([^']+)'", head)
ver = m.group(1) if m else 'unknown'
if ver != '1.5':
    stop(f'The game in the folder above is version {ver}, not 1.5. Replace it with the v1.5 file, named Little-Kingdom-Chess.html.')

need = sorted({it['speaker'] for it in new})
missing = [s for s in need if not os.path.exists(os.path.join('refs', s + '.wav'))]
if missing:
    stop('These voice samples are missing from the refs folder: ' + ', '.join(f'refs\\{s}.wav' for s in missing))

old = json.load(open('lines.json', encoding='utf-8'))
if not os.path.exists('lines-before-v1.5.json'):
    shutil.copy2('lines.json', 'lines-before-v1.5.json')
if os.path.exists('new-lines.txt') and not os.path.exists('new-lines-before-v1.5.txt'):
    shutil.copy2('new-lines.txt', 'new-lines-before-v1.5.txt')
if os.path.exists('redo.txt'):
    os.replace('redo.txt', 'redo-paused-for-v1.5.txt')
    print('  Moved redo.txt aside (now redo-paused-for-v1.5.txt) so only the new lines get recorded.')

usual = {}
for sp in need:
    c = collections.Counter((it.get('exaggeration'), it.get('cfg')) for it in old
                            if it.get('speaker') == sp and it.get('exaggeration') is not None and it.get('cfg') is not None)
    usual[sp] = c.most_common(1)[0][0] if c else (0.5, 0.5)

have = {it['id'] for it in old}
added = 0
for it in new:
    if it['id'] in have:
        continue
    ex, cfg = usual[it['speaker']]
    it = dict(it, exaggeration=ex, cfg=cfg)
    old.append(it)
    added += 1
tmp = 'lines.json.tmp'
with open(tmp, 'w', encoding='utf-8') as fh:
    json.dump(old, fh, indent=1, ensure_ascii=False)
os.replace(tmp, 'lines.json')
with open('new-lines.txt', 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(it['id'] for it in new) + '\n')

print(f'  Game file: version {ver}, good.')
print(f'  Voice samples found: ' + ', '.join(need))
for sp in need:
    print(f'    {sp}: exaggeration {usual[sp][0]}, cfg {usual[sp][1]}')
print(f'  Added {added} new lines to lines.json ({len(new) - added} were already there).')
print(f'  new-lines.txt now lists the {len(new)} v1.5 lines.\n')
