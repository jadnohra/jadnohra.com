"""Pages of the v2 French workbook "Une sortie à Lyon".

Each page: {"teil", "title", "intro", "blocks": [...]}. Block types (rendered by app.html):
  listen  {clip, label}                 play only, no text (listening first)
  sent    {n}                           one sentence, text and German hidden until tapped
  para    {p}                           play a paragraph with read-along highlighting
  read    {n}                           one sentence, visible, tappable words, read-along
  q       {q, a, refs, tip}             question; answer in French + German, where in the text, tip
  vf      {clip, ans, why, refs}        vrai ou faux
  who     {clip, ans, refs}             who says it
  gap     {n, word}                     listen and type the missing word
  sound   {clip}                        listening example (note = German caption of the clip)
  info    {title, html}                 explanation; [[clip|label]] becomes a play chip
  item    {clip, note?}                 vocabulary / expression line
Clip ids are audio file names without .mp3 (see audio-src/manifest.txt), e.g. lyon/s05, lyon/w/font.
"""

PARAS = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12, 13, 14, 15], [16, 17, 18, 19, 20, 21], [22, 23, 24]]

def s(n):
    return f"lyon/s{n:02d}"

Q = {  # question number -> (sentence refs, tip)
    1: ([1], "<b>Où</b> heißt »wo« und »wohin«. <b>à Lyon</b>: vor Städten heißt <i>à</i> »in« oder »nach«."),
    2: ([7], "<b>Qui</b> = wer. In der Frage steht <i>courageux</i> (männlich, allgemein), in der Antwort <i>courageuse</i>, weil Léa ein Mädchen ist."),
    3: ([12, 14], "<i>ouvre</i> kommt von <b>ouvrir</b> (öffnen). <i>aux cheveux longs</i> = mit langen Haaren: <i>aux</i> heißt hier »mit«."),
    4: ([17, 19], "Erst klingt es unheimlich: <i>une main</i>, irgendeine Hand. Erst der nächste Satz <i>Mais c'est Léa</i> löst es auf. Beim Hören also weiterhören!"),
    5: ([24], "<i>Qu'est-ce que … pense de …?</i> = Was denkt … über …? Die Antwort beginnt mit <b>Il trouve que</b> = er findet, dass."),
    6: ([2], "<b>Quand</b> = wann. <b>Hier</b> heißt <b>gestern</b>, nicht »hier«! Ein falscher Freund."),
    7: ([4], "<i>Qu'est-ce qu'il y a?</i> = Was gibt es? Antworte mit demselben Paket: <b>Il y a …</b>"),
    8: ([6], "<b>Pourquoi</b> = warum, Antwort mit <b>parce que</b> = weil. Nach <i>pas</i> steht <b>de</b>: <i>pas de lumière</i>, nicht <i>pas la lumière</i>."),
    9: ([8], "<i>casse-gueule</i> ist Umgangssprache, gesprochen »kass-göl«. Wörtlich »bricht das Maul«: so gefährlich, dass man hinfallen kann."),
    10: ([10], "<b>Comment</b> = wie. <i>fermée</i> hat <b>-ée</b>, weil <i>la grille</i> weiblich ist. Hören kann man das nicht: fermé und fermée klingen gleich."),
    11: ([11], "<i>qu'elle</i> = <i>que + elle</i>. Und <b>elle</b> ist hier nicht Léa, sondern <b>la grille</b>!"),
    12: ([13], "<i>Il n'est pas seul</i>: Das <i>ne</i> hört man kaum (»il nä pa söl«). Achte auf <b>pas</b>, das ist das Nein-Signal."),
    13: ([14], "Die Antwort ist eine Redewendung: <b>connaître comme sa poche</b> = kennen wie seine Westentasche."),
    14: ([16], "<b>monter</b> = hinaufgehen. <i>ils montent</i>: das <b>-ent</b> ist stumm, man hört nur »il mõt«."),
    15: ([20], "<i>Qu'est-ce que … fait?</i> = Was macht …? Antwort: <b>Elle rit</b>, von <i>rire</i> = lachen. Das t ist stumm: »äl ri«."),
    16: ([21], "Hier hört man den Unterschied! <i>heureux</i> »örö«, <i>heureuse</i> »öröz«. <i>mal-heureux</i> = un-glücklich."),
}

