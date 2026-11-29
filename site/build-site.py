#!/usr/bin/env python3
"""Génère un site statique (GitHub Pages) des writeups publiés.

Lit les .md déjà présents dans le dépôt (writeups-repo/<catégorie>/<slug>.md pour la finale,
writeups-repo/prequals/<catégorie>/<slug>.md pour la présélection), joint les scripts de
writeups-repo/scripts/<catégorie>/<slug>/, masque tout flag (NCTF{REDACTED}), les rend en HTML
et les habille d'une coque « affiche de victoire » : encre + or, Bricolage Grotesque / IBM Plex,
champ d'octets animé, recherche et filtres instantanés, clair/sombre, palette de commandes.
Sortie dans writeups-repo/docs/ — c'est ce dossier que GitHub Pages sert (branche main, /docs).

Tout est statique et tous les chemins sont RELATIFS (le site vit sous un sous-chemin).
Le titre d'une page est toujours le slug : on ne lit jamais le corps pour en tirer un titre
(les corps contiennent de vrais flags ; rien du corps ne doit fuir dans la nav ni l'index de recherche).

Lancer :  uv run --no-project --with markdown python build-site.py
Une copie de ce script (+ polices, photos) est versionnée dans writeups-repo/site/ par publish-writeups.py :
le workflow .github/workflows/build-site.yml s'en sert pour régénérer docs/ à chaque push de writeup.
"""
import html
import json
import os
import re
import shutil
from pathlib import Path

import markdown

# Dépôt des writeups : le clone local par défaut ; WRITEUPS_REPO le remplace (GitHub Actions : la racine du checkout).
REPO = Path(os.environ.get("WRITEUPS_REPO") or Path.home() / "ctfhub-init" / "writeups-repo")
DOCS = REPO / "docs"


def first_dir(*cands):
    """Premier dossier existant : la source locale, sinon sa copie versionnée dans REPO/site/ (CI)."""
    return next((c for c in cands if c.is_dir()), cands[-1])


FONTS_SRC = first_dir(Path("/home/dmod/ctf-hub/src/ctf_hub/static/fonts"), REPO / "site" / "fonts")
PHOTOS_SRC = first_dir(Path.home() / "ctfhub-init" / "team-photos", REPO / "site" / "team-photos")  # <pseudo en minuscules>.jpg|jpeg|png|webp (ex. dmod.jpg)
TEAM = "z3n_"
EVENT = "Togo Cyber Arena 2026"
EVENT_SHORT = "NCTF26"
EVENT_LONG = "National CTF du Togo"
REPO_URL = "https://github.com/H1v3-lab/togo-cyber-arena-2026-writeups"
# Membres de l'équipe (section « L'équipe » de l'accueil). Un lien vide n'est pas affiché.
MEMBERS = [
    {"name": "Dmod", "real": "Dominique-Savio SAKOI", "role": "Capitaine", "github": "https://github.com/H1v3-lab", "site": "https://links.sakoi-cyber.me/", "linkedin": "https://www.linkedin.com/in/dominique-savio-sakoi-b607b333a"},
    {"name": "SxY", "real": "Mawunyo Jean-Marie A. AYAYI", "role": "Membre", "github": "https://github.com/SYJohnm", "site": "", "linkedin": "https://www.linkedin.com/in/mawunyo-jean-marie-ayayi-ayayi-5ab78a2b4/"},
    {"name": "L4dy_1n_bl4ck", "real": "Audrey BATCHATI", "role": "Membre", "github": "https://github.com/audy04", "site": "https://audy04.github.io/", "linkedin": "https://www.linkedin.com/in/audrey-batchati-361b05266/"},
    {"name": "3ch0", "real": "Loukouman KERIM", "role": "Membre", "github": "https://github.com/3ch02", "site": "https://3ch02.github.io/", "linkedin": "https://www.linkedin.com/in/loukouman-kerim"},
]
HLJS = "https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"
GFONT = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&display=swap"

