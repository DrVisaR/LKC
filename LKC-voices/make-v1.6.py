"""Little Kingdom Chess: turn v1.5 into v1.6 ("Jump anywhere" on the Grown-ups screen).

Usage:  python make-v1.6.py [path\\to\\Little-Kingdom-Chess.html]

With no path, it updates every v1.5 Little-Kingdom-Chess.html it finds next to
this script, in game\\ and in the folder above. It only changes the game's code, so every recorded
voice already in the file is kept.

What it does:
  1. Checks the file is v1.5 and that every place it edits is found exactly once.
  2. Saves the untouched file as Little-Kingdom-Chess-v1.5.html (same folder).
  3. Writes v1.6 over Little-Kingdom-Chess.html.
  4. Adds a v1.6 entry to CHANGELOG.txt if there is one in the same folder.
Nothing is changed if any check fails. Running it again on v1.6 does nothing.
"""
import os, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))

EDITS = []
def edit(old, new):
    EDITS.append((old, new))

edit("const APP_VERSION='1.5';", "const APP_VERSION='1.6';")

edit("const DEFAULT_SETTINGS={sound:true,speech:true,dots:false,warmups:true,perDay:2,replayAfter:false};",
     "const DEFAULT_SETTINGS={sound:true,speech:true,dots:false,warmups:true,perDay:2,replayAfter:false,jumpKeep:false};")

# Grown-up practice: while a jump is running, nothing is written to the saved players.
edit("function save(){if(S){",
     "let PRACTICE=null, JUMP_BACK=null;\nfunction save(){if(PRACTICE) return;if(S){")

# Leaving a jump (Home, map, story so far, any back button) ends practice and returns to Grown-ups.
edit("if(!S&&view!=='welcome'&&view!=='grown') view='welcome';",
     "if(PRACTICE&&view!=='lesson') endPractice();\n  if(!S&&view!=='welcome'&&view!=='grown') view='welcome';")

edit("const L=LESSONS.find(l=>l.id===id);if(!L||!isOpen(id)) return;",
     "const L=LESSONS.find(l=>l.id===id);if(!L) return;if(PRACTICE) return practiceLesson(L,0);if(!isOpen(id)) return;")

edit("function lessonComplete(stars,why){",
     "function lessonComplete(stars,why){\n  if(G&&G.practice) return practiceComplete(stars,why);")

edit('<div class="panel"><h2>Players</h2>${plist}</div>',
     '${jumpPanelHTML()}\n  <div class="panel"><h2>Players</h2>${plist}</div>')

edit("bind('setSound','sound');bind('setSpeech','speech');bind('setDots','dots');bind('setWarm','warmups');bind('setReplay','replayAfter');",
     "bind('setSound','sound');bind('setSpeech','speech');bind('setDots','dots');bind('setWarm','warmups');bind('setReplay','replayAfter');\n  bindJump();")

edit("<li>Rewards are fixed: stars per lesson",
     "<li>Jump anywhere (on this screen) opens any story scene, puzzle or ending, even locked ones. Jumps are grown-up practice: they don't change her stars, unlocked lessons or today's adventures, skip warm-ups, and end without a goodnight. Leaving a jump brings you back here.</li>\n    <li>Rewards are fixed: stars per lesson")

