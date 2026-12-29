"""Fiche de révision d'un chapitre : cartes mémoire et fiche imprimable.

Contenu et présentation validés par Amor le 27/12/2026. La fiche résume le
cours sans le recopier, avec des exemples chiffrés plutôt que des lettres.
Les cartes ne sont ni enregistrées ni comptées dans « Ma progression » :
c'est l'élève qui se juge lui-même.
"""

import streamlit as st

import mathicap_chapitres as chapitres
import mathicap_choix_chapitre as choix_chapitre

# Une notion par sous-chapitre, pour tous les chapitres.
# id : même identifiant que le cours (mathicap_cours_qcm.COURSE_IDS).
# lignes : (titre en gras, règle, exemple).
# cartes : (consigne, question, réponse, explication).
NOTIONS_FICHE = [
    {
        "id": "decimaux", "titre": "Nombres décimaux", "couleur": "#1f68cf",
        "lignes": [
            ("+ et −", "j'aligne les virgules.", "12,40 + 3,75 = 16,15"),
            ("×", "je calcule sans les virgules, puis je compte les chiffres après la virgule.",
             "2,4 × 1,5 : 24 × 15 = 360, donc 3,60 = 3,6"),
            ("× 10, × 100",
             "la virgule ne bouge pas, chaque chiffre avance de 1 ou 2 rangs vers la gauche.",
             "3,25 × 100 = 325"),
        ],
        "attention": "je ne place pas la virgule au hasard. Je vérifie avec un ordre de grandeur.",
        "cartes": [
            ("Que faut-il aligner ?", "12,4 + 3,75", "Les virgules", "12,40 + 3,75 = 16,15"),
            ("Calcule.", "2,4 × 1,5", "3,6",
             "24 × 15 = 360, puis 2 chiffres après la virgule : 3,60"),
            ("Que font les chiffres ?", "3,25 × 100", "325",
             "Chaque chiffre avance de 2 rangs vers la gauche. La virgule ne bouge pas."),
        ],
    },
    {
        "id": "euclidienne", "titre": "Division euclidienne", "couleur": "#117a55",
        "lignes": [
            ("", "77 = 9 × 8 + 5 : quotient 8, reste 5.", ""),
            ("", "Le reste est toujours plus petit que le diviseur.", ""),
            ("", "42 = 6 × 7 : 42 est un multiple de 6, et 6 est un diviseur de 42.", ""),
            ("Divisible par 2", "le nombre finit par 0, 2, 4, 6 ou 8.", ""),
            ("Par 5", "il finit par 0 ou 5.", ""),
            ("Par 4", "ses deux derniers chiffres forment un multiple de 4.", ""),
            ("Par 3 ou 9", "la somme de ses chiffres est un multiple de 3 ou de 9.", ""),
        ],
        "attention": "je n'écris pas 77 ÷ 9 = 8 + 5.",
        "cartes": [
            ("Quel quotient ? Quel reste ?", "77 divisé par 9", "Quotient 8, reste 5",
             "77 = 9 × 8 + 5"),
            ("Vrai ou faux ?", "Le reste peut être plus grand que le diviseur", "Faux",
             "Le reste est toujours plus petit que le diviseur."),
            ("Multiple ou diviseur ?", "6 est un … de 42", "Diviseur",
             "42 = 6 × 7, donc 42 est un multiple de 6."),
            ("Divisible par 9 ?", "243", "Oui", "2 + 4 + 3 = 9, et 9 est un multiple de 9."),
            ("Divisible par 4 ?", "316", "Oui",
             "Ses deux derniers chiffres forment 16, et 16 = 4 × 4."),
        ],
    },
    {
        "id": "division_decimale", "titre": "Diviser par un décimal", "couleur": "#a35f00",
        "lignes": [
            ("", "Je multiplie les deux nombres par 10 ou 100 pour que le diviseur soit entier.",
             "8,4 ÷ 0,7 = 84 ÷ 7 = 12"),
            ("Je vérifie", "quotient × diviseur redonne le nombre de départ.", "12 × 0,7 = 8,4"),
        ],
        "attention": "je ne multiplie jamais un seul des deux nombres.",
        "cartes": [
            ("Quelle division plus simple ?", "8,4 ÷ 0,7", "84 ÷ 7 = 12",
             "Je multiplie les deux nombres par 10."),
            ("Calcule.", "1,2 ÷ 0,03", "40",
             "Je multiplie les deux nombres par 100 : 120 ÷ 3 = 40"),
            ("Comment vérifier ?", "8,4 ÷ 0,7 = 12", "12 × 0,7 = 8,4",
             "Quotient × diviseur redonne le nombre de départ."),
        ],
    },
    {
        "id": "priorites", "titre": "Priorités", "couleur": "#7547bd",
        "lignes": [
            ("Dans l'ordre", "parenthèses, crochets, × et ÷, puis + et −.", "18 − 3 × 4 = 18 − 12 = 6"),
            ("Même priorité", "de gauche à droite.", "24 ÷ 3 × 2 = 8 × 2 = 16"),
        ],
        "attention": "× ne passe pas avant ÷ : ils ont le même rang.",
        "cartes": [
            ("Quelle opération d'abord ?", "18 − 3 × 4", "La multiplication",
             "18 − 3 × 4 = 18 − 12 = 6"),
            ("Calcule.", "24 ÷ 3 × 2", "16", "Même rang : de gauche à droite. 8 × 2 = 16"),
            ("Par où commencer ?", "2 × [15 − (4 + 3)]", "Les parenthèses",
             "2 × [15 − 7] = 2 × 8 = 16"),
        ],
    },
    {
        "id": "distributivite", "titre": "Distributivité", "couleur": "#bb3f66",
        "lignes": [
            ("Développer", "", "3 × (4 + 2) = 3 × 4 + 3 × 2 = 18"),
            ("Factoriser", "", "7 × 6 + 7 × 4 = 7 × (6 + 4) = 70"),
            ("Calculer vite", "", "7 × 19 = 7 × 20 − 7 × 1 = 133"),
            ("Pour tous les nombres k, a et b", "", "k × (a + b) = k × a + k × b"),
            ("", "", "k × (a − b) = k × a − k × b"),
        ],
        "attention": "je multiplie les deux nombres de la parenthèse.",
        "cartes": [
            ("Développe.", "3 × (4 + 2)", "3 × 4 + 3 × 2", "12 + 6 = 18"),
            ("Factorise.", "7 × 6 + 7 × 4", "7 × (6 + 4)", "7 × 10 = 70"),
            ("Calcule vite.", "7 × 19", "133", "7 × 20 − 7 × 1 = 140 − 7 = 133"),
        ],
    },
]