CSS = """\
@font-face{font-family:"IBM Plex Sans";font-weight:400;font-display:swap;src:url("fonts/ibm-plex-sans-latin-400-normal.woff2") format("woff2")}
@font-face{font-family:"IBM Plex Sans";font-weight:500;font-display:swap;src:url("fonts/ibm-plex-sans-latin-500-normal.woff2") format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:400;font-display:swap;src:url("fonts/ibm-plex-mono-latin-400-normal.woff2") format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:500;font-display:swap;src:url("fonts/ibm-plex-mono-latin-500-normal.woff2") format("woff2")}
@font-face{font-family:"Noto Serif";font-weight:400;font-display:swap;src:url("fonts/noto-serif-latin-400-normal.woff2") format("woff2")}
@font-face{font-family:"Noto Serif";font-weight:500;font-display:swap;src:url("fonts/noto-serif-latin-500-normal.woff2") format("woff2")}
:root{
 color-scheme:light;
 --bg:#f3eee5;--bg2:#ebe4d7;--card:#fdfbf7;--inset:#ece5d8;--code:#fbf8f1;
 --line:rgba(31,27,22,.11);--line2:rgba(31,27,22,.22);
 --text:#1c1814;--text2:#51483d;--muted:#6f6659;
 --gold:#f0b400;--gold-ink:#1c1814;--link:#0a6a4d;--mark:rgba(240,180,0,.38);
 --cl:.50;--cc:.15;--fx:28,24,20;
 --s-kw:#a2264b;--s-str:#0a6a4d;--s-num:#9a5b00;--s-com:#8a8174;--s-fn:#2c55a8;
 --shadow:0 1px 0 rgba(31,27,22,.05),0 18px 40px -24px rgba(31,27,22,.45);
 --display:"Bricolage Grotesque","IBM Plex Sans",system-ui,sans-serif;
 --sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace;
 --serif:"Noto Serif",Palatino,Georgia,serif;
 --bar:56px}
:root[data-theme="dark"]{
 color-scheme:dark;
 --bg:#0c0d0a;--bg2:#11120e;--card:#161712;--inset:#1c1d17;--code:#121310;
 --line:rgba(236,231,218,.10);--line2:rgba(236,231,218,.22);
 --text:#ece7da;--text2:#b9b3a4;--muted:#8d8879;
 --gold:#ffce00;--gold-ink:#14140f;--link:#ffd84a;--mark:rgba(255,206,0,.30);
 --cl:.80;--cc:.14;--fx:236,231,218;
 --s-kw:#ff7d9c;--s-str:#8fd9a8;--s-num:#ffc46b;--s-com:#7d7869;--s-fn:#8db4ff;
 --shadow:0 1px 0 rgba(0,0,0,.4),0 22px 44px -22px rgba(0,0,0,.85)}
.hu{--c:oklch(var(--cl) var(--cc) var(--h));--c-soft:oklch(var(--cl) var(--cc) var(--h) / .13)}
*{box-sizing:border-box}
*{scrollbar-width:thin;scrollbar-color:var(--line2) transparent}
::-webkit-scrollbar{width:9px;height:9px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:var(--line2);border-radius:8px}
::-webkit-scrollbar-thumb:hover{background:var(--muted)}
::-webkit-scrollbar-corner{background:transparent}
html{scroll-behavior:smooth;scroll-padding-top:calc(var(--bar) + 20px);-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:400 15.5px/1.6 var(--sans);overflow-x:hidden;
 -webkit-font-smoothing:antialiased;transition:background-color .35s,color .35s}
a{color:inherit;text-decoration:none}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}
:focus-visible{outline:2px solid var(--gold);outline-offset:2px;border-radius:4px}
::selection{background:var(--gold);color:var(--gold-ink)}
h1,h2,h3,h4{margin:0;font-family:var(--display);font-weight:700;letter-spacing:-.02em}
svg{display:block}
[hidden]{display:none!important}
@view-transition{navigation:auto}
::view-transition-old(root),::view-transition-new(root){animation-duration:.22s}
.vt-theme::view-transition-old(root){animation:none}
.vt-theme::view-transition-new(root){animation:reveal .55s cubic-bezier(.2,.8,.2,1)}
@keyframes reveal{from{clip-path:circle(0 at var(--tx,100%) var(--ty,0))}to{clip-path:circle(150vmax at var(--tx,100%) var(--ty,0))}}

/* ---------- barre du haut ---------- */
.top{position:sticky;top:0;z-index:40;height:var(--bar);display:flex;align-items:center;gap:10px;padding:0 20px;
 background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);
 border-bottom:1px solid var(--line);view-transition-name:top}
.wm{font:800 22px/1 var(--display);letter-spacing:-.03em;display:flex;align-items:baseline}
.wm i{font-style:normal;color:var(--gold);animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.wm-sub{font:400 11.5px/1 var(--mono);color:var(--muted);letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.top .sp{flex:1}
.ib{height:36px;min-width:36px;display:inline-flex;align-items:center;justify-content:center;gap:8px;border-radius:9px;
 border:1px solid var(--line);color:var(--text2);transition:background .2s,color .2s,border-color .2s,transform .2s}
.ib:hover{background:var(--card);color:var(--text);border-color:var(--line2)}
.ib:active{transform:scale(.94)}
.ib svg{width:17px;height:17px}
.ib.find{padding:0 10px 0 12px;font:400 13px/1 var(--sans);color:var(--muted)}
.ib.find kbd{font:500 11px/1 var(--mono);border:1px solid var(--line2);border-radius:5px;padding:3px 5px;color:var(--text2)}
.ib .moon{display:none}[data-theme="dark"] .ib .moon{display:block}[data-theme="dark"] .ib .sun{display:none}
.ib.menu{display:none}
.prog{position:fixed;top:0;left:0;right:0;height:3px;z-index:60;background:var(--gold);transform-origin:0 50%;transform:scaleX(0);pointer-events:none}

/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;border-bottom:1px solid var(--line);isolation:isolate}
.hero canvas{position:absolute;inset:0;width:100%;height:100%;z-index:-1;
 -webkit-mask-image:linear-gradient(100deg,transparent 0,rgba(0,0,0,.35) 38%,#000 78%);mask-image:linear-gradient(100deg,transparent 0,rgba(0,0,0,.35) 38%,#000 78%)}
.hero-in{max-width:1240px;margin:0 auto;padding:clamp(44px,8vw,104px) 24px clamp(34px,5vw,60px);position:relative}
.kicker{display:inline-flex;align-items:center;gap:10px;font:500 12px/1.3 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--text2)}
.kicker b{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--gold);box-shadow:0 0 0 0 var(--gold);animation:ping 2.2s infinite}
@keyframes ping{0%{box-shadow:0 0 0 0 color-mix(in srgb,var(--gold) 70%,transparent)}80%,100%{box-shadow:0 0 0 10px transparent}}
.hero h1{font-size:clamp(44px,9.2vw,128px);line-height:.92;font-weight:700;letter-spacing:-.035em;margin:20px 0 22px}
.hero h1 .ln{display:block;overflow:hidden;padding-bottom:.08em}
.hero h1 .ln>span{display:inline-block}
.js .hero h1 .ln>span{transform:translateY(105%);animation:rise .9s cubic-bezier(.2,.8,.2,1) forwards}
.js .hero h1 .ln:nth-child(2)>span{animation-delay:.09s}.js .hero h1 .ln:nth-child(3)>span{animation-delay:.18s}
@keyframes rise{to{transform:none}}
.hero h1 em{font-style:normal;color:var(--gold-ink);background:var(--gold);padding:0 .12em;margin-left:-.06em;border-radius:.08em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.lede{max-width:54ch;font-size:clamp(16px,1.5vw,19px);line-height:1.55;color:var(--text2);margin:0}
.lede strong{color:var(--text);font-weight:500}
.stamp{position:absolute;right:28px;top:clamp(30px,6vw,80px);width:clamp(104px,15vw,178px);aspect-ratio:1;color:var(--text)}
.stamp svg{width:100%;height:100%}
.stamp text{font:500 10.5px var(--mono);letter-spacing:.2em;fill:currentColor;text-transform:uppercase}
.stamp .one{position:absolute;inset:0;display:grid;place-items:center;font:800 clamp(42px,6.4vw,78px)/1 var(--display);letter-spacing:-.05em}
.stamp .one sup{font-size:.34em;letter-spacing:0;margin-left:.06em;color:var(--gold-ink);background:var(--gold);padding:.12em .3em;border-radius:.3em;transform:translateY(-.5em)}
.stamp .one span{display:flex;align-items:center}
@keyframes spin{to{transform:rotate(360deg)}}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin:clamp(30px,4.5vw,54px) 0 0;border-top:1px solid var(--line2)}
.stat{padding:16px 16px 0 0}
.stat+.stat{padding-left:18px;border-left:1px solid var(--line)}
.stat .v{font:800 clamp(30px,4.4vw,56px)/1 var(--display);letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.stat .l{margin-top:6px;font:400 11.5px/1.35 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}

/* ---------- index : répartition, filtres, cartes ---------- */
.wrap{max-width:1240px;margin:0 auto;padding:0 24px}
.dist{display:flex;gap:3px;height:38px;margin:30px 0 0}
.dist button{flex:var(--n) 1 0;min-width:10px;position:relative;border-radius:5px;background:var(--c);opacity:.86;transform-origin:50% 100%;
 transition:opacity .2s,transform .25s cubic-bezier(.2,.8,.2,1),flex-grow .45s cubic-bezier(.2,.8,.2,1),filter .2s}
.js .dist button{animation:grow .8s cubic-bezier(.2,.8,.2,1) backwards;animation-delay:calc(var(--i)*35ms + .25s)}
@keyframes grow{from{transform:scaleY(0)}}
.dist button:hover,.dist button.on{opacity:1;transform:scaleY(1.22)}
.dist.has-on button:not(.on){opacity:.28;filter:saturate(.4)}
.dist button span{position:absolute;left:50%;bottom:calc(100% + 12px);transform:translate(-50%,4px);white-space:nowrap;pointer-events:none;opacity:0;
 font:500 11.5px/1 var(--mono);padding:6px 8px;border-radius:6px;background:var(--text);color:var(--bg);transition:opacity .15s,transform .15s;z-index:5}
.dist button:hover span,.dist button:focus-visible span{opacity:1;transform:translate(-50%,0)}
.dist button:first-child span{left:0;transform:translate(0,4px)}.dist button:first-child:hover span{transform:none}
.dist button:last-child span{left:auto;right:0;transform:translate(0,4px)}.dist button:last-child:hover span{transform:none}
.tools{position:sticky;top:var(--bar);z-index:30;margin:18px 0 0;padding:14px 0 12px;background:color-mix(in srgb,var(--bg) 88%,transparent);
 backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.search{display:flex;align-items:center;gap:10px;height:50px;padding:0 14px;border:1px solid var(--line2);border-radius:12px;background:var(--card);
 transition:border-color .2s,box-shadow .2s}
.search:focus-within{border-color:var(--gold);box-shadow:0 0 0 4px var(--mark)}
.search svg{width:18px;height:18px;color:var(--muted);flex:none}
.search input{flex:1;min-width:0;border:0;outline:0;background:none;color:var(--text);font:400 16px/1 var(--sans)}
.search input::placeholder{color:var(--muted)}
.search input::-webkit-search-cancel-button{display:none}
.search .cnt{font:500 12px/1 var(--mono);color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums}
.search kbd{font:500 11px/1 var(--mono);border:1px solid var(--line2);border-radius:5px;padding:4px 6px;color:var(--text2)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip{display:inline-flex;align-items:center;gap:7px;height:30px;padding:0 11px;border-radius:99px;border:1px solid var(--line);
 font:500 12.5px/1 var(--mono);color:var(--text2);transition:background .2s,color .2s,border-color .2s,transform .15s}
.chip::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--c,var(--gold));transition:transform .2s}
.chip small{font:400 11px/1 var(--mono);color:var(--muted);transition:color .2s}
.chip:hover{border-color:var(--c,var(--line2));color:var(--text)}
.chip:hover::before{transform:scale(1.5)}
.chip:active{transform:scale(.95)}
.chip.on{background:var(--c,var(--text));border-color:var(--c,var(--text));color:var(--bg)}
.chip.on small{color:var(--bg);opacity:.75}
.chip.on::before{background:var(--bg)}
.chip.dice{margin-left:auto;border-style:dashed}
.chip.dice::before{display:none}
.chip.dice:hover svg{transform:rotate(180deg)}
.chip.dice svg{width:13px;height:13px;transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.phase{scroll-margin-top:190px}
.phase>.ph{display:flex;align-items:baseline;gap:12px;margin:46px 0 -8px;padding-bottom:10px;border-bottom:1px solid var(--line2);font:400 12px/1 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}
.phase>.ph b{font:700 15px/1 var(--display);letter-spacing:0;text-transform:none;color:var(--text)}
.side .ph{padding:16px 8px 8px;font:500 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.side .ph:first-child{padding-top:2px}
.sec{padding:34px 0 6px;scroll-margin-top:190px}
.sec-h{display:flex;align-items:baseline;gap:14px;margin-bottom:14px}
.sec-h h2{font-size:clamp(28px,3.4vw,44px);line-height:1;font-weight:700;letter-spacing:-.04em}
.sec-h h2::after{content:"_";color:var(--c)}
.sec-h .n{font:500 12.5px/1 var(--mono);color:var(--c);padding:5px 8px;border-radius:6px;background:var(--c-soft)}
.sec-h .rule{flex:1;height:1px;background:linear-gradient(90deg,var(--c),transparent);opacity:.5;align-self:center}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.card{position:relative;display:flex;flex-direction:column;gap:18px;min-height:132px;padding:14px 16px 13px;border-radius:12px;overflow:hidden;
 background:var(--card);border:1px solid var(--line);
 transition:transform .3s cubic-bezier(.2,.8,.2,1),border-color .25s,box-shadow .3s,opacity .5s}
.card::after{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--c);transform:scaleY(0);transform-origin:50% 100%;transition:transform .3s cubic-bezier(.2,.8,.2,1)}
.card:hover,.card:focus-visible{transform:translateY(-3px);border-color:var(--c);box-shadow:var(--shadow)}
.card:hover::after,.card:focus-visible::after{transform:none}
.card-top{display:flex;justify-content:space-between;align-items:center;font:400 11.5px/1 var(--mono);color:var(--muted);position:relative}
.card-top .tag{color:var(--c);letter-spacing:.06em;text-transform:uppercase;font-weight:500}
.card-name{font:700 19px/1.18 var(--display);letter-spacing:-.02em;overflow-wrap:anywhere;position:relative;flex:1}
.au{display:block;font:400 11.5px/1.5 var(--mono);letter-spacing:0;color:var(--muted);margin-bottom:3px}
.card-meta{display:flex;align-items:center;gap:8px;font:400 11.5px/1 var(--mono);color:var(--muted);position:relative}
.card-meta .arr{margin-left:auto;color:var(--c);font-size:16px;transform:translateX(-6px);opacity:0;transition:transform .3s cubic-bezier(.2,.8,.2,1),opacity .2s}
.card:hover .arr,.card:focus-visible .arr{transform:none;opacity:1}
.js [data-rv]{opacity:0;transform:translateY(14px)}
.js [data-rv].in{opacity:1;transform:none;transition:opacity .55s cubic-bezier(.2,.8,.2,1),transform .55s cubic-bezier(.2,.8,.2,1),border-color .25s,box-shadow .3s;transition-delay:0s}
.js .card[data-rv].in:hover{transform:translateY(-3px);transition-delay:0s}
.empty{padding:70px 0;text-align:center;color:var(--muted);font:400 14px/1.6 var(--mono)}
.empty b{display:block;font:800 40px/1 var(--display);color:var(--text);margin-bottom:10px;letter-spacing:-.04em}
.crew{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;margin-top:clamp(24px,3.2vw,38px);background:var(--line2);border:1px solid var(--line2)}
.mb{display:flex;align-items:center;gap:12px;min-width:0;padding:11px 12px;background:var(--bg)}
.mb-a{width:46px;height:46px;flex:none;object-fit:cover;display:grid;place-items:center;background:var(--inset);border:1px solid var(--line2);font:700 15px/1 var(--display);letter-spacing:-.02em;color:var(--text2)}
.mb.cap .mb-a{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold)}
.mb-b{min-width:0;display:flex;flex-direction:column;gap:5px}
.mb-n{font:700 15px/1.2 var(--display);letter-spacing:-.015em;overflow-wrap:anywhere}
.mb-p{display:flex;flex-wrap:wrap;align-items:center;gap:3px 8px;font:400 12px/1 var(--mono);color:var(--muted)}
.mb-p b{font:500 10px/1 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--gold-ink);background:var(--gold);padding:3px 5px}
.mb-l{display:flex;gap:1px;margin-left:-4px}
.mb-l a{display:grid;place-items:center;width:24px;height:24px;color:var(--text2);transition:background .2s,color .2s}
.mb-l a:hover{background:var(--text);color:var(--bg)}
.mb-l svg{width:14px;height:14px}
@media(max-width:1000px){.crew{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.crew{grid-template-columns:1fr}}
.foot{margin-top:64px;border-top:1px solid var(--line);padding:22px 0 40px;color:var(--muted);font:400 12.5px/1.6 var(--mono);display:flex;flex-wrap:wrap;gap:6px 22px;align-items:center}
.foot a{color:var(--text2);border-bottom:1px solid var(--line2);transition:color .2s,border-color .2s}
.foot a:hover{color:var(--text);border-color:var(--gold)}
.foot .sp{flex:1}

/* ---------- page writeup ---------- */
.shell{display:grid;grid-template-columns:264px minmax(0,1fr) 220px;max-width:1480px;margin:0 auto}
.side{position:sticky;top:var(--bar);height:calc(100vh - var(--bar));overflow-y:auto;padding:18px 10px 40px 14px;border-right:1px solid var(--line)}
.side details{border-bottom:1px solid var(--line)}
.side summary{list-style:none;display:flex;align-items:center;gap:9px;padding:9px 8px;cursor:pointer;border-radius:7px;
 font:500 12.5px/1 var(--mono);letter-spacing:.05em;text-transform:uppercase;color:var(--text2);transition:background .2s,color .2s}
.side summary::-webkit-details-marker{display:none}
.side summary::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--c);flex:none}
.side summary::after{content:"+";margin-left:auto;font-size:14px;color:var(--muted);transition:transform .25s}
.side details[open] summary::after{transform:rotate(45deg)}
.side summary:hover{background:var(--inset);color:var(--text)}
.side summary small{font:400 11px/1 var(--mono);color:var(--muted)}
.side .items{padding:2px 0 10px}
.side a{display:block;padding:5px 8px 5px 24px;border-radius:6px;font-size:13.5px;line-height:1.35;color:var(--text2);overflow-wrap:anywhere;
 transition:background .15s,color .15s,padding-left .2s}
.side a:hover{background:var(--inset);color:var(--text);padding-left:28px}
.side a.on{background:var(--c-soft);color:var(--text);font-weight:500;box-shadow:inset 3px 0 0 var(--c)}
.doc{min-width:0;padding:0 clamp(18px,4vw,56px) 80px}
.doc-in{max-width:780px;margin:0 auto}
.wh{padding:38px 0 26px;margin-bottom:30px;border-bottom:1px solid var(--line2);position:relative}
.wh::after{content:"";position:absolute;left:0;bottom:-1px;width:min(220px,50%);height:3px;background:var(--c);transform-origin:0 50%;animation:growx .9s cubic-bezier(.2,.8,.2,1) .15s backwards}
@keyframes growx{from{transform:scaleX(0)}}
.crumb{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font:400 12.5px/1 var(--mono);color:var(--muted)}
.crumb a{color:var(--text2);transition:color .2s}.crumb a:hover{color:var(--text)}
.crumb .tag{color:var(--c);font-weight:500;letter-spacing:.06em;text-transform:uppercase}
.wh h1{font-size:clamp(32px,5.6vw,62px);line-height:1;font-weight:700;letter-spacing:-.04em;margin:18px 0 16px;overflow-wrap:anywhere}
.wh h1 .au{font-size:13px;margin-bottom:10px}
.js .wh h1{animation:fadeup .7s cubic-bezier(.2,.8,.2,1) backwards}
@keyframes fadeup{from{opacity:0;transform:translateY(16px)}}
.meta{display:flex;flex-wrap:wrap;gap:6px 18px;font:400 12.5px/1.4 var(--mono);color:var(--muted)}
.meta b{font-weight:500;color:var(--text2)}
.md{font-size:16px;line-height:1.7;overflow-wrap:anywhere}
.md h1,.md h2,.md h3,.md h4{margin:38px 0 12px;line-height:1.18;scroll-margin-top:calc(var(--bar) + 20px)}
.md h1{font-size:26px}.md h2{font-size:25px}.md h3{font-size:19px}.md h4{font-size:16px}
.md h2{padding-top:18px;border-top:1px solid var(--line)}
.md :is(h1,h2,h3,h4) code{font-size:.78em;font-weight:500}
.md>:first-child{margin-top:0;padding-top:0;border-top:0;color:var(--text2);font-size:19px;font-weight:600}
.md p{margin:0 0 16px}
.md ul,.md ol{margin:0 0 16px;padding-left:24px}
.md li{margin:5px 0}.md li::marker{color:var(--c)}
.md strong{font-weight:500;color:var(--text)}
.md a{color:var(--link);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px;transition:text-decoration-color .2s}
.md a:hover{text-decoration-color:currentColor}
.md code{font:400 .86em/1.5 var(--mono);background:var(--inset);border-radius:5px;padding:2px 5px}
.md code.flag{background:var(--mark);color:var(--text);border:1px dashed var(--gold);cursor:copy;font-weight:500;transition:background .2s}
.md code.flag:hover{background:var(--gold);color:var(--gold-ink)}
.md code.flag.red,.md code.flag.red:hover{cursor:default;background:var(--inset);color:var(--muted);border-color:var(--line2)}
.meta a{border-bottom:1px solid var(--line2)}.meta a:hover{border-color:var(--gold)}
.cb{margin:0 0 20px;border:1px solid var(--line);border-radius:11px;background:var(--code);overflow:hidden;transition:border-color .25s}
.cb:hover{border-color:var(--line2)}
.cb-h{display:flex;align-items:center;gap:8px;height:34px;padding:0 6px 0 14px;border-bottom:1px solid var(--line);font:500 11px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.cb-h::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--c);opacity:.9}
.cb-h .sp{flex:1}
.cb-h .fn{text-transform:none;letter-spacing:0;color:var(--text2);font-size:12px}
.cb-h button,.cb-h a{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 8px;border-radius:6px;font:500 11px/1 var(--mono);letter-spacing:.04em;text-transform:none;color:var(--text2);transition:background .2s,color .2s}
.cb-h button:hover,.cb-h a:hover{background:var(--inset);color:var(--text)}
.cb-h button.ok{color:var(--gold-ink);background:var(--gold)}
.cb-h button svg,.cb-h a svg{width:13px;height:13px}
.md pre{margin:0;padding:14px 16px;overflow-x:auto;background:none}
.md pre code{display:block;width:max-content;min-width:100%;background:none;padding:0;border-radius:0;font-size:13px;line-height:1.6;overflow-wrap:normal;white-space:pre}
.hljs-keyword,.hljs-built_in,.hljs-literal,.hljs-selector-tag,.hljs-meta{color:var(--s-kw)}
.hljs-string,.hljs-regexp,.hljs-attr,.hljs-symbol{color:var(--s-str)}
.hljs-number,.hljs-variable,.hljs-template-variable{color:var(--s-num)}
.hljs-comment,.hljs-quote{color:var(--s-com);font-style:italic}
.hljs-title,.hljs-function,.hljs-section,.hljs-name,.hljs-type{color:var(--s-fn)}
.tw{overflow-x:auto;margin:0 0 20px;border:1px solid var(--line);border-radius:11px}
.md table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.5}
.md th,.md td{padding:8px 12px;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:normal}
.md tr:last-child td{border-bottom:0}
.md th{background:var(--inset);font:500 11.5px/1.4 var(--mono);letter-spacing:.05em;text-transform:uppercase;color:var(--text2)}
.md tbody tr{transition:background .15s}.md tbody tr:hover{background:var(--c-soft)}
.md blockquote{margin:0 0 16px;padding:10px 16px;border-left:3px solid var(--c);background:var(--c-soft);border-radius:0 9px 9px 0;color:var(--text2)}
.md blockquote>:last-child{margin-bottom:0}
.md hr{border:0;border-top:1px solid var(--line);margin:28px 0}
.md img{max-width:100%;border-radius:9px}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:54px}
.pn a{display:block;padding:14px 16px;border:1px solid var(--line);border-radius:12px;background:var(--card);min-width:0;
 transition:transform .3s cubic-bezier(.2,.8,.2,1),border-color .25s,box-shadow .3s}
.pn a:hover{transform:translateY(-3px);border-color:var(--c);box-shadow:var(--shadow)}
.pn a.nx{text-align:right;grid-column:2}
.pn small{display:block;font:400 11.5px/1 var(--mono);color:var(--muted);letter-spacing:.06em;text-transform:uppercase;margin-bottom:8px}
.pn small b{color:var(--c);font-weight:500}
.pn span{font:700 17px/1.2 var(--display);letter-spacing:-.02em;overflow-wrap:anywhere}
.toc{position:sticky;top:var(--bar);height:calc(100vh - var(--bar));overflow-y:auto;padding:42px 18px 40px 0}
.toc-t{font:500 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-bottom:12px;padding-left:13px}
.toc a{display:block;padding:5px 0 5px 12px;border-left:1px solid var(--line);font-size:13px;line-height:1.35;color:var(--muted);overflow-wrap:anywhere;transition:color .2s,border-color .2s}
.toc a.l3{padding-left:24px;font-size:12.5px}
.toc a:hover{color:var(--text)}
.toc a.on{color:var(--text);border-left:2px solid var(--c);padding-left:11px}
.toc a.l3.on{padding-left:23px}
.up{position:fixed;right:20px;bottom:20px;z-index:35;width:42px;height:42px;border-radius:50%;display:grid;place-items:center;
 background:var(--text);color:var(--bg);box-shadow:var(--shadow);opacity:0;transform:translateY(12px) scale(.9);pointer-events:none;transition:opacity .25s,transform .25s}
.up.show{opacity:1;transform:none;pointer-events:auto}
.up:hover{background:var(--gold);color:var(--gold-ink)}
.up svg{width:18px;height:18px}
.scrim{position:fixed;inset:0;z-index:44;background:rgba(0,0,0,.5);opacity:0;pointer-events:none;transition:opacity .25s}

/* ---------- palette de commandes ---------- */
.pal{position:fixed;inset:0;z-index:80;display:none;align-items:flex-start;justify-content:center;padding:12vh 16px 16px;background:rgba(8,8,6,.55);backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px)}
.pal.open{display:flex;animation:fade .16s}
@keyframes fade{from{opacity:0}}
.pal-box{width:min(620px,100%);max-height:70vh;display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line2);border-radius:14px;box-shadow:0 40px 80px -20px rgba(0,0,0,.6);overflow:hidden;animation:pop .22s cubic-bezier(.2,.8,.2,1)}
@keyframes pop{from{transform:translateY(-10px) scale(.98);opacity:0}}
.pal-in{display:flex;align-items:center;gap:10px;padding:0 16px;height:56px;border-bottom:1px solid var(--line)}
.pal-in svg{width:18px;height:18px;color:var(--muted);flex:none}
.pal-in input{flex:1;min-width:0;border:0;outline:0;background:none;color:var(--text);font:400 16px/1 var(--sans)}
.pal-in kbd,.pal-f kbd{font:500 11px/1 var(--mono);border:1px solid var(--line2);border-radius:5px;padding:3px 5px;color:var(--text2)}
.pal-l{overflow-y:auto;padding:6px}
.pal-l a{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:8px;font-size:14.5px;min-width:0}
.pal-l a .t{flex:1;min-width:0;overflow-wrap:anywhere}
.pal-l a .g{font:500 11px/1 var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--c);flex:none}
.pal-l a.sel{background:var(--inset)}
.pal-l a.sel .t{color:var(--text)}
.pal-l mark{background:var(--mark);color:inherit;border-radius:2px}
.pal-l .none{padding:26px 10px;text-align:center;color:var(--muted);font:400 13px/1.4 var(--mono)}
.pal-f{display:flex;gap:16px;padding:9px 16px;border-top:1px solid var(--line);font:400 11.5px/1 var(--mono);color:var(--muted);align-items:center;flex-wrap:wrap}
.toast{position:fixed;left:50%;bottom:26px;z-index:90;transform:translate(-50%,20px);opacity:0;pointer-events:none;padding:10px 14px;border-radius:9px;background:var(--text);color:var(--bg);font:500 12.5px/1 var(--mono);transition:opacity .2s,transform .25s cubic-bezier(.2,.8,.2,1)}
.toast.show{opacity:1;transform:translate(-50%,0)}

/* ---------- trait technique : angles vifs, filets fins, à-plats (pas d'ombre ni de survol flottant) ---------- */
*,*::before,*::after{border-radius:0!important}
.card:hover,.card:focus-visible,.js .card[data-rv].in:hover,.pn a:hover{transform:none;box-shadow:none}
.card,.pn a,.search,.cb,.tw{border-color:var(--line2)}
.chip{border-color:var(--line2)}

/* ---------- responsive ---------- */
@media(max-width:1180px){.shell{grid-template-columns:248px minmax(0,1fr)}.toc{display:none}}
@media(max-width:860px){
 .top{padding:0 12px;gap:8px}
 .ib.menu{display:inline-flex}
 .wm-sub{display:none}
 .ib.find{padding:0;}.ib.find span,.ib.find kbd{display:none}
 .shell{display:block}
 .side{position:fixed;left:0;top:0;bottom:0;height:auto;width:min(300px,86vw);z-index:45;background:var(--bg2);padding-top:18px;
  transform:translateX(-102%);transition:transform .32s cubic-bezier(.2,.8,.2,1);border-right:1px solid var(--line2)}
 .nav-open .side{transform:none}
 .nav-open .scrim{opacity:1;pointer-events:auto}
 .tools{position:static;backdrop-filter:none;-webkit-backdrop-filter:none;background:none}
 .search kbd{display:none}
 .stats{grid-template-columns:1fr 1fr}
 .stat:nth-child(3){padding-left:0;border-left:0}
 .stat:nth-child(n+3){margin-top:14px;border-top:1px solid var(--line)}
 .stamp{position:relative;right:auto;top:auto;margin:0 0 18px;width:96px}
 .hero-in,.wrap{padding-left:16px;padding-right:16px}
 .hero canvas{-webkit-mask-image:linear-gradient(180deg,#000 0,rgba(0,0,0,.2) 36%,transparent 60%);mask-image:linear-gradient(180deg,#000 0,rgba(0,0,0,.2) 36%,transparent 60%)}
 .grid{grid-template-columns:1fr}
 .card{min-height:0;gap:12px}
 .dist{height:30px;gap:2px}
 .chip.dice{margin-left:0}
 .md{font-size:15.5px}
 .pn{gap:8px;margin-top:40px}.pn a{padding:12px}.pn span{font-size:14px}.pn small{margin-bottom:6px}
 .sec{scroll-margin-top:70px}
}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{animation-duration:.001s!important;animation-delay:0s!important;transition-duration:.001s!important}
 html{scroll-behavior:auto}
 .stamp svg,.wm i,.kicker b{animation:none}
}
"""