VF = [
    ("lyon/vf/v01", "faux", "Er hat die Reise <b>gestern</b> (hier) organisiert, nicht heute (aujourd'hui).", [2]),
    ("lyon/vf/v02", "vrai", "Das sagt der Guide: <i>Lyon est une ville mystérieuse.</i>", [3]),
    ("lyon/vf/v03", "faux", "<i>Il n'y a pas de lumière</i>: es gibt <b>kein</b> Licht. Achte auf <b>pas</b>!", [6]),
    ("lyon/vf/v04", "faux", "Julien hat Angst. Léa ist mutig (<i>courageuse</i>).", [7]),
    ("lyon/vf/v05", "faux", "<i>La grille est fermée</i>: das Gitter ist zu. Erst der Zeichner öffnet es.", [10, 12]),
    ("lyon/vf/v06", "vrai", "Er kennt den Ort <i>comme sa poche</i>, wie seine Westentasche.", [14]),
    ("lyon/vf/v07", "faux", "Es ist eine Hand, aber es ist <b>Léa</b>, kein Mann.", [17, 19]),
    ("lyon/vf/v08", "vrai", "<i>Je trouve que c'est génial !</i>", [24]),
]

WHO = [
    ("lyon/who/w1", "le guide", [3]),
    ("lyon/who/w2", "Léa", [8]),
    ("lyon/who/w3", "le dessinateur", [15]),
    ("lyon/who/w4", "le dessinateur", [23]),
    ("lyon/who/w5", "Julien", [24]),
]

GAPS = [(2, "Hier"), (4, "souterrains"), (6, "sombre"), (7, "peur"), (10, "fermée"),
        (12, "cheveux"), (14, "poche"), (16, "escalier"), (17, "bras"), (22, "lumière")]