_CLE = "mathicap_fiches"

_CSS = """
.mcf{--ink:#163a70;color:var(--ink);font-size:17px;line-height:1.5;max-width:920px;font-family:inherit}
.mcf *{box-sizing:border-box;min-width:0}
.mcf p{margin:0}
.mcf button{font:inherit;font-weight:700;color:inherit;min-height:44px;border-radius:14px;border:2px solid #c9dcf6;background:#fff;padding:8px 16px;cursor:pointer}
.mcf button:focus-visible{outline:3px solid #163a70;outline-offset:2px}
.mcf .vues,.mcf .notions{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 16px}
.mcf .vues button[aria-pressed=true]{background:#163a70;border-color:#163a70;color:#fff}
.mcf .notions button{border-color:var(--n);font-size:15px;padding:6px 14px}
.mcf .notions button[aria-pressed=true]{background:var(--n);color:#fff}
.mcf .pile{position:relative;max-width:620px;margin:auto;height:310px;perspective:1400px}
.mcf .pile::before,.mcf .pile::after{content:"";position:absolute;inset:0;border-radius:26px;background:var(--c);opacity:.28;transform:rotate(1.6deg) translateY(6px)}
.mcf .pile::after{opacity:.16;transform:rotate(-1.4deg) translateY(10px)}
.mcf button.carte{position:absolute;inset:0;z-index:1;width:100%;padding:0;border:0;border-radius:26px;background:none;transform-style:preserve-3d;transition:transform .55s cubic-bezier(.3,.8,.3,1);animation:mcf-arrive .35s ease-out}
.mcf button.carte.dos{transform:rotateY(180deg)}
.mcf .face{position:absolute;inset:0;border-radius:26px;padding:20px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;backface-visibility:hidden;-webkit-backface-visibility:hidden;box-shadow:0 10px 28px #163a7026}
.mcf .recto{background:#fff;border:3px solid var(--c)}
.mcf .verso{background:var(--c);color:#fff;transform:rotateY(180deg)}
.mcf .face small{font-size:15px;font-weight:600}
.mcf .face .nom{color:var(--c);font-weight:700}
.mcf .face b{font-size:clamp(23px,5vw,32px);line-height:1.25;font-weight:800}
.mcf .face span{font-size:18px;font-weight:600}
@keyframes mcf-arrive{from{opacity:0;transform:translateX(40px) rotate(3deg)}}
.mcf .choix{display:flex;gap:10px;margin:28px auto 0;max-width:620px}
.mcf .choix button{flex:1;min-height:52px}
.mcf button.oui{background:#0f7d57;border-color:#0f7d57;color:#fff}
.mcf button.non{border-color:#c2571a;color:#a34510}
.mcf .avance{max-width:620px;margin:18px auto 12px;font-weight:600}
.mcf .avance div{height:12px;border-radius:9px;background:#d3e2f7;overflow:hidden;margin-top:6px}
.mcf .avance i{display:block;height:100%;width:0;background:#0f7d57;transition:width .4s}
.mcf .fin{text-align:center;background:#eef5ff;border-radius:26px;padding:36px 20px;max-width:620px;margin:auto}
.mcf .fin h3{margin:0 0 8px;font-size:26px;font-weight:800}
.mcf .fin button{margin-top:18px}
.mcf .imprimer{margin-bottom:14px}
.mcf .fiche{columns:2 340px;column-gap:14px}
.mcf .fiche section{background:#fff;border:2px solid var(--n);border-radius:18px;overflow:hidden;break-inside:avoid;margin:0 0 14px}
.mcf .fiche h3{background:var(--n);color:#fff;margin:0;padding:9px 16px;font-size:18px;font-weight:800}
.mcf .fiche ul{margin:0;padding:12px 16px 6px 34px}
.mcf .fiche li{margin-bottom:6px}
.mcf .fiche li em{display:block;font-style:normal;font-weight:600}
.mcf .fiche p{margin:0 12px 12px;padding:8px 12px;border-radius:12px;background:#fff1d6;color:#70420a;font-weight:600}
.mcf .fiche section button{margin:0 12px 12px;border-color:var(--n);color:var(--n);font-size:15px}
.mcf [hidden]{display:none!important}
@media(max-width:600px){.mcf .notions{flex-wrap:nowrap;overflow-x:auto;padding:4px 2px}.mcf .notions button{flex:none}.mcf .vues button{flex:1;padding:8px}.mcf .pile{height:270px;margin:0 6px}}
@media(prefers-reduced-motion:reduce){.mcf *{animation:none!important;transition:none!important}}
"""