JS = r"""
(function(){
'use strict';
var D=document,R=D.documentElement,root=R.dataset.root||'',W=window.WU||[],CATS=window.CATS||{};
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function $(s,c){return (c||D).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||D).querySelectorAll(s))}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function typing(e){var t=e.target;return t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.isContentEditable)}
var ICON={
 copy:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>',
 ok:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 dl:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>',
 find:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'
};

/* ---- toast + copie ---- */
var toastEl,toastT;
function toast(m){
 if(!toastEl){toastEl=D.createElement('div');toastEl.className='toast';toastEl.setAttribute('role','status');D.body.appendChild(toastEl)}
 toastEl.textContent=m;toastEl.classList.add('show');clearTimeout(toastT);toastT=setTimeout(function(){toastEl.classList.remove('show')},1500);
}
function copy(text){
 function fb(){try{var t=D.createElement('textarea');t.value=text;t.style.cssText='position:fixed;opacity:0';D.body.appendChild(t);t.select();var ok=D.execCommand('copy');t.remove();return ok}catch(e){return false}}
 if(navigator.clipboard&&navigator.clipboard.writeText){return navigator.clipboard.writeText(text).then(function(){return true},fb)}
 return Promise.resolve(fb());
}

/* ---- thème ---- */
var tb=$('[data-theme-toggle]');
function setTheme(n){R.dataset.theme=n;try{localStorage.setItem('z3n-theme',n)}catch(e){}D.dispatchEvent(new Event('themechange'))}
if(tb)tb.addEventListener('click',function(){
 var n=R.dataset.theme==='dark'?'light':'dark',r=tb.getBoundingClientRect();
 R.style.setProperty('--tx',(r.left+r.width/2)+'px');R.style.setProperty('--ty',(r.top+r.height/2)+'px');
 if(D.startViewTransition&&!reduce){R.classList.add('vt-theme');var t=D.startViewTransition(function(){setTheme(n)});t.finished.finally(function(){R.classList.remove('vt-theme')})}
 else setTheme(n);
});

/* ---- apparitions au scroll + compteurs ---- */
var rv=$$('[data-rv]');
if('IntersectionObserver' in window){
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -4% 0px'});
 rv.forEach(function(el){io.observe(el)});
}else rv.forEach(function(el){el.classList.add('in')});
$$('[data-count]').forEach(function(el){
 var to=+el.dataset.count,pre=el.dataset.pre||'',t0=null,dur=1400;
 if(reduce){el.textContent=pre+to.toLocaleString('fr-FR');return}
 el.textContent=pre+'0';
 function step(t){if(t0===null)t0=t;var p=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-p,4);el.textContent=pre+Math.round(to*e).toLocaleString('fr-FR');if(p<1)requestAnimationFrame(step)}
 setTimeout(function(){requestAnimationFrame(step)},350);
});

/* ---- palette de commandes (toutes pages) ---- */
var pal,palIn,palL,palSel=0,palRes=[];
function score(e,toks){var h=(e.s+' '+e.c+' '+(e.ph||'')).toLowerCase(),sc=0;for(var i=0;i<toks.length;i++){var k=h.indexOf(toks[i]);if(k<0)return -1;sc+=k===0?0:(e.c===toks[i]?1:2+k/100)}return sc}
function hl(s,toks){var out=esc(s);toks.forEach(function(t){if(!t)return;var re=new RegExp('('+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')(?![^<]*>)','ig');out=out.replace(re,'<mark>$1</mark>')});return out}
function palRender(){
 var q=palIn.value.trim().toLowerCase(),toks=q?q.split(/\s+/):[];
 palRes=W.map(function(e){return {e:e,sc:score(e,toks)}}).filter(function(x){return x.sc>=0});
 if(toks.length)palRes.sort(function(a,b){return a.sc-b.sc});
 palRes=palRes.slice(0,40).map(function(x){return x.e});
 if(palSel>=palRes.length)palSel=Math.max(0,palRes.length-1);
 palL.innerHTML=palRes.length?palRes.map(function(e,i){
  return '<a class="hu'+(i===palSel?' sel':'')+'" style="--h:'+(CATS[e.c]||0)+'" data-i="'+i+'" href="'+root+encodeURI(e.p||(e.c+'/'+e.s))+'.html"><span class="t">'+hl(e.s,toks)+'</span><span class="g">'+esc(e.c)+(e.ph?' · '+esc(e.ph):'')+'</span></a>'}).join('')
  :'<div class="none">Aucun writeup pour « '+esc(q)+' »</div>';
 var s=$('.sel',palL);if(s)s.scrollIntoView({block:'nearest'});
}
function palOpen(){
 if(!pal){
  pal=D.createElement('div');pal.className='pal';pal.setAttribute('role','dialog');pal.setAttribute('aria-modal','true');pal.setAttribute('aria-label','Rechercher un writeup');
  pal.innerHTML='<div class="pal-box"><div class="pal-in">'+ICON.find+'<input type="text" placeholder="Chercher un challenge, une catégorie, un auteur…" autocomplete="off" spellcheck="false" aria-label="Recherche"><kbd>esc</kbd></div><div class="pal-l"></div><div class="pal-f"><span><kbd>↑</kbd> <kbd>↓</kbd> naviguer</span><span><kbd>↵</kbd> ouvrir</span><span>'+W.length+' writeups</span></div></div>';
  D.body.appendChild(pal);palIn=$('input',pal);palL=$('.pal-l',pal);
  palIn.addEventListener('input',function(){palSel=0;palRender()});
  pal.addEventListener('mousedown',function(e){if(e.target===pal)palClose()});
  palL.addEventListener('mousemove',function(e){var a=e.target.closest('a');if(a&&+a.dataset.i!==palSel){palSel=+a.dataset.i;$$('a',palL).forEach(function(x,i){x.classList.toggle('sel',i===palSel)})}});
  palIn.addEventListener('keydown',function(e){
   if(e.key==='ArrowDown'){e.preventDefault();palSel=Math.min(palRes.length-1,palSel+1);palRender()}
   else if(e.key==='ArrowUp'){e.preventDefault();palSel=Math.max(0,palSel-1);palRender()}
   else if(e.key==='Enter'){var a=$('.sel',palL);if(a)location.href=a.href}
  });
 }
 pal.classList.add('open');palIn.value='';palSel=0;palRender();palIn.focus();
}
function palClose(){if(pal)pal.classList.remove('open')}
$$('[data-find]').forEach(function(b){b.addEventListener('click',palOpen)});
var inlineSearch=$('#q');
D.addEventListener('keydown',function(e){
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();pal&&pal.classList.contains('open')?palClose():palOpen();return}
 if(e.key==='Escape'){if(pal&&pal.classList.contains('open')){palClose();return}R.classList.remove('nav-open')}
 if(e.key==='/'&&!typing(e)&&!e.ctrlKey&&!e.metaKey){e.preventDefault();if(inlineSearch){inlineSearch.focus();inlineSearch.select()}else palOpen()}
});

/* ---- index : recherche + filtres ---- */
if(inlineSearch){
 var cards=$$('.card'),secs=$$('.sec'),chips=$$('[data-cat]'),dist=$('.dist'),cnt=$('.cnt'),empty=$('.empty'),cat='';
 function apply(push){
  var toks=inlineSearch.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
  cards.forEach(function(c){
   var ok=(!cat||c.dataset.c===cat);
   if(ok&&toks.length){var h=c.dataset.s+' '+c.dataset.c;for(var i=0;i<toks.length;i++)if(h.indexOf(toks[i])<0){ok=false;break}}
   c.hidden=!ok;if(ok)n++;
  });
  secs.forEach(function(s){s.hidden=!$('.card:not([hidden])',s)});
  $$('.phase').forEach(function(s){s.hidden=!$('.card:not([hidden])',s)});
  chips.forEach(function(b){var on=b.dataset.cat===cat;b.classList.toggle('on',on);if(b.hasAttribute('aria-pressed'))b.setAttribute('aria-pressed',on)});
  if(dist)dist.classList.toggle('has-on',!!cat);
  cnt.textContent=n===cards.length?n+' writeups':n+' / '+cards.length;
  empty.hidden=n>0;
  if(push){try{history.replaceState(null,'',cat?'#'+cat:location.pathname+location.search)}catch(e){}}
 }
 function setCat(c,scroll){cat=(c&&CATS.hasOwnProperty(c))?c:'';apply(true);
  if(scroll){var t=$('.tools');if(t&&t.getBoundingClientRect().top>80)t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}}
 chips.forEach(function(b){b.addEventListener('click',function(){setCat(b.dataset.cat===cat?'':b.dataset.cat,b.parentNode===dist)})});
 inlineSearch.addEventListener('input',function(){apply(false)});
 inlineSearch.addEventListener('keydown',function(e){
  if(e.key==='Escape'){if(inlineSearch.value){inlineSearch.value='';apply(false)}else inlineSearch.blur()}
  if(e.key==='Enter'){var f=$('.card:not([hidden])');if(f)location.href=f.href}
 });
 var dice=$('[data-random]');
 if(dice)dice.addEventListener('click',function(){var v=cards.filter(function(c){return !c.hidden});if(!v.length)v=cards;location.href=v[Math.floor(Math.random()*v.length)].href});
 var h0=decodeURIComponent(location.hash.slice(1));
 if(h0&&CATS.hasOwnProperty(h0)){cat=h0}
 apply(false);
 window.addEventListener('hashchange',function(){var h=decodeURIComponent(location.hash.slice(1));if(h!==cat){cat=CATS.hasOwnProperty(h)?h:'';apply(false)}});
 /* halo qui suit le pointeur sur les cartes */
 D.addEventListener('pointermove',function(e){var c=e.target.closest&&e.target.closest('.card');if(!c)return;var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')},{passive:true});
}

/* ---- hero : champ d'octets vivant ---- */
var cv=$('#fx');
if(cv&&cv.getContext){(function(){
 var ctx=cv.getContext('2d'),HEX='0123456789abcdef',CW=27,CH=21,w=0,h=0,cols=0,rows=0,cells=[],px=-9999,py=-9999,run=false,last=0,fx='28,24,20',L=.5,names=Object.keys(CATS);
 function b(){return HEX[Math.random()*16|0]+HEX[Math.random()*16|0]}
 function vars(){var cs=getComputedStyle(R);fx=cs.getPropertyValue('--fx').trim()||fx;L=parseFloat(cs.getPropertyValue('--cl'))||.5}
 function size(){
  var r=cv.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);w=r.width;h=r.height;
  cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
  cols=Math.ceil(w/CW)+1;rows=Math.ceil(h/CH)+1;cells=[];
  for(var i=0;i<cols*rows;i++)cells.push({t:b(),f:0,hue:-1,life:0});
 }
 function plant(){
  if(!names.length)return;var n=names[Math.random()*names.length|0],word=(n+'  ').toUpperCase(),len=Math.ceil(n.length/2);
  var minC=Math.floor(cols*.3),c0=minC+(Math.random()*Math.max(1,cols-minC-len)|0),r0=Math.random()*rows|0;
  for(var k=0;k<len;k++){var c=cells[r0*cols+c0+k];if(!c)continue;c.t=word.substr(k*2,2);c.hue=CATS[n];c.life=70+k*4;c.f=1}
 }
 function draw(){
  ctx.clearRect(0,0,w,h);ctx.font='500 12px "IBM Plex Mono",ui-monospace,monospace';ctx.textBaseline='top';
  for(var r=0;r<rows;r++)for(var c=0;c<cols;c++){
   var cell=cells[r*cols+c],x=c*CW,y=r*CH+4,dx=x+9-px,dy=y+6-py,d=dx*dx+dy*dy,prox=d<26000?1-d/26000:0;
   if(cell.hue>=0){ctx.fillStyle='oklch('+L+' .17 '+cell.hue+' / '+Math.min(1,cell.life/22)+')'}
   else{var a=.085+cell.f*.4+prox*.6;ctx.fillStyle='rgba('+fx+','+Math.min(.92,a).toFixed(3)+')'}
   ctx.fillText(cell.t,x,y);
  }
 }
 function step(){
  var n=Math.max(4,cells.length*.012|0);
  for(var i=0;i<n;i++){var c=cells[Math.random()*cells.length|0];if(c.hue<0){c.t=b();c.f=1}}
  for(var j=0;j<cells.length;j++){var k=cells[j];if(k.f>0)k.f=Math.max(0,k.f-.07);if(k.hue>=0&&--k.life<=0){k.hue=-1;k.t=b();k.f=.8}}
  if(Math.random()<.085)plant();
  /* le pointeur réécrit les octets qu'il survole */
  if(px>-999){var pc=Math.round((px-9)/CW),pr=Math.round((py-6)/CH),t=cells[pr*cols+pc];if(t&&t.hue<0&&pc>=0&&pc<cols){t.t=b();t.f=1}}
 }
 function loop(t){if(!run)return;if(t-last>62){last=t;step();draw()}requestAnimationFrame(loop)}
 function start(){if(run||reduce)return;run=true;requestAnimationFrame(loop)}
 function stop(){run=false}
 vars();size();for(var i=0;i<3;i++)plant();draw();
 var hero=cv.parentNode;
 hero.addEventListener('pointermove',function(e){var r=cv.getBoundingClientRect();px=e.clientX-r.left;py=e.clientY-r.top},{passive:true});
 hero.addEventListener('pointerleave',function(){px=py=-9999});
 var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){size();draw()},120)});
 D.addEventListener('themechange',function(){vars();draw()});
 D.addEventListener('visibilitychange',function(){D.hidden?stop():start()});
 if('IntersectionObserver' in window)new IntersectionObserver(function(es){es[0].isIntersecting?start():stop()}).observe(cv);else start();
 if(D.fonts&&D.fonts.ready)D.fonts.ready.then(draw);
})()}

/* ---- page writeup ---- */
var md=$('.md');
if(md){
 /* blocs de code : en-tête, langage, bouton copier */
 $$('pre',md).forEach(function(pre){
  var code=$('code',pre),m=code&&/language-([\w+-]+)/.exec(code.className),lang=m?m[1]:'texte';
  var box=D.createElement('div');box.className='cb';
  var hd=D.createElement('div');hd.className='cb-h';
  var file=pre.dataset.file,href=pre.dataset.href;
  hd.innerHTML='<span'+(file?' class="fn"':'')+'>'+esc(file||lang)+'</span><span class="sp"></span>'+(href?'<a href="'+esc(href)+'" download>'+ICON.dl+'<span>télécharger</span></a>':'')+'<button type="button" aria-label="Copier le bloc de code">'+ICON.copy+'<span>copier</span></button>';
  pre.parentNode.insertBefore(box,pre);box.appendChild(hd);box.appendChild(pre);
  var btn=$('button',hd);
  btn.addEventListener('click',function(){copy((code||pre).textContent.replace(/\n$/,'')).then(function(ok){
   btn.classList.add('ok');btn.innerHTML=(ok?ICON.ok:ICON.copy)+'<span>'+(ok?'copié':'échec')+'</span>';
   setTimeout(function(){btn.classList.remove('ok');btn.innerHTML=ICON.copy+'<span>copier</span>'},1400)})});
  if(m&&window.hljs){try{window.hljs.highlightElement(code)}catch(e){}}
 });
 /* flags en ligne : mis en avant, clic = copie */
 $$('code',md).forEach(function(c){
  if(c.parentNode.tagName==='PRE')return;
  if(/^[A-Za-z0-9_]{2,12}\{[^{}\s]+\}$/.test(c.textContent)){c.classList.add('flag');if(/\{REDACTED\}$/.test(c.textContent)){c.classList.add('red');c.title='Flag masqué';return}c.title='Cliquer pour copier';c.tabIndex=0;c.setAttribute('role','button');
   var go=function(){copy(c.textContent).then(function(ok){toast(ok?'Flag copié':'Copie impossible')})};
   c.addEventListener('click',go);c.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}})}
 });
 /* sommaire + scrollspy */
 var toc=$('.toc'),heads=$$('h2,h3',md).filter(function(h){return h!==md.firstElementChild});
 if(toc&&heads.length>=2){
  var links=heads.map(function(h,i){h.id=h.id||'s'+(i+1);var a=D.createElement('a');a.href='#'+h.id;a.textContent=h.textContent;if(h.tagName==='H3')a.className='l3';toc.appendChild(a);return a});
  var spy=function(){var y=window.scrollY+120,k=-1;for(var i=0;i<heads.length;i++){if(heads[i].getBoundingClientRect().top+window.scrollY<=y)k=i;else break}
   if(window.innerHeight+window.scrollY>=D.documentElement.scrollHeight-4)k=heads.length-1;
   links.forEach(function(a,i){a.classList.toggle('on',i===k)})};
  spy();window.addEventListener('scroll',function(){requestAnimationFrame(spy)},{passive:true});
 }else if(toc){toc.style.visibility='hidden'}
 /* progression de lecture + retour en haut */
 var prog=$('.prog'),up=$('.up'),tick=false;
 function onScroll(){tick=false;var max=D.documentElement.scrollHeight-window.innerHeight,p=max>0?Math.min(1,window.scrollY/max):0;
  if(prog)prog.style.transform='scaleX('+p+')';if(up)up.classList.toggle('show',window.scrollY>700)}
 window.addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
 if(up)up.addEventListener('click',function(){window.scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
 /* tiroir de navigation (mobile) */
 var mb=$('[data-menu]'),sc=$('.scrim');
 if(mb)mb.addEventListener('click',function(){R.classList.toggle('nav-open')});
 if(sc)sc.addEventListener('click',function(){R.classList.remove('nav-open')});
 var on=$('.side a.on');if(on&&on.scrollIntoView){var sd=$('.side');if(sd)sd.scrollTop=Math.max(0,on.offsetTop-sd.clientHeight/2)}
 /* j / k : writeup suivant / précédent */
 D.addEventListener('keydown',function(e){
  if(typing(e)||e.ctrlKey||e.metaKey||e.altKey||(pal&&pal.classList.contains('open')))return;
  var a=e.key==='j'?$('.pn .nx'):e.key==='k'?$('.pn .pv'):null;if(a)location.href=a.href;
 });
}
})();
"""

