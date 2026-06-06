---
name: bdm-setup
description: "Wizard di prima configurazione dell'archivio locale di giurisprudenza di merito (BDM). Intervista l'utente (studio, foro, tribunali, materie, radice locale, autenticazione, perimetro), rileva l'ambiente tecnico (Python/poppler), genera il file archivio.config.json, l'intera struttura cartelle, gli indici CSV con BOM, il modello di scheda forense, lo script del prospetto e la scheda profilo ricerca da usare con bdm-ricerca. USARE quando l'utente installa il plugin archivio-bdm per la prima volta, vuole creare un nuovo archivio, o vuole riconfigurare/aggiungere materie. Gira in Cowork con accesso al filesystem."
version: "1.0.0"
author: "Studio Legale Padovani"
---

# bdm-setup — wizard di configurazione

## Ambiente operativo

Gira in **Cowork** con accesso al filesystem locale. Non apre il browser e non accede alla BDM.
Il suo unico scopo e produrre, per il collega, la configurazione e la struttura su cui poi opereranno
`bdm-ricerca` (in Chrome) e `bdm-archivio` (in Cowork).

Materiali di riferimento (dentro il plugin):
`templates/archivio.config.template.json`, `templates/profilo_ESEMPIO_lavoro_asti.json`,
`templates/modello_scheda_forense.txt`, `templates/header_indice.csv`,
`templates/genera_prospetto.py`, `templates/struttura_cartelle.md`,
`docs/SCHEMA_INVARIANTE.md`, `docs/ESEMPI_PERIMETRO.md`.

## Principio guida

Personalizzare **solo** lo strato configurabile. Lo schema logico-operativo (sequenza, MD5, dedup,
log, stati, doppia archiviazione, stop conditions) NON si tocca: vive nelle skill ed e descritto in
`docs/SCHEMA_INVARIANTE.md`. Se l'utente chiede di cambiarlo, spiegare perche e invariante e ricondurlo
alle leve di config.

## Passo 0 — Profilo di partenza

Chiedere con `AskUserQuestion`:

> "Vuoi partire dal **profilo di esempio diritto del lavoro** (14 materie, perimetro lavoro gia pronto,
> da adattare) oppure costruire un **profilo nuovo da zero** per un'altra materia?"

- Se sceglie il profilo lavoro → caricare `templates/profilo_ESEMPIO_lavoro_asti.json` come base e
  proporre di cambiare solo foro/ufficio/radice/studio (il resto resta valido).
- Se sceglie da zero → partire da `templates/archivio.config.template.json`.

## Passo 1 — Intervista

Raccogliere (una domanda per volta o a gruppi con `AskUserQuestion`), e **non procedere finche manca un dato**:

1. **Nome studio** e **foro principale**.
2. **Radice locale** dell'archivio (default proposto: `C:\Archivio_Giurisprudenza`). Verificare che il
   percorso sia scrivibile.
3. **Cartella Downloads** (default: `C:\Users\<utente>\Downloads`). Rilevare l'utente Windows corrente.
4. **Autenticazione BDM**: CIE | SPID | CNS.
5. **Ufficio-filtro BDM** (es. "Tribunale di Asti") e **tribunali in perimetro**.
6. **Materie**: confermare/editare la lista (codice, cartella, indice, sottocartelle PDF). Per il profilo
   lavoro proporre le 14 materie gia pronte; per profilo nuovo, farsele dettare.
7. **Perimetro**: attivo o no? Se attivo, partire dalle descrizioni e dai pattern del profilo scelto e
   permettere modifiche (rimandare a `docs/ESEMPI_PERIMETRO.md` per la sintassi regex).
8. **Parole chiave controllate** della ricerca (anche con eventuali refusi della UI BDM da usare alla lettera).
9. **Dimensione micro-batch** (default 5).

## Passo 2 — Rilevamento ambiente tecnico

Eseguire e interpretare:

```
python --version        (oppure: py --version)
pdftotext -v
pdfinfo -v
```

- Se `python`/`py` risponde → `ambiente.python_disponibile = true`.
- Se `pdftotext` e `pdfinfo` rispondono → `ambiente.poppler_disponibile = true`.