_JS = r"""
// Seule la fiche est imprimée : copie placée dans la page, invisible à l'écran.
const CSS_PAPIER = `
@media screen{#mcf-papier{display:none!important}}
@media print{
 @page{size:A4;margin:11mm}
 html,body{height:auto!important;overflow:visible!important;background:#fff!important}
 body>*:not(#mcf-papier){display:none!important}
 #mcf-papier{font:12pt/1.42 Arial,sans-serif;color:#111;-webkit-print-color-adjust:exact;print-color-adjust:exact}
 #mcf-papier h1{font-size:17pt;margin:0 0 4mm;padding:0;color:#163a70}
 #mcf-papier .fiche{columns:2;column-gap:5mm}
 #mcf-papier section{border:1.2pt solid var(--n);border-radius:3mm;overflow:hidden;break-inside:avoid;margin:0 0 4mm}
 #mcf-papier h3{background:var(--n);color:#fff;margin:0;padding:1.5mm 3mm;font-size:14pt}
 #mcf-papier ul{margin:0;padding:2mm 3mm 1mm 7mm}#mcf-papier li{margin:0 0 1.5mm;font-size:12pt}
 #mcf-papier em{display:block;font-style:normal;font-weight:700}
 #mcf-papier p{margin:0 3mm 2.5mm;padding:1.5mm 2.5mm;background:#fff1d6;border-radius:2mm;font-size:12pt}
 #mcf-papier button{display:none}
}`;

export default function(component) {
  const { data, parentElement, setTriggerValue } = component;
  const racine = parentElement.querySelector('.mcf');
  // Un nouvel affichage de la page ne doit pas remettre la pile à zéro.
  if (!racine || racine.dataset.pret) return;
  racine.dataset.pret = '1';
  const N = data.notions, $ = c => racine.querySelector('.' + c);
  // Un calcul ne se coupe pas au milieu d'une opération en fin de ligne.
  const t = x => x.replace(/ ([×÷+−]) /g, '\u00a0$1\u00a0').replace(/ = /g, ' =\u00a0');
  let choisie = -1, pile = [], total = 0, revues = new Set();

  const demarrer = n => {
    choisie = n; revues = new Set();
    pile = N.flatMap((x, i) => n < 0 || n === i ? x.cartes.map(q => ({ q, x })) : []);
    total = pile.length;
    racine.querySelectorAll('.notions button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.n === n));
    montrer();
  };
  const montrer = () => {
    const fini = !pile.length, su = total - pile.length;
    $('jeu').hidden = fini; $('fin').hidden = !fini;
    $('texte').textContent = `${su} ${su > 1 ? 'cartes sues' : 'carte sue'} sur ${total}`;
    $('barre').style.width = 100 * su / total + '%';
    if (fini) {
      const r = revues.size;
      $('bilan').textContent = r
        ? `${total} cartes sues, dont ${r} que tu as revue${r > 1 ? 's' : ''}.`
        : `${total} cartes sues du premier coup.`;
      return;
    }
    const { q, x } = pile[0];
    $('pile').style.setProperty('--c', x.couleur);
    $('pile').innerHTML = `<button class="carte"><div class="face recto"><small class="nom">${x.titre}</small><span>${t(q[0])}</span><b>${t(q[1])}</b><small>Cherche la réponse, puis touche la carte</small></div><div class="face verso" aria-hidden="true"><b>${t(q[2])}</b><span>${t(q[3])}</span></div></button>`;
    $('choix').innerHTML = '<button class="tourner">Retourner la carte</button>';
    $('carte').onclick = $('tourner').onclick = tourner;
  };
  const tourner = () => {
    const dos = $('carte').classList.toggle('dos'), faces = $('carte').children;
    faces[0].setAttribute('aria-hidden', dos); faces[1].setAttribute('aria-hidden', !dos);
    if ($('non')) return;
    $('choix').innerHTML = '<button class="non">À revoir</button><button class="oui je-savais">Je savais</button>';
    $('je-savais').onclick = () => { pile.shift(); montrer(); };
    $('non').onclick = () => { const c = pile.shift(); revues.add(c); pile.push(c); montrer(); };
  };
  const vue = fiche => {
    $('cartes').hidden = fiche; $('complete').hidden = !fiche;
    $('v-cartes').setAttribute('aria-pressed', !fiche); $('v-fiche').setAttribute('aria-pressed', fiche);
  };

  $('notions').innerHTML = [{ titre: 'Tout', couleur: '#163a70' }, ...N].map((x, i) =>
    `<button data-n="${i - 1}" style="--n:${x.couleur}">${x.titre}</button>`).join('');
  $('fiche').innerHTML = N.map(x => `<section style="--n:${x.couleur}"><h3>${x.titre}</h3><ul>${
    x.lignes.map(([a, b, c]) => `<li>${a ? `<b>${t(a)}</b>${b ? ' : ' : ''}` : ''}${t(b)}${c ? `<em>${t(c)}</em>` : ''}</li>`).join('')
  }</ul><p>Attention : ${t(x.attention)}</p><button data-cours="${x.id}">Revoir le cours</button></section>`).join('');

  $('notions').onclick = e => { if (e.target.dataset.n) demarrer(+e.target.dataset.n); };
  $('fiche').onclick = e => { if (e.target.dataset.cours) setTriggerValue('cours', e.target.dataset.cours); };
  $('encore').onclick = () => demarrer(choisie);
  $('v-cartes').onclick = () => vue(false);
  $('v-fiche').onclick = () => vue(true);
  $('imprimer').onclick = () => {
    document.getElementById('mcf-papier')?.remove();
    const papier = document.createElement('div');
    papier.id = 'mcf-papier';
    papier.innerHTML = `<style>${CSS_PAPIER}</style><h1>MathiCap · Fiche de révision : ${data.chapitre}</h1><div class="fiche">${$('fiche').innerHTML}</div>`;
    document.body.append(papier);
    addEventListener('afterprint', () => papier.remove(), { once: true });
    window.print();
  };
  vue(false); demarrer(-1);
  return () => document.getElementById('mcf-papier')?.remove();
}
"""