# Posé dans <head> avant le CSS : fixe le thème sans flash, marque la présence de JS.
HEAD_JS = (
    "(function(){var r=document.documentElement,t=null;try{t=localStorage.getItem('z3n-theme')}catch(e){}"
    "if(t!=='dark'&&t!=='light')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
    "r.dataset.theme=t;r.classList.add('js')})()"
)

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='7' fill='%230c0d0a'/%3E"
    "%3Ctext x='5' y='22' font-family='monospace' font-weight='700' font-size='17' fill='%23ece7da'%3Ez%3C/text%3E"
    "%3Crect x='16' y='20' width='11' height='3.5' fill='%23ffce00'/%3E%3C/svg%3E"
)

I_FIND = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'
I_SUN = '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
I_MOON = '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
I_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h10"/></svg>'
I_GIT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.52 2.34 1.08 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.64 0 0 .84-.27 2.75 1.02a9.6 9.6 0 0 1 5 0c1.91-1.29 2.75-1.02 2.75-1.02.55 1.37.2 2.39.1 2.64.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 4.68-4.57 4.93.36.31.68.92.68 1.85v2.74c0 .27.18.58.69.48A10 10 0 0 0 12 2z"/></svg>'
I_WEB = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.500-4-5.600-4-9s1.400-6.500 4-9z"/></svg>'
I_IN = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4V21H3zM9.5 9.75h3.8v1.6h.06c.53-.95 1.83-1.95 3.76-1.95 4.02 0 4.76 2.5 4.76 5.76V21h-4v-5.2c0-1.240-.02-2.840-1.84-2.840-1.840 0-2.120 1.360-2.120 2.750V21h-4z"/></svg>'
I_UP ='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M6 11l6-6 6 6"/></svg>'
I_DICE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 3h5v5M4 20L21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/></svg>'