JS = r"""/* ---------- Grown-ups: jump anywhere (practice that saves nothing) ---------- */
function jumpPanelHTML(){
  const who=S?esc(S.name||'this player'):'';
  const lands=LANDS.map(l=>{const ls=LESSONS.filter(x=>x.land===l.id);
    const rows=ls.map((x,i)=>{const sc=STORY[x.id]||{};
      const mid=x.type==='war'?`<button class="btn jb" data-jump="${x.id}" data-at="1">Game</button>`
        :x.rounds.map((_,k)=>`<button class="btn jb num" data-jump="${x.id}" data-at="${k+1}" aria-label="${esc(x.title)}, puzzle ${k+1}">${k+1}</button>`).join('');
      return `<div class="jrow"><span class="jt"><b>${i+1}. ${esc(x.title)}</b>${S&&lessonDone(x.id)?'<small>Done</small>':''}</span>
        <span class="jbtns"><button class="btn jb" data-jump="${x.id}" data-at="0">Story</button>${mid}${sc.outro&&sc.outro.length?`<button class="btn jb" data-jump="${x.id}" data-at="end">Ending</button>`:''}</span></div>`;}).join('');
    return `<details class="jland" data-jland="${l.id}" style="${landVars(l)}"><summary><span class="jdisc">${landIcon(l)}</span><span class="jname">${l.name}</span><small>${ls.length} lessons</small></summary>${rows}</details>`;}).join('');
  return `<div class="panel" id="jumpPanel"><h2>Jump anywhere</h2>
    <p style="margin-bottom:8px">Open any part of the story, even parts that are still locked. <b>Story</b> starts a lesson at its opening scene, a <b>number</b> starts at that puzzle, and <b>Ending</b> plays the closing scene.</p>
    <p style="margin-bottom:8px">${S?`Jumps are practice. ${who}'s stars, unlocked lessons and today's adventures stay exactly as they are, and a jump never ends in the goodnight.`:'No player is picked, so jumps use a practice character. Nothing is saved.'}</p>
    ${S?`<label class="toggle" for="setJumpKeep">Save stars from jumps to ${who}'s progress<input type="checkbox" id="setJumpKeep" ${SET().jumpKeep?'checked':''}></label>`:''}
    <div class="row" style="margin:12px 0 4px"><button class="btn" data-jump="open">${starSVG(true)}Opening story</button></div>
    ${lands}</div>`;
}
function bindJump(){
  const k=document.getElementById('setJumpKeep');if(k) k.onchange=e=>{SET().jumpKeep=e.target.checked;writeStore();};
  app.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>{sfx.tap();
    const id=b.dataset.jump, at=b.dataset.at;
    if(id==='open'){startPractice(null);practiceLesson(LESSONS[0],'open');return;}
    const L=LESSONS.find(l=>l.id===id);if(!L) return;
    startPractice(L.land);practiceLesson(L,at==='end'?'end':(+at||0));});
  if(JUMP_BACK){const land=JUMP_BACK;JUMP_BACK=null;const d=app.querySelector(`.jland[data-jland="${land}"]`)||document.getElementById('jumpPanel');
    if(d){if(d.tagName==='DETAILS') d.open=true;setTimeout(()=>{try{d.scrollIntoView({block:'start'});}catch(e){}},40);}}
}
function startPractice(land){
  if(PRACTICE) return;
  const real=S||null;
  const p=real?JSON.parse(JSON.stringify(real)):newPlayerState();
  p.seenPrologue=true;p.seenIntro2=true;p.today={key:dayKey(),n:0,extra:0};
  PRACTICE={real,cur:STORE.current,keep:!!(real&&SET().jumpKeep),land:land||'open'};
  tickTime();S=p;timeMark=Date.now();
  let tag=document.getElementById('practiceTag');
  if(!tag){tag=document.createElement('div');tag.id='practiceTag';tag.setAttribute('aria-hidden','true');document.body.appendChild(tag);}
  tag.textContent=PRACTICE.keep?'Grown-up practice · stars are saved':'Grown-up practice · nothing is saved';
}
function endPractice(){
  if(!PRACTICE) return;
  const p=PRACTICE;PRACTICE=null;
  if(SC){clearTimeout(SC.timer);SC=null;}
  G=null;stopConfetti();document.querySelectorAll('.scrim').forEach(m=>m.remove());
  S=p.real;STORE.current=p.cur;timeMark=Date.now();
  const tag=document.getElementById('practiceTag');if(tag) tag.remove();
  drawerEl.hidden=true;JUMP_BACK=p.land;view='grown';
}
function practiceLesson(L,at){
  if(!PRACTICE) startPractice(L.land);
  PRACTICE.land=at==='open'?'open':L.land;
  if(SC){clearTimeout(SC.timer);SC=null;}
  stopConfetti();document.querySelectorAll('.scrim').forEach(m=>m.remove());
  G={L,land:landOf(L.land),guide:LAND_GUIDE[L.land],phase:'intro',r:0,scores:[],attempts:0,easy:false,pieceEls:{},asleepRun:true,lastStop:false,practice:true};
  view='lesson';stopSpeech();window.scrollTo(0,0);renderSide();
  const g=G, back=()=>{if(G===g){G=null;go('grown');}};
  const sc=STORY[L.id]||{intro:[[LAND_GUIDE[L.land],L.story]]};
  const toPlay=()=>{if(G!==g) return;G.phase='play';G.guide=LAND_GUIDE[G.L.land];if(G.L.type==='war') startWar();else startRound();};
  if(at==='open') return playScene(PROLOGUE,back,{night:true,stage:true,title:'The Little Kingdom',nextLabel:'Done'});
  if(at==='end'){G.phase='outro';if(sc.outro&&sc.outro.length) return playScene(sc.outro,back,{nextLabel:'Done'});return back();}
  if(at>0){if(L.type!=='war') G.r=Math.min(at,L.rounds.length)-1;return toPlay();}
  playScene(sc.intro,toPlay);
}
function practiceComplete(stars,why){
  const id=G.L.id, sc=STORY[id], nx=LESSONS[lessonIdx(id)+1]||null, keep=!!(PRACTICE&&PRACTICE.keep&&PRACTICE.real);
  if(keep){const r=PRACTICE.real, prev=r.lessons[id]||{};
    r.lessons[id]={done:true,stars:Math.max(prev.stars||0,stars),plays:(prev.plays||0)+1,lastStars:stars};r.updatedAt=Date.now();writeStore();
    S.lessons[id]=Object.assign({},r.lessons[id]);renderSide();}
  const show=()=>{if(!G) return;view='lesson';
    if(stars===3) confetti();
    const praise=stars===3?'Amazing!':stars===2?'Great job!':'You did it!';
    modal(`<div class="av">${avatarSVG(S.avatar,{label:'You'})}</div><div class="big-stars">${[1,2,3].map(i=>starSVG(i<=stars)).join('')}</div>
      <h2>${praise}</h2><p>${why?esc(why)+' ':''}You finished <b>${esc(G.L.title)}</b>.</p>
      <p style="font-size:15px;color:var(--soft)">${keep?`Grown-up practice: the stars were saved to ${esc(PRACTICE.real.name||'this player')}'s progress.`:'Grown-up practice: nothing was saved.'}</p>
      <div class="row" style="justify-content:center">${nx?`<button class="btn go big" data-m="next">${ICON.play}Next lesson</button>`:''}<button class="btn" data-m="grown">Grown-ups</button></div>`,
      {next:()=>practiceLesson(nx,0),grown:()=>{G=null;go('grown');}});
    speak([PHR.stars[stars]]);
  };
  confetti();
  if(sc&&sc.outro&&sc.outro.length){G.phase='outro';const g=G;setTimeout(()=>{if(G===g) playScene(sc.outro,show);},400);}
  else show();
}

/* ---------- Goodnight: a quiet, predictable ending to the day ---------- */"""
edit("/* ---------- Goodnight: a quiet, predictable ending to the day ---------- */", JS)