Spiegare all'utente, senza allarmismi, cosa cambia (vedi tabella fallback nel README e in
`bdm-archivio`): il flusso core funziona comunque; senza Python il prospetto HTML lo genera l'agente,
senza poppler la data da metadati e il confronto testo vengono fatti dall'agente leggendo il PDF.
Non bloccare il setup se mancano: scrivere i flag a `false` e proseguire.

## Passo 3 — Scrittura del config

Comporre il JSON finale (schema 1.0.0) con tutti i valori raccolti e i due flag d'ambiente.
Scriverlo in:

```
<RADICE>\00_CONFIG\archivio.config.json
```

**Importante**: il config sta nella radice dell'archivio dell'utente, **non** dentro il plugin, cosi un
aggiornamento del plugin non lo sovrascrive. Validare che sia JSON ben formato prima di salvarlo.

## Passo 4 — Creazione struttura cartelle e file di servizio

Creare, sotto la radice (vedi `templates/struttura_cartelle.md`):

- `00_CONFIG\`, `00_DA_VERIFICARE\` (con `ALTRI_TRIBUNALI\`, `CASSAZIONE\`, `CORTE_APPELLO\`),
  `00_FUORI_PERIMETRO\` (con `PDF\` e `SCHEDE\`), `00_INDICI\`, `00_MODELLI\`.
- Per ogni materia del config: `<cartella_materia>\PDF\` (+ sottocartelle dichiarate), `\SCHEDE\`, `\INDICI\`.
- Per ogni progetto multiforo: analogamente sotto `MULTIFORO\`.
- Copiare `modello_scheda_forense.txt` in `00_MODELLI\`.
- Creare `indice_generale.csv` in `00_INDICI\` e ogni `indice_<materia>.csv` con **l'header a 27 colonne,
  BOM UTF-8 e terminatore CRLF** (usare `header_indice.csv` come riferimento; assicurarsi del BOM).
- Creare i due log vuoti in `00_FUORI_PERIMETRO\` con i rispettivi header (14 e 12 colonne, BOM):
  `log_cancellazioni_fuori_perimetro.csv` e `log_cancellazioni_procedimentali.csv`.
- Se `python_disponibile = true`: copiare `genera_prospetto.py` in `00_INDICI\`.

Header dei log (con BOM UTF-8):

```
fuori perimetro (14 col):
"DataCancellazione","Sessione","FileSorgente","MD5","SizeBytes","Tribunale","RG","NumeroProvvedimento","DataPubblicazione","Giudice","Parti","Oggetto","MotivoEsclusione","CategoriaPerimetro"

procedimentali (12 col):
"DataCancellazione","Sessione","FileSorgente","MD5","SizeBytes","Tribunale","RG","TipoProvvedimento","DataProvvedimento","Giudice","Motivo","Categoria"
```

## Passo 5 — Scheda profilo ricerca (ponte verso Chrome)

`bdm-ricerca` gira in Chrome e **non puo leggere il config** (niente filesystem). Generare quindi un breve
blocco di testo, la **"scheda profilo ricerca"**, che l'utente incollera nella sessione Chrome. Deve contenere:
ufficio-filtro, tribunali in perimetro, autenticazione, parole chiave controllate (con eventuali refusi),
descrizione sintetica del perimetro (include/esclude), materie e sotto-fattispecie disponibili.

Salvarla in `00_CONFIG\scheda_profilo_ricerca.txt` e mostrarla a video pronta da copiare.

## Passo 6 — Riepilogo finale

Mostrare: percorso del config, numero di materie create, stato dei flag d'ambiente, percorso della scheda
profilo ricerca, e i tre comandi del ciclo operativo:

1. In Chrome: autenticare la BDM, lanciare `bdm-ricerca`, incollare la scheda profilo, scaricare i PDF.
2. In Cowork: lanciare `bdm-archivio`, incollare la tabella di handoff.
3. Per modifiche future: rilanciare `/bdm-setup` o editare a mano `00_CONFIG\archivio.config.json`
   (guida: `GUIDA_PERSONALIZZAZIONE.md`).

## Stop conditions

Fermarsi e chiedere se: la radice non e scrivibile; un percorso indicato e ambiguo; il JSON composto non e
valido; l'utente chiede di alterare il nucleo invariante (in tal caso spiegare e ricondurre al config).