def esc(s):
    return html.escape(str(s), quote=True)


FLAG_RE = re.compile(r"NCTF\{[^}]*\}")
FLAG_RE_B = re.compile(rb"NCTF\{[^}]*\}")
SKIP_DIRS = {"docs", "scripts", "prequals", "site", ".git", ".github"}  # dossiers du dépôt qui ne sont pas des catégories de la finale
# phase -> (libellé, préfixe du chemin publié). Une phase sans writeup est absente du site (dormante).
PHASES = {"finale": ("Finale", ""), "prequals": ("Présélection", "prequals/")}
LANGS = {"py": "python", "sage": "python", "sh": "bash", "bash": "bash", "zsh": "bash", "js": "javascript", "mjs": "javascript",
         "ts": "typescript", "c": "c", "h": "c", "cpp": "cpp", "rb": "ruby", "go": "go", "rs": "rust", "java": "java",
         "php": "php", "sql": "sql", "json": "json", "yml": "yaml", "yaml": "yaml", "pl": "perl", "ps1": "powershell"}


def redact(text):
    """Masque tout flag : rien de publié (HTML, scripts joints) ne doit contenir un vrai NCTF{...}. Idempotent."""
    return FLAG_RE.sub("NCTF{REDACTED}", text)


def redact_bytes(data):
    """Fichiers joints (scripts) : on épargne les NCTF{ dont le « contenu » contient une quote ou un saut de
    ligne — c'est du code ("NCTF{" + x + "}"), pas un flag ; le masquer casserait le script."""
    return FLAG_RE_B.sub(lambda m: m.group(0) if re.search(rb"[\"'\n]", m.group(0)) else b"NCTF{REDACTED}", data)