_HTML = """
<div class="mcf">
  <div class="vues"><button class="v-cartes">Cartes mémoire</button><button class="v-fiche">Fiche complète</button></div>
  <div class="cartes">
    <div class="notions"></div>
    <div class="jeu"><div class="pile"></div><div class="choix"></div>
      <div class="avance"><span class="texte" aria-live="polite"></span><div><i class="barre"></i></div></div></div>
    <div class="fin" hidden><h3>Bravo, tu as fini la pile !</h3><p class="bilan"></p><button class="oui encore">Recommencer</button></div>
  </div>
  <div class="complete" hidden><button class="imprimer">🖨️ Imprimer la fiche</button><div class="fiche"></div></div>
</div>
"""

_COMPOSANT = st.components.v2.component("mathicap_fiches_v1", html=_HTML, css=_CSS, js=_JS)


def afficher_fiches(aller_vers) -> None:
    """Page « Fiches de révision »."""
    def ouvrir_cours():
        from mathicap_cours_qcm import COURSE_IDS, _ouvrir_notion

        notion = st.session_state[cle].cours
        if notion in COURSE_IDS:
            _ouvrir_notion(notion)
            aller_vers("Cours")

    st.subheader("Fiche de révision")
    # Une clé par chapitre : la pile de cartes ne se recharge pas seule.
    fiche = chapitres.CHAPITRES[choix_chapitre.choisir(
        choix_chapitre.proposes("cours"), "mc_fiche_chapitre")]
    cle = _CLE if fiche.numero == 1 else f"{_CLE}_{fiche.numero}"
    st.caption(f"Chapitre {fiche.numero} : {fiche.titre}. Cherche la réponse dans ta tête avant de retourner la carte.")
    _COMPOSANT(
        key=cle,
        data={"chapitre": f"{fiche.titre} (5e)",
              "notions": [n for n in NOTIONS_FICHE if n["id"] in fiche.cours.values()]},
        on_cours_change=ouvrir_cours,
    )