def pages():
    P = []
    # ---------- Hören ----------
    P.append({"teil": "Hören", "title": "Nur hören", "intro":
              "Erst nur hören, ohne Text. Was verstehst du schon? Wer kommt vor, wo sind sie, was passiert?",
              "blocks": [{"type": "listen", "clip": "lyon/all", "label": "Der ganze Text"}] +
                        [{"type": "listen", "clip": f"lyon/p{i}", "label": f"Absatz {i}"} for i in range(1, 6)] +
                        [{"type": "info", "title": "Tipp", "html":
                          "Hör jeden Absatz zweimal: einmal 🐢 langsam, dann ▶ normal. Du musst nicht jedes Wort verstehen. "
                          "Achte auf Namen (Julien, Léa), Orte (Lyon, une traboule) und Gefühle (peur, heureuse)."}]})
    P.append({"teil": "Hören", "title": "Fragen zum Hören", "intro":
              "Fünf große Fragen. Hör die Frage, antworte laut, dann schau dir die Antwort an.",
              "blocks": [q(i) for i in range(1, 6)]})
    # ---------- Satz für Satz ----------
    for p, ns in enumerate(PARAS, 1):
        P.append({"teil": "Satz für Satz", "title": f"Absatz {p}, Satz für Satz", "intro":
                  "Hör jeden Satz, sprich ihn nach. Erst dann tippe auf »Text« oder »DE«.",
                  "blocks": [{"type": "sent", "n": n} for n in ns]})
    # ---------- Mitlesen ----------
    for p, ns in enumerate(PARAS, 1):
        P.append({"teil": "Mitlesen", "title": f"Absatz {p}, mitlesen", "intro":
                  "Der Text läuft mit: das Wort, das gerade gesprochen wird, leuchtet. Tippe auf ein Wort für Bedeutung, Aussprache und Grammatik.",
                  "blocks": [{"type": "para", "p": p}] + [{"type": "read", "n": n} for n in ns]})
    # ---------- Verstehen ----------
    P.append({"teil": "Verstehen", "title": "Detailfragen 1", "intro":
              "Genaue Fragen zum Text. Erst hören und antworten, dann die Antwort öffnen.",
              "blocks": [q(i) for i in range(6, 12)]})
    P.append({"teil": "Verstehen", "title": "Detailfragen 2", "intro": "Noch mehr genaue Fragen.",
              "blocks": [q(i) for i in range(12, 17)]})
    P.append({"teil": "Verstehen", "title": "Vrai ou faux ?", "intro":
              "Hör den Satz. Stimmt das mit der Geschichte überein (vrai) oder nicht (faux)?",
              "blocks": [{"type": "vf", "clip": c, "ans": a, "why": w, "refs": r} for c, a, w, r in VF]})
    P.append({"teil": "Verstehen", "title": "Wer sagt das?", "intro":
              "Hör den Satz. Wer sagt ihn in der Geschichte?",
              "blocks": [{"type": "who", "clip": c, "ans": a, "refs": r} for c, a, r in WHO]})
    P.append({"teil": "Verstehen", "title": "Hör-Lücken", "intro":
              "Hör den Satz und schreib das fehlende Wort. Akzente zählen, aber du bekommst einen Hinweis.",
              "blocks": [{"type": "gap", "n": n, "word": w} for n, w in GAPS]})
    # ---------- Genau hinhören ----------
    P.append({"teil": "Genau hinhören", "title": "Stumme Buchstaben", "intro":
              "Französisch schreibt viel, was man nicht spricht. Darum versteht man beim Hören oft weniger als beim Lesen.",
              "blocks": [{"type": "info", "title": "Die Regel", "html":
                          "Am Wortende sind <b>-s, -t, -d, -x, -e</b> meist stumm. Und bei Verben ist <b>-ent</b> stumm: "
                          "<i>ils passent</i> klingt wie <i>il passe</i>. Nur <i>ils</i> verrät die Mehrzahl."}] +
                        [{"type": "sound", "clip": c} for c in ["lyon/hoeren/h01", "lyon/hoeren/h02", "lyon/hoeren/h07", "lyon/hoeren/h11"]]})
    P.append({"teil": "Genau hinhören", "title": "Bindung und Wort-Pakete", "intro":
              "Beim Sprechen kleben Wörter zusammen. Wer das kennt, hört die Wörter wieder heraus.",
              "blocks": [{"type": "info", "title": "Bindung (liaison)", "html":
                          "Ein stummer Buchstabe wird hörbar, wenn das nächste Wort mit einem Vokal beginnt: "
                          "<i>vous_êtes</i> »wu-sät«, <i>ils_arrivent</i> »il-sariv«, <i>un_homme</i> »ö-nomm«."}] +
                        [{"type": "sound", "clip": c} for c in ["lyon/hoeren/h03", "lyon/hoeren/h04", "lyon/hoeren/h05", "lyon/hoeren/h10"]] +
                        [{"type": "info", "title": "Wort-Pakete", "html":
                          "Manche Ausdrücke klingen wie <b>ein</b> Wort. Lerne sie als Paket."}] +
                        [{"type": "sound", "clip": c} for c in ["lyon/hoeren/h06", "lyon/hoeren/h09", "lyon/hoeren/h08"]]})
    P.append({"teil": "Genau hinhören", "title": "Gleich oder verschieden?", "intro":
              "Männlich und weiblich: manchmal hört man den Unterschied, manchmal nicht.",
              "blocks": [{"type": "sound", "clip": "lyon/hoeren/h12"},
                         {"type": "info", "title": "fermé / fermée", "html":
                          "Klingen <b>gleich</b>. Das zweite e sieht man nur. Ob das Gitter weiblich ist, weißt du nur aus <i>la grille</i>."},
                         {"type": "sound", "clip": "lyon/hoeren/h13"},
                         {"type": "info", "title": "dangereux / dangereuse", "html":
                          "Klingen <b>verschieden</b>: »danscherö« und »danscheröz«. Bei <b>-eux / -euse</b> hörst du, ob es männlich oder weiblich ist."}]})
    # ---------- Grammatik ----------
    P.append({"teil": "Grammatik", "title": "Die Verben im Text", "intro":
              "Warum sieht das Verb so aus? Hier die Verben aus der Geschichte, mit Vergleich zum Deutschen und Englischen.",
              "blocks": [
                  {"type": "info", "title": "être (sein)", "html":
                   "il <b>est</b> [[lyon/w/est|est]] = er ist, man hört nur »ä«. vous <b>êtes</b> [[lyon/w/e-ctes|êtes]] = ihr seid. "
                   "Im Text: [[lyon/s13|Il n'est pas seul.]] [[lyon/s15|Vous êtes prêts ?]]"},
                  {"type": "info", "title": "avoir (haben)", "html":
                   "il <b>a</b> = er hat. <b>avoir peur</b> = Angst <b>haben</b>, genau wie im Deutschen! "
                   "Und <b>il y a</b> = es gibt. [[lyon/s07|Julien a peur]] [[lyon/s04|Il y a des tunnels]]"},
                  {"type": "info", "title": "Verben auf -er: die Endung hört man nicht", "html":
                   "<i>passer, arriver, monter, penser, demander, trouver</i> gehen alle gleich: "
                   "il pass<b>e</b>, tu pens<b>es</b>, ils pass<b>ent</b>. Alle drei Endungen sind stumm! "
                   "[[lyon/hoeren/h11|il passe / ils passent]] Vor einem Vokal verrät die Bindung die Mehrzahl: [[lyon/hoeren/h03|ils_arrivent]]"},
                  {"type": "info", "title": "a organisé: so erzählt man, was passiert ist", "html":
                   "<i>Hier, le professeur <b>a organisé</b> un voyage.</i> = Gestern <b>hat</b> der Lehrer eine Reise <b>organisiert</b>. "
                   "Wie im Deutschen: haben + Partizip. Bei -er-Verben endet das Partizip auf <b>-é</b>: organiser → organisé. [[lyon/s02|Satz hören]]"},
                  {"type": "info", "title": "Unregelmäßig: diese muss man auswendig können", "html":
                   "<b>faire</b> (machen): ils <b>font</b> [[lyon/w/font|font]], il <b>fait</b> sombre = es ist dunkel. Englisch: <i>they do</i>.<br>"
                   "<b>dire</b> (sagen): il <b>dit</b> [[lyon/w/dit|dit]], t stumm.<br>"
                   "<b>aller</b> (gehen): on <b>va</b> [[lyon/w/va|va]]. <i>On y va !</i> = Los geht's!<br>"
                   "<b>prendre</b> (nehmen): il <b>prend</b> [[lyon/w/prend|prend]], d stumm.<br>"
                   "<b>voir</b> (sehen): ils <b>voient</b> [[lyon/w/voient|voient]], klingt »woa«. Wie <i>Vision</i>.<br>"
                   "<b>rire</b> (lachen): elle <b>rit</b> [[lyon/w/rit|rit]], »ri«."},
                  {"type": "info", "title": "ouvrir, connaître, répondre", "html":
                   "il <b>ouvre</b> [[lyon/w/ouvre|ouvre]]: ouvrir endet auf -ir, sieht aber aus wie ein -er-Verb.<br>"
                   "il <b>connaît</b> [[lyon/w/connai-ct|connaît]] = er kennt. Das Dach auf dem î steht für ein altes s.<br>"
                   "il <b>répond</b> [[lyon/w/re-apond|répond]] = er antwortet, d stumm."},
              ]})
    P.append({"teil": "Grammatik", "title": "Adjektive auf -eux / -euse", "intro":
              "Eine Familie von Adjektiven mit einer festen Regel, die man auch hört.",
              "blocks": [
                  {"type": "info", "title": "Die Regel", "html":
                   "männlich <b>-eux</b> »ö«, weiblich <b>-euse</b> »öz«. Englisch hilft: <b>-ous</b>! "
                   "curious, courageous, dangerous, mysterious.<br>"
                   "[[lyon/voc/v01|mystérieux / mystérieuse]] [[lyon/voc/v42|courageux / courageuse]] [[lyon/voc/v43|dangereux / dangereuse]] "
                   "[[lyon/voc/v39|heureux / heureuse]] [[lyon/voc/v40|malheureux / malheureuse]] [[lyon/voc/v41|curieux / curieuse]]"},
                  {"type": "info", "title": "Im Text", "html":
                   "une ville <b>mystérieuse</b>, weil <i>la ville</i> weiblich ist. [[lyon/s03|hören]]<br>"
                   "Léa est <b>courageuse</b>. [[lyon/s07|hören]]<br>"
                   "elle est <b>dangereuse</b>: <i>elle</i> = la grille. [[lyon/s11|hören]]<br>"
                   "Julien est <b>malheureux</b>, mais Léa est <b>heureuse</b>. [[lyon/s21|hören]]"},
                  {"type": "info", "title": "mal- = un-", "html":
                   "<b>mal</b>heureux = <b>un</b>glücklich. Wie im Deutschen setzt man etwas davor, und das Wort dreht sich um."},
              ]})
    P.append({"teil": "Grammatik", "title": "Erzählen: zuerst, dann, plötzlich", "intro":
              "Diese Wörter zeigen, wo du in der Geschichte bist. Hörst du sie, weißt du: jetzt kommt der nächste Schritt.",
              "blocks": [
                  {"type": "info", "title": "Die Reihenfolge", "html":
                   "<b>D'abord</b> = zuerst [[lyon/s05|D'abord, ils passent …]]<br>"
                   "<b>Puis</b> = dann [[lyon/s09|Puis ils arrivent …]]<br>"
                   "<b>Tout à coup</b> = plötzlich [[lyon/s12|Tout à coup, un homme …]]<br>"
                   "<b>À ce moment-là</b> = in diesem Moment [[lyon/s17|À ce moment-là, une main …]]<br>"
                   "<b>Enfin</b> = schließlich [[lyon/s22|Enfin, ils voient la lumière.]]"},
                  {"type": "info", "title": "Aus dem Buch dazu", "html":
                   "<b>alors</b> = nun, dann [[lyon/voc/v69|alors]] · <b>après</b> = danach [[lyon/voc/v70|après]]"},
              ]})
    P.append({"teil": "Grammatik", "title": "Ausdrücke aus dem Text", "intro":
              "Feste Ausdrücke: als Ganzes lernen, nicht Wort für Wort.",
              "blocks": [{"type": "item", "clip": c} for c in
                         ["lyon/ph/sortie", "lyon/ph/ilya", "lyon/ph/passer", "lyon/ph/sombre", "lyon/ph/pasde", "lyon/ph/peur",
                          "lyon/ph/trespeur", "lyon/ph/pensque", "lyon/ph/coup", "lyon/ph/cheveux", "lyon/ph/nepas",
                          "lyon/ph/poche", "lyon/ph/onyva", "lyon/ph/moment", "lyon/ph/dejulien", "lyon/ph/penses", "lyon/ph/trouve"]]})
    # ---------- Vokabeln ----------
    for i, (a, b) in enumerate([(1, 24), (25, 48), (49, 71)], 1):
        P.append({"teil": "Vokabeln", "title": f"Vokabeln {i} (Buch)", "intro":
                  "Die Vokabeln aus dem Buch. Hör, sprich nach, markiere mit ★, was du üben willst.",
                  "blocks": [{"type": "item", "clip": f"lyon/voc/v{n:02d}"} for n in range(a, b + 1)]})
    return P


def q(i):
    refs, tip = Q[i]
    return {"type": "q", "q": f"lyon/q/q{i:02d}", "a": f"lyon/q/a{i:02d}", "refs": refs, "tip": tip}