def safe(part):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", part).strip("-.") or "x"


def entry(md, phase):
    cat, slug = md.parent.name, md.stem
    text = redact(md.read_text())
    # le titre = le slug (nom canonique du challenge, identique à la plateforme) :
    # fiable et sans fuite, contrairement au premier titre du corps.
    # Du corps on ne tire que des NOMBRES (temps de lecture, blocs de code).
    words = len(re.findall(r"\w+", text))
    path = f"{PHASES[phase][1]}{cat}/{slug}"  # chemin publié depuis docs/, sans .html
    return {
        "slug": slug, "cat": cat, "title": slug, "md": text, "phase": phase,
        "path": path, "root": "../" * path.count("/"),  # retour à docs/ : dépend de la profondeur de la page
        "words": words, "mins": max(1, round(words / 220)),
        "blocks": len(re.findall(r"^```", text, flags=re.M)) // 2,
    }


def collect():
    """{phase: {catégorie: [entrées]}} — finale : REPO/<cat>/<slug>.md ; présélection : REPO/prequals/<cat>/<slug>.md."""
    phases = {"finale": {}, "prequals": {}}
    for md in sorted(REPO.glob("*/*.md")):
        if md.parent.name not in SKIP_DIRS:
            phases["finale"].setdefault(md.parent.name, []).append(entry(md, "finale"))
    for md in sorted(REPO.glob("prequals/*/*.md")):
        phases["prequals"].setdefault(md.parent.name, []).append(entry(md, "prequals"))
    for cats in phases.values():
        for cat in cats:
            cats[cat].sort(key=lambda e: e["title"].lower())
    return {ph: dict(sorted(cats.items())) for ph, cats in phases.items() if cats}