CSS = """#practiceTag{position:fixed;right:12px;bottom:calc(env(safe-area-inset-bottom,0px) + 84px);z-index:70;background:#2B3470;color:#fff;font-size:13px;font-weight:700;padding:5px 14px;border-radius:999px;box-shadow:0 3px 10px rgba(0,0,0,.25);pointer-events:none;white-space:nowrap;opacity:.92}
@media (min-width:1000px){body.has-side #practiceTag{bottom:14px;right:16px}}
.jland{border:2px solid var(--line);border-left:8px solid var(--land);border-radius:16px;margin-top:10px;overflow:hidden}
.jland>summary{display:flex;align-items:center;gap:10px;padding:10px 12px;cursor:pointer;font-family:var(--f-display);font-weight:700;font-size:18px;list-style:none}
.jland>summary::-webkit-details-marker{display:none}
.jland>summary small{margin-left:auto;color:var(--soft);font-family:var(--f-body);font-size:14px;font-weight:600}
.jland[open]>summary{border-bottom:1px solid var(--line)}
.jdisc{width:34px;height:34px;border-radius:50%;background:var(--land);display:grid;place-items:center;flex:none}
.jdisc svg{width:80%;height:80%}
.jrow{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:9px 12px;border-bottom:1px solid var(--line)}
.jrow:last-child{border-bottom:0}
.jt{display:flex;flex-direction:column;min-width:0}
.jt small{color:var(--soft);font-size:13px}
.jbtns{display:flex;gap:6px;flex-wrap:wrap}
.btn.jb{min-height:40px;padding:6px 12px;font-size:15px;border-radius:12px;box-shadow:0 3px 0 var(--line)}
.btn.jb.num{min-width:40px;padding:6px 0}
#jumpPanel .row .btn svg{width:22px;height:22px}
</style>"""
edit("</style>", CSS)


