#!/usr/bin/env python3
"""Crea la versione dimostrativa pubblica (index.html) dal programma originale.

Uso: python3 strumenti/pubblica.py ORIGINALE.html CONFIG_PRIVATA.json USCITA.html

CONFIG_PRIVATA.json (NON va mai messo nel repository):
  {"nome": "<nome privato del programma>",
   "sostituzioni": [["testo originale", "testo pubblico"], ...],
   "vietate": ["parola", ...]}

Il programma originale non contiene dati: i movimenti stanno solo nel browser.
Questo script toglie comunque ogni riferimento privato, aggiunge dati di esempio
inventati e si ferma (codice 1) se nel risultato resta qualcosa di vietato.
"""
import json, random, re, sys

def esci(msg):
    print('BLOCCATO: ' + msg)
    sys.exit(1)

src_path, cfg_path, out_path = sys.argv[1:4]
cfg = json.load(open(cfg_path, encoding='utf-8'))
nome = cfg['nome']; low = nome.lower()
s = open(src_path, encoding='utf-8').read()

# libreria SheetJS: viene esclusa dai controlli sul testo
LIB = '<script>/*! xlsx.js'
if s.count(LIB) != 1: esci('libreria SheetJS non trovata una sola volta')

# 1. nome e chiavi
s = s.replace('gestione-' + low, 'gestione-casa-demo')
s = s.replace(low + '-', 'casa-demo-')
s = s.replace('Gestione ' + nome, 'Gestione Casa')
s = s.replace('<title>Gestione Casa</title>', '<title>Gestione Casa · versione dimostrativa</title>')
for a, b in cfg.get('sostituzioni', []):
    s = s.replace(a, b)

# 2. avvisi
SUB_OLD = '<p class="sub">Entrate e uscite di casa, voce per voce. I dati restano solo su questo computer.</p>'
if SUB_OLD not in s: esci('sottotitolo cambiato: aggiornare lo script')
s = s.replace(SUB_OLD,
  '<p class="sub">Versione dimostrativa: tutti i movimenti di esempio sono <strong>inventati</strong>. '
  'Quello che inserisci resta solo nel browser di questo dispositivo e non viene inviato a nessuno.</p>')
GUIDE_OLD = '<p>Questo programma è un solo file HTML.'
if GUIDE_OLD not in s: esci('guida cambiata: aggiornare lo script')
s = s.replace(GUIDE_OLD,
  '<p><strong>Versione dimostrativa.</strong> Alla prima apertura il programma carica alcuni movimenti di esempio inventati, '
  'per mostrare come funziona. Puoi toglierli con Altro → <em>Cancella tutti i dati</em>.</p>\n    ' + GUIDE_OLD, 1)

# 3. dati di esempio inventati
rnd = random.Random(7)
rows = []
def add(tipo, imp, data, cat, desc, stato=None):
    n = len(rows) + 1
    rows.append({'id': 'demo%03d' % n, 'tipo': tipo, 'importo': round(imp, 2), 'data': data, 'periodo': data[:4],
                 'categoria': cat, 'descrizione': desc, 'note': '',
                 'stato': stato or ('incassato' if tipo == 'entrata' else 'pagato'), 'ordine': n})
for y in (2025, 2026):
    for m in range(1, (12 if y == 2025 else 11) + 1):
        d = lambda g: '%d-%02d-%02d' % (y, m, g)
        add('entrata', 2000, d(27), 'Stipendio', 'Esempio: stipendio mensile')
        add('uscita', round(rnd.uniform(60, 140), 2), d(12), 'Energia Elettrica', 'Esempio: bolletta luce')
        if m in (1, 3, 5, 7, 9, 11):
            add('uscita', round(rnd.uniform(40, 160) if m in (5, 7, 9) else rnd.uniform(120, 220), 2), d(15), 'Gas', 'Esempio: bolletta gas')
        if m in (2, 5, 8, 11):
            add('uscita', round(rnd.uniform(45, 75), 2), d(20), 'Acqua', 'Esempio: bolletta acqua')
        add('uscita', 25.00, d(5), 'Internet', 'Esempio: abbonamento internet')
        add('uscita', round(rnd.uniform(250, 450), 2), d(10), 'CARTA CREDITO', 'Esempio: addebito mensile carta')
        add('uscita', round(rnd.uniform(200, 320), 2), d(3), 'Spesa alimentare', 'Esempio: spesa del mese')
    add('uscita', 180.00, '%d-04-30' % y, 'Rifiuti', 'Esempio: tassa rifiuti, prima rata')
    add('uscita', 180.00, '%d-10-31' % y, 'Rifiuti', 'Esempio: tassa rifiuti, seconda rata')
    add('uscita', 300.00, '%d-03-15' % y, 'Assicurazione casa', 'Esempio: polizza annuale')
    add('uscita', 120.00, '%d-09-18' % y, 'Manutenzione', 'Esempio: controllo caldaia')
    add('entrata', 150.00, '%d-07-15' % y, 'Rimborsi', 'Esempio: rimborso')