def hues(names):
    """Une teinte par catégorie, réparties sur le cercle et entrelacées pour que les voisines contrastent."""
    n = len(names)
    step = next((s for s in (7, 5, 3, 2, 1) if n % s), 1)
    return {cat: round(((i * step) % n) * 360 / n + 25) % 360 for i, cat in enumerate(names)}


def title_html(slug):
    """Le slug tel quel ; si « auteur--nom », l'auteur passe en petite ligne au-dessus (présentation seule)."""
    if "--" in slug:
        au, name = slug.split("--", 1)
        return f'<span class="au">{esc(au)}--</span>{esc(name)}'
    return esc(slug)


def topbar(root, with_menu):
    menu = f'<button class="ib menu" type="button" data-menu aria-label="Ouvrir la navigation">{I_MENU}</button>' if with_menu else ""
    return (
        f'<header class="top">{menu}'
        f'<a class="wm" href="{root}index.html" aria-label="{TEAM} — accueil">z3n<i>_</i></a>'
        f'<span class="wm-sub">{EVENT_SHORT} · writeups</span><span class="sp"></span>'
        f'<button class="ib find" type="button" data-find aria-label="Rechercher">{I_FIND}<span>Rechercher</span><kbd>Ctrl K</kbd></button>'
        f'<button class="ib" type="button" data-theme-toggle aria-label="Basculer clair / sombre">{I_SUN}{I_MOON}</button>'
        f'<a class="ib" href="{REPO_URL}" aria-label="Code source sur GitHub">{I_GIT}</a>'
        f'</header>'
    )


def page(title, desc, root, body, extra_scripts=""):
    return f"""<!doctype html>
<html lang="fr" data-root="{root}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0c0d0a">
<link rel="icon" href="{FAVICON}">
<script>{HEAD_JS}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{GFONT}">
<link rel="stylesheet" href="{root}assets/style.css">
</head><body>
{body}
<script defer src="{root}assets/data.js"></script>
{extra_scripts}<script defer src="{root}assets/app.js"></script>
</body></html>
"""


def sidebar(phases, hue, cur):
    """Nav complète (toutes phases). Les liens partent de la racine du site : root + chemin publié."""
    root = cur["root"]
    out = ['<nav class="side" aria-label="Tous les writeups">']
    for ph, cats in phases.items():
        if len(phases) > 1:
            out.append(f'<div class="ph">{PHASES[ph][0]}</div>')
        for cat, items in cats.items():
            op = " open" if (cur["phase"], cur["cat"]) == (ph, cat) else ""
            out.append(f'<details class="hu" style="--h:{hue[cat]}"{op}><summary>{esc(cat)} <small>{len(items)}</small></summary><div class="items">')
            for e in items:
                on = ' class="on" aria-current="page"' if e is cur else ""
                out.append(f'<a{on} href="{root}{e["path"]}.html">{esc(e["title"])}</a>')
            out.append("</div></details>")
    out.append("</nav>")
    return "\n".join(out)


def render_md(text):
    out = markdown.markdown(text, extensions=["fenced_code", "tables", "sane_lists", "attr_list"])
    # tableaux larges : défilement interne plutôt que débordement de page
    return out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")


def attach_scripts(e):
    """Scripts joints : REPO/scripts/<chemin publié>/* (finale : scripts/<cat>/<slug>/, présélection :
    scripts/prequals/<cat>/<slug>/) → copie brute masquée dans docs/<chemin publié>/
    (téléchargeable) + section « Script joint » rendue en bloc de code. Renvoie le HTML de la section."""
    src = REPO / "scripts" / e["path"]
    if not src.is_dir():
        return "", 0
    out, n = [], 0
    for f in sorted(p for p in src.iterdir() if p.is_file()):
        raw = redact_bytes(f.read_bytes())
        name = safe(f.name)
        dst = DOCS / e["path"] / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(raw)
        href = f'{e["slug"]}/{name}'
        n += 1
        try:
            code = raw.decode("utf-8")
        except UnicodeDecodeError:
            out.append(f'<p><a href="{esc(href)}" download>{esc(name)}</a> (binaire)</p>')
            continue
        lang = LANGS.get(name.rsplit(".", 1)[-1].lower(), "")
        cls = f' class="language-{lang}"' if lang else ""
        out.append(f'<pre data-file="{esc(name)}" data-href="{esc(href)}"><code{cls}>{html.escape(code, quote=False)}</code></pre>')
    if not n:
        return "", 0
    return f'<h2 id="script-joint">Script{"s" if n > 1 else ""} joint{"s" if n > 1 else ""}</h2>' + "".join(out), n


def crew():
    """Bandeau d'équipe du hero : photo (ou initiales), nom, @pseudo, liens — seuls les liens renseignés sortent."""
    kinds = (("github", "GitHub", I_GIT), ("site", "Portfolio", I_WEB), ("linkedin", "LinkedIn", I_IN))
    out = [f'<div class="crew" id="equipe" role="list" aria-label="L’équipe {TEAM}">']
    for m in MEMBERS:
        real = m.get("real") or m["name"]
        links = "".join(
            f'<a href="{esc(m[k])}" target="_blank" rel="noopener me" aria-label="{label} de {esc(real)}" title="{label}">{icon}</a>'
            for k, label, icon in kinds if m.get(k)
        )
        is_cap = m["role"] == "Capitaine"
        key = safe(m["name"]).lower()
        photo = next((f for ext in ("jpg", "jpeg", "png", "webp") if (f := PHOTOS_SRC / f"{key}.{ext}").is_file()), None)
        if photo:  # photo locale copiée dans le site (jamais de lien direct vers LinkedIn : ses URLs d'image expirent)
            dst = DOCS / "assets" / "team" / photo.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(photo, dst)
            avatar = f'<img class="mb-a" src="assets/team/{esc(photo.name)}" alt="" width="46" height="46">'
        else:  # pas de photo : initiales (prénom + nom)
            ini = [w[0] for w in re.split(r"[\s-]+", real) if w[:1].isalpha()]
            avatar = f'<span class="mb-a" aria-hidden="true">{esc((ini[0] + ini[-1]).upper() if ini else "?")}</span>'
        out.append(
            f'<div class="mb{" cap" if is_cap else ""}" role="listitem">{avatar}<div class="mb-b"><span class="mb-n">{esc(real)}</span>'
            f'<span class="mb-p">{"<b>Capitaine</b>" if is_cap else ""}<span>@{esc(m["name"])}</span>'
            + (f'<span class="mb-l">{links}</span>' if links else "") + "</span></div></div>"
        )
    out.append("</div>")
    return "".join(out)


