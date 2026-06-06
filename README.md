# archivio-bdm

Plugin per **Claude Cowork** che costruisce e mantiene un **archivio locale di giurisprudenza di merito**
a partire dalla **Banca Dati di Merito (BDM)** del Ministero della Giustizia.

Il flusso e in due fasi, entirely gestite in Claude:

1. **Ricerca e scarico** dalla BDM con **Claude in Chrome** (skill `bdm-ricerca`), su sessione autenticata
   con CIE/SPID/CNS.
2. **Indicizzazione forense** in **Cowork** (skill `bdm-archivio`): spostamento da Downloads, rinomina
   standard, verifica integrita, scheda forense, indici CSV, log delle cancellazioni, prospetto HTML.

Una terza skill, `bdm-setup`, e il **wizard di prima configurazione**: ti crea archivio e configurazione
su misura del tuo tribunale e della tua materia.

> Profilo di partenza incluso: **diritto del lavoro privato, Tribunale di Asti** (taglio lato lavoratore),
> con 14 materie e filtri di perimetro gia pronti. Adattabile a qualsiasi tribunale e qualsiasi materia.

---

## Architettura: due strati separati

| Strato | Cosa | Dove vive | Chi lo modifica |
|---|---|---|---|
| **Nucleo invariante** | Disciplina operativa: sequenza 16 passi, verifica MD5, deduplica, log delle cancellazioni, stati univoci, doppia archiviazione a indice, stop conditions, handoff Chrome→Cowork | nelle 3 skill | **nessuno** (vedi `docs/SCHEMA_INVARIANTE.md`) |
| **Strato configurabile** | Tribunale, ufficio-filtro, materie, percorsi, nome studio, perimetro, autenticazione | `archivio.config.json` nella **radice del tuo archivio** | tu, via wizard o a mano |

La configurazione vive **fuori dal plugin** (`<RADICE>\00_CONFIG\archivio.config.json`): aggiornare il
plugin con `git pull` **non** sovrascrive le tue personalizzazioni.

---

## Prerequisiti

**Obbligatori**
- Claude Cowork (con accesso al filesystem) per `bdm-setup` e `bdm-archivio`.
- Estensione **Claude in Chrome** per `bdm-ricerca`.
- Credenziali di accesso alla BDM (CIE, SPID o CNS) e Chrome impostato per il download automatico senza dialogo.

**Opzionali (consigliati, non indispensabili)**
- **Python 3** — per rigenerare il prospetto HTML con lo script dedicato (rilanciabile a mano). Senza Python,
  il prospetto lo genera direttamente la skill.
- **poppler** (`pdftotext`, `pdfinfo`) — per il confronto testo normalizzato tra versioni e per la data da
  metadati PDF. Senza poppler, queste funzioni le svolge la skill leggendo il PDF (con avviso); nei casi
  incerti la skill si ferma e chiede, senza mai cancellare al buio.

Il wizard rileva da solo Python e poppler e configura i fallback.

---

## Installazione

1. Clona o scarica il repository del plugin.
2. Installalo in Cowork come plugin (dal marketplace/cartella plugin secondo la tua configurazione di Cowork).
3. In Cowork lancia **`/bdm-setup`** e segui il wizard.

---

## Uso quotidiano

**Setup (una tantum, o quando aggiungi materie)**
```
/bdm-setup
```
Genera `00_CONFIG\archivio.config.json`, l'intera struttura cartelle, gli indici CSV, il modello di scheda,
lo script del prospetto (se hai Python) e la **scheda profilo ricerca**.

**Fase 1 — ricerca (Claude in Chrome)**
1. Autentica la BDM su `bdp.giustizia.it`.
2. Attiva `bdm-ricerca`, incolla la **scheda profilo ricerca** (`00_CONFIG\scheda_profilo_ricerca.txt`).
3. Cerca, classifica, scarica i PDF in Downloads.
4. Copia la **tabella di handoff** finale.

**Fase 2 — archiviazione (Cowork)**
1. Attiva `bdm-archivio`, incolla la tabella di handoff.
2. La skill carica il config e applica la disciplina: perimetro, dedup, rinomina, MD5, scheda, indici, log,
   stati, prospetto.

---

## Personalizzazione

Per cambiare tribunale, aggiungere/rimuovere materie, riscrivere il perimetro o riconvertire il plugin ad
un'altra materia (es. locazioni, famiglia): vedi **`GUIDA_PERSONALIZZAZIONE.md`** e
**`docs/ESEMPI_PERIMETRO.md`**. Cosa puoi cambiare e cosa no: **`docs/SCHEMA_INVARIANTE.md`**.

---

## Struttura del repository

```
archivio-bdm/
├── .claude-plugin/plugin.json
├── README.md
├── GUIDA_PERSONALIZZAZIONE.md
├── CHANGELOG.md
├── skills/
│   ├── bdm-setup/SKILL.md        wizard di configurazione (Cowork)
│   ├── bdm-ricerca/SKILL.md      ricerca e scarico dalla BDM (Claude in Chrome)
│   └── bdm-archivio/SKILL.md     indicizzazione forense (Cowork)
├── templates/
│   ├── archivio.config.template.json
│   ├── profilo_ESEMPIO_lavoro_asti.json
│   ├── modello_scheda_forense.txt
│   ├── header_indice.csv
│   ├── genera_prospetto.py
│   └── struttura_cartelle.md
└── docs/
    ├── SCHEMA_INVARIANTE.md
    └── ESEMPI_PERIMETRO.md
```

---

## Note legali e di trattamento dati

- L'archivio e ad uso interno dello studio. Si archivia di default la **versione pseudonimizzata** dei
  provvedimenti (principio di minimizzazione); le versioni in chiaro e i dispositivi separati vengono
  cancellati con log e non archiviati come autonomi.
- L'accesso alla BDM avviene con le credenziali personali del professionista, nel rispetto delle condizioni
  d'uso della banca dati ministeriale.

---

## Licenza

**CC BY-SA 4.0** (Attribuzione - Condividi allo stesso modo). Vedi il file [`LICENSE`](LICENSE).
Puoi modificare liberamente lo strato configurabile; la conservazione dello schema logico-operativo
(`docs/SCHEMA_INVARIANTE.md`) e una raccomandazione d'uso, non una restrizione di licenza.