add('uscita', 450.00, '2025-06-21', 'Manutenzione', 'Esempio: riparazione cancello')
add('uscita', 90.00, '2026-12-12', 'Energia Elettrica', 'Esempio: bolletta luce prevista', 'previsto')
add('uscita', 210.00, '2027-01-15', 'Gas', 'Esempio: bolletta gas prevista', 'previsto')
add('uscita', 300.00, '2027-03-15', 'Assicurazione casa', 'Esempio: rinnovo polizza', 'previsto')
ric = [
  {'id': 'demor1', 'tipo': 'uscita', 'categoria': 'Internet', 'importo': 25, 'ogni': 1, 'dal': '2026-12', 'al': '', 'giorno': 5, 'descrizione': 'Esempio: abbonamento internet', 'pagati': []},
  {'id': 'demor2', 'tipo': 'entrata', 'categoria': 'Stipendio', 'importo': 2000, 'ogni': 1, 'dal': '2026-12', 'al': '', 'giorno': 27, 'descrizione': 'Esempio: stipendio', 'pagati': []},
  {'id': 'demor3', 'tipo': 'uscita', 'categoria': 'Rifiuti', 'importo': 180, 'ogni': 6, 'dal': '2027-04', 'al': '', 'giorno': 30, 'descrizione': 'Esempio: tassa rifiuti', 'pagati': []},
]
# pagina Banca: movimenti inventati
banca = []
def bk(tipo, imp, data, desc, cat='Da classificare'):
    n = len(banca) + 1
    banca.append({'id': 'demob%02d' % n, 'tipo': tipo, 'importo': imp, 'data': data, 'periodo': data[:4], 'categoria': cat, 'descrizione': desc, 'note': '',
                  'stato': 'da verificare' if cat == 'Da classificare' else ('incassato' if tipo == 'entrata' else 'pagato'), 'ordine': n, 'bankKey': 'demo:%d' % n, 'banca': True})
for g, neg, imp in ((3, 'SUPERMERCATO ESEMPIO', 48.30), (6, 'PANETTERIA ESEMPIO', 7.20), (9, 'FARMACIA ESEMPIO', 15.90), (14, 'PANETTERIA ESEMPIO', 6.80), (18, 'SUPERMERCATO ESEMPIO', 62.10)):
    bk('uscita', imp, '2026-11-%02d' % g, 'Esempio: Pagamento su POS %s %02d/11-10:30' % (neg, g))
bk('uscita', 25.00, '2026-11-05', 'Esempio: addebito abbonamento internet', 'Internet')
bk('entrata', 2000.00, '2026-11-27', 'Esempio: stipendio mensile', 'Stipendio')
j = lambda o: json.dumps(json.dumps(o, ensure_ascii=False), ensure_ascii=False)
seed = ("\n  // ---------- versione dimostrativa: alla prima apertura carica dati di esempio inventati\n"
        "  try { if(!localStorage.getItem(KEY + '-demo-caricato')){\n"
        "    if(!localStorage.getItem(KEY)) localStorage.setItem(KEY, " + j(rows) + ");\n"
        "    if(!localStorage.getItem(KEY + '-ricorrenti')) localStorage.setItem(KEY + '-ricorrenti', " + j(ric) + ");\n"
        "    if(!localStorage.getItem(KEY + '-banca')) localStorage.setItem(KEY + '-banca', " + j(banca) + ");\n"
        "    localStorage.setItem(KEY + '-demo-caricato', '1'); } } catch(e){}\n")
anchor = "  const KEY = 'gestione-casa-demo-v1';\n"
if s.count(anchor) != 1: esci('chiave di memoria non trovata: aggiornare lo script')
s = s.replace(anchor, anchor + seed)

# 4. controlli: fuori dalla libreria nessuna parola vietata, email, IBAN o percorso del Mac
a = s.index(LIB); b = s.index('</script>', a)
testo = s[:a] + s[b:]
trovate = set()
for w in [nome] + cfg.get('vietate', []):
    if re.search(r'(?<![A-Za-zÀ-ÿ])' + re.escape(w) + r'(?![A-Za-zÀ-ÿ])', testo, re.I):
        trovate.add(w[:1] + '…')
for pat, lab in [(r'[\w.+-]+@[\w-]+\.[A-Za-z]{2,}', 'email'), (r'\bIT\d{2}[A-Z]\d{10}', 'IBAN'), (r'/Users/', 'percorso Mac')]:
    if re.search(pat, testo): trovate.add(lab)
if trovate: esci('restano parole vietate: ' + ', '.join(sorted(trovate)))

open(out_path, 'w', encoding='utf-8').write(s)
print('OK: %d movimenti di esempio, %d byte' % (len(rows), len(s.encode())))