def build_index(phases, hue, names):
    cats = phases.get("finale", {})  # le hero parle de la finale
    total = sum(len(v) for v in cats.values())
    everything = sum(len(v) for c in phases.values() for v in c.values())
    words = sum(e["words"] for c in phases.values() for v in c.values() for e in v)
    blocks = sum(e["blocks"] for v in cats.values() for e in v)
    ring = f"première place · {EVENT_SHORT} · {EVENT_LONG} · "
    hero = f"""<section class="hero"><canvas id="fx" aria-hidden="true"></canvas><div class="hero-in">
<div class="stamp" aria-hidden="true"><svg viewBox="0 0 200 200"><defs><path id="ring" d="M100,100 m-82,0 a82,82 0 1,1 164,0 a82,82 0 1,1 -164,0"/></defs>
<circle cx="100" cy="100" r="98" fill="var(--bg)" fill-opacity=".8" stroke="currentColor" stroke-opacity=".25"/><circle cx="100" cy="100" r="66" fill="none" stroke="currentColor" stroke-opacity=".25"/>
<text><textPath href="#ring" textLength="508">{esc(ring)}</textPath></text></svg><div class="one"><span>1<sup>er</sup></span></div></div>
<div class="kicker"><b></b>{EVENT_SHORT} · {EVENT_LONG} · finale</div>
<h1><span class="ln"><span>Premiers.</span></span><span class="ln"><span>Voici</span></span><span class="ln"><span><em>comment.</em></span></span></h1>
<p class="lede">L’équipe <strong>{TEAM}</strong> a terminé en tête de la finale du {EVENT_SHORT}. Voici les <strong>{total} challenges</strong> résolus, expliqués pas à pas : la faille, le raisonnement, l’exploit.</p>
{crew()}
<div class="stats">
<div class="stat"><div class="v" data-count="{total}">{total}</div><div class="l">writeups</div></div>
<div class="stat"><div class="v" data-count="{len(cats)}">{len(cats)}</div><div class="l">catégories</div></div>
<div class="stat"><div class="v" data-count="{blocks}">{blocks}</div><div class="l">blocs de code</div></div>
<div class="stat"><div class="v" data-count="1" data-pre="#">#1</div><div class="l">au classement final</div></div>
</div></div></section>"""

    dist = ['<div class="dist" role="group" aria-label="Répartition par catégorie">']
    chips = [f'<button class="chip" type="button" data-cat="" aria-pressed="true">tout <small>{everything}</small></button>']
    for i, cat in enumerate(names):
        n = sum(len(c.get(cat, [])) for c in phases.values())
        dist.append(f'<button class="hu" type="button" data-cat="{esc(cat)}" style="--h:{hue[cat]};--n:{n};--i:{i}" aria-label="{esc(cat)} : {n}"><span>{esc(cat)} · {n}</span></button>')
        chips.append(f'<button class="chip hu" type="button" data-cat="{esc(cat)}" style="--h:{hue[cat]}" aria-pressed="false">{esc(cat)} <small>{n}</small></button>')
    dist.append("</div>")
    chips.append(f'<button class="chip dice" type="button" data-random>{I_DICE} au hasard</button>')

    tools = (
        f'<div class="tools"><label class="search">{I_FIND}'
        f'<input id="q" type="search" placeholder="Filtrer : un challenge, un auteur, une catégorie…" autocomplete="off" spellcheck="false" aria-label="Filtrer les writeups">'
        f'<span class="cnt" aria-live="polite">{everything} writeups</span><kbd>/</kbd></label>'
        f'<div class="chips">{"".join(chips)}</div></div>'
    )

    secs = []
    for ph, pcats in phases.items():
        num = 0
        secs.append(f'<div class="phase" id="{ph}">')
        if len(phases) > 1:
            n_ph = sum(len(v) for v in pcats.values())
            secs.append(f'<div class="ph"><b>{PHASES[ph][0]}</b><span>{n_ph} writeup{"s" if n_ph > 1 else ""}</span></div>')
        hay = " présélection preselection prequals" if ph == "prequals" else ""
        for cat, items in pcats.items():
            secs.append(f'<section class="sec hu" id="{"c" if ph == "finale" else ph}-{esc(cat)}" style="--h:{hue[cat]}"><div class="sec-h"><h2>{esc(cat)}</h2><span class="n">{len(items)}</span><span class="rule"></span></div><div class="grid">')
            for i, e in enumerate(items):
                num += 1
                bl = f' · {e["blocks"]} bloc{"s" if e["blocks"] > 1 else ""}' if e["blocks"] else ""
                secs.append(
                    f'<a class="card" data-rv style="--i:{min(i, 8)}" data-s="{esc(e["slug"].lower() + hay)}" data-c="{esc(cat)}" href="{e["path"]}.html">'
                    f'<span class="card-top"><span>#{num:02d}</span><span class="tag">{esc(cat)}</span></span>'
                    f'<span class="card-name">{title_html(e["title"])}</span>'
                    f'<span class="card-meta">{e["mins"]} min{bl}<span class="arr" aria-hidden="true">→</span></span></a>'
                )
            secs.append("</div></section>")
        secs.append("</div>")

    foot = (
        f'<footer class="foot"><span>Équipe {TEAM} · {EVENT} ({EVENT_SHORT})</span><span>≈ {words:,} mots</span><span class="sp"></span>'.replace(",", " ")
        + f'<a href="{REPO_URL}">Code source ↗</a><a href="https://ctf.tg/writeups">ctf.tg ↗</a></footer>'
    )
    body = (
        topbar("", False) + "<main>" + hero
        + f'<div class="wrap">{"".join(dist)}{tools}{"".join(secs)}'
        + '<div class="empty" hidden><b>0 résultat</b>Aucun writeup ne correspond. Échap pour effacer.</div>'
        + foot + "</div></main>"
    )
    return page(
        f"Writeups {EVENT_SHORT} · {TEAM}",
        f"{total} writeups de la finale du {EVENT_SHORT} ({EVENT_LONG}) par l'équipe {TEAM}, classée première.",
        "", body,
    )


def build():
    phases = collect()
    names = sorted({cat for cats in phases.values() for cat in cats})  # même catégorie = même teinte dans les deux phases
    hue = hues(names)
    total = sum(len(v) for cats in phases.values() for v in cats.values())
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "assets" / "fonts").mkdir(parents=True)
    (DOCS / "assets" / "style.css").write_text(CSS)
    (DOCS / "assets" / "app.js").write_text(JS.lstrip())
    # index de recherche : slug + catégorie (+ chemin publié et phase hors finale) — jamais de contenu de writeup
    data = [
        {"s": e["slug"], "c": cat, **({"p": e["path"], "ph": PHASES[ph][0]} if ph != "finale" else {})}
        for ph, cats in phases.items() for cat, items in cats.items() for e in items
    ]
    (DOCS / "assets" / "data.js").write_text(
        "window.WU=" + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + ";window.CATS=" + json.dumps(hue, separators=(",", ":")) + ";\n"
    )
    for f in FONTS_SRC.glob("*.woff2"):
        shutil.copy(f, DOCS / "assets" / "fonts" / f.name)
    (DOCS / ".nojekyll").write_text("")

    (DOCS / "index.html").write_text(build_index(phases, hue, names))

    # Pages writeup. Tous les liens = root + chemin publié complet, root dépendant de la profondeur de la page
    # (finale : docs/<cat>/x.html → "../" ; présélection : docs/prequals/<cat>/x.html → "../../").
    # Précédent/suivant restent à l'intérieur d'une phase.
    hl = f'<script defer src="{HLJS}"></script>\n'
    attached = 0
    for ph, cats in phases.items():
        flat = [e for items in cats.values() for e in items]
        for k, e in enumerate(flat):
            cat, root = e["cat"], e["root"]
            out = DOCS / f'{e["path"]}.html'
            out.parent.mkdir(parents=True, exist_ok=True)
            pos = cats[cat].index(e) + 1
            att, n_att = attach_scripts(e)
            attached += n_att
            bl = f'<span><b>{e["blocks"]}</b> bloc{"s" if e["blocks"] > 1 else ""} de code</span>' if e["blocks"] else ""
            sc = f'<span><a href="#script-joint"><b>{n_att}</b> script{"s" if n_att > 1 else ""} joint{"s" if n_att > 1 else ""}</a></span>' if n_att else ""
            ph_crumb = f'<a href="{root}index.html#{ph}">{PHASES[ph][0]}</a><span>/</span>' if ph != "finale" else ""
            head = (
                f'<header class="wh"><div class="crumb"><a href="{root}index.html">Writeups</a><span>/</span>{ph_crumb}'
                f'<a class="tag" href="{root}index.html#{esc(cat)}">{esc(cat)}</a></div>'
                f'<h1>{title_html(e["title"])}</h1>'
                f'<div class="meta"><span><b>{e["mins"]} min</b> de lecture</span>{bl}{sc}'
                f'<span><b>{pos}</b> / {len(cats[cat])} en {esc(cat)}</span><span>équipe <b>{TEAM}</b></span></div></header>'
            )
            pn = ['<nav class="pn" id="voisins" aria-label="Writeups voisins">']
            if k > 0:
                p = flat[k - 1]
                pn.append(f'<a class="pv hu" style="--h:{hue[p["cat"]]}" href="{root}{p["path"]}.html"><small>← précédent · <b>{esc(p["cat"])}</b></small><span>{esc(p["title"])}</span></a>')
            if k < len(flat) - 1:
                n = flat[k + 1]
                pn.append(f'<a class="nx hu" style="--h:{hue[n["cat"]]}" href="{root}{n["path"]}.html"><small><b>{esc(n["cat"])}</b> · suivant →</small><span>{esc(n["title"])}</span></a>')
            pn.append("</nav>")
            foot = (
                f'<footer class="foot"><a href="{root}index.html">← Tous les writeups</a><span class="sp"></span>'
                f'<span>Équipe {TEAM} · {EVENT_SHORT}</span></footer>'
            )
            body = (
                '<div class="prog" aria-hidden="true"></div>' + topbar(root, True)
                + f'<div class="shell hu" style="--h:{hue[cat]}">' + sidebar(phases, hue, e)
                + f'<main class="doc"><div class="doc-in">{head}<article class="md">{render_md(e["md"])}{att}</article>{"".join(pn)}{foot}</div></main>'
                + '<aside class="toc" aria-label="Sommaire"><div class="toc-t">Sur cette page</div></aside></div>'
                + f'<div class="scrim"></div><button class="up" type="button" aria-label="Remonter">{I_UP}</button>'
            )
            where = cat if ph == "finale" else f'{cat}, {PHASES[ph][0].lower()}'
            out.write_text(page(
                f'{e["title"]} · {cat} · Writeups {EVENT_SHORT} · {TEAM}',
                f'Writeup du challenge {e["title"]} ({where}) — {EVENT_SHORT}, équipe {TEAM}.',
                root, body, hl,
            ))

    # garde-fou : aucun vrai flag ne doit subsister dans le publié
    leaks = [str(p.relative_to(DOCS)) for p in DOCS.rglob("*") if p.is_file() and p.suffix != ".woff2"
             and redact_bytes(p.read_bytes()) != p.read_bytes()]
    if leaks:
        raise SystemExit(f"FUITE : flag non masqué dans {leaks}")
    print(f"Site généré : {total} writeups, {attached} scripts joints dans {DOCS}")
    return total


if __name__ == "__main__":
    build()