def candidates():
    if len(sys.argv) > 1:
        return [os.path.abspath(sys.argv[1])]
    out = []
    for p in (os.path.join(HERE, 'Little-Kingdom-Chess.html'),
              os.path.join(HERE, 'game', 'Little-Kingdom-Chess.html'),
              os.path.join(HERE, '..', 'Little-Kingdom-Chess.html')):
        p = os.path.realpath(p)
        if os.path.isfile(p) and p not in out:
            out.append(p)
    return out


CHANGELOG_ENTRY = """v1.6  (Dec 19, 2026)  <- current
  - Grown-ups screen: new "Jump anywhere" panel. Open any part of the game,
    even lessons that are still locked: the opening story, any lesson from its
    opening scene (Story), any single puzzle (1, 2, 3...), the Pawn Race and
    Big Pawn Battle games, and each lesson's closing scene (Ending).
  - Jumps are grown-up practice: they don't change her stars, unlocked lessons,
    today's adventures, warm-up schedule or minutes played. No warm-ups play
    and a jump never ends in the goodnight. A small "Grown-up practice" tag
    shows while a jump is running, and leaving it returns to Grown-ups.
  - Optional switch "Save stars from jumps to her progress" (off by default).
  - No new spoken lines; every recorded voice is unchanged.

"""


def patch(path):
    text = open(path, 'rb').read().decode('utf-8')
    crlf = '\r\n' in text
    if crlf:
        text = text.replace('\r\n', '\n')
    if "const APP_VERSION='1.6';" in text:
        print('Already v1.6, nothing to do:', path)
        return 'already'
    if "const APP_VERSION='1.5';" not in text:
        print('Not v1.5, left unchanged:', path)
        return 'skip'
    for old, _ in EDITS:
        n = text.count(old)
        if n != 1:
            print('STOPPED, nothing changed in', path)
            print('  A spot to edit was found %d times (expected 1): %s' % (n, old[:70]))
            return 'fail'
    for old, new in EDITS:
        text = text.replace(old, new, 1)
    folder = os.path.dirname(path)
    keep = os.path.join(folder, 'Little-Kingdom-Chess-v1.5.html')
    if os.path.exists(keep):
        keep = os.path.join(folder, 'Little-Kingdom-Chess-v1.5-voiced.html')
    shutil.copy2(path, keep)
    if crlf:
        text = text.replace('\n', '\r\n')
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(text.encode('utf-8'))
    os.replace(tmp, path)
    print('Done: v1.6 written to', path)
    print('  The v1.5 file was kept as', keep)
    cl = os.path.join(folder, 'CHANGELOG.txt')
    if os.path.isfile(cl):
        c = open(cl, 'rb').read().decode('utf-8')
        if 'v1.6  (' not in c:
            nl = '\r\n' if '\r\n' in c else '\n'
            c = c.replace('\r\n', '\n')
            i = c.find('v1.5  (')
            if i >= 0:
                c = c[:i] + CHANGELOG_ENTRY + c[i:].replace('v1.5  (Dec 16, 2026)  <- current, on the Desktop', 'v1.5  (Dec 16, 2026)', 1)
                with open(cl, 'wb') as f:
                    f.write(c.replace('\n', nl).encode('utf-8'))
                print('  CHANGELOG.txt updated.')
    return 'done'


def main():
    files = candidates()
    if not files:
        print('Could not find Little-Kingdom-Chess.html next to this file, in game\\ or in the folder above.')
        print('Run: python make-v1.6.py path\\to\\Little-Kingdom-Chess.html')
        return 1
    res = [patch(p) for p in files]
    if 'fail' in res:
        return 1
    if 'done' not in res and 'already' not in res:
        print('No v1.5 game was found, so nothing was changed.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
