---
name: bdm-archivio
description: "Workflow hardenizzato in Cowork per indicizzare i provvedimenti di merito scaricati dalla BDM in Downloads: caricamento config, perimetro, deduplica, rinomina, verifica MD5, scheda forense, indici CSV a 27 colonne, log cancellazioni, stati univoci, doppia archiviazione a indice, gestione versioni multiple, dispositivi separati, provvedimenti procedimentali, file di altri tribunali, self-check perimetrale, rigenerazione del prospetto HTML. Parametrico per qualsiasi tribunale e materia tramite archivio.config.json, mantenendo invariato lo schema logico-operativo. USARE quando l'utente, dopo aver scaricato i PDF (vedi bdm-ricerca), vuole spostarli, rinominarli e archiviarli localmente con scheda e indice. Gira in Cowork con accesso al filesystem; non apre il browser."
version: "1.0.0"
author: "Studio Legale Padovani"
---

# bdm-archivio — indicizzazione forense disciplinata (Cowork)

## Ambiente operativo

Gira in **Cowork** con accesso al filesystem locale. Riceve in input la **tabella di handoff** prodotta da
`bdm-ricerca` (Chrome), oppure direttamente il contenuto della cartella Downloads se l'utente non fornisce
l'elenco. Il download dei PDF e gia avvenuto. Questa skill **non apre la BDM e non usa il browser**.

## Passo 0 — Caricamento configurazione (OBBLIGATORIO, sempre per primo)

1. Individuare la **radice** dell'archivio. Se l'utente non la indica, chiederla (tipicamente
   `C:\Archivio_Giurisprudenza...`). Validare che esista.
2. Leggere `<RADICE>\00_CONFIG\archivio.config.json`. Se manca, **fermarsi** e invitare a lanciare `/bdm-setup`.
3. Caricare in memoria: `studio`, `ambiente` (radice, downloads_path, `python_disponibile`,
   `poppler_disponibile`, `batch_size`), `materie[]`, `progetti_multiforo[]`, `perimetro`, `rinomina`, `indice`.
4. Tutti i riferimenti di questa skill a materie, cartelle, percorsi, perimetro, template di rinomina e header
   indice si intendono **letti dal config**, non cablati. Lo **schema logico** (sequenza, MD5, dedup, log,
   stati, doppia archiviazione, stop conditions) e invece **invariante**: vedi `docs/SCHEMA_INVARIANTE.md`.

## Nota fallback ambiente (Python / poppler opzionali)

Il flusso core funziona senza Python e senza poppler. Le funzioni avanzate degradano con avviso esplicito,
**senza mai violare il nucleo** (nessuna cancellazione senza MD5 e senza log):

| Funzione | Se disponibile | Fallback se assente |
|---|---|---|
| Prospetto HTML (BLOCCO 12) | lancia `genera_prospetto.py` | l'agente legge `indice_generale.csv` e scrive lui l'HTML |
| Data da metadati PDF (BLOCCO 4) | `pdfinfo` (Creation/ModDate) | l'agente apre il PDF e stima la data, dichiarandolo in scheda |
| Confronto testo normalizzato (BLOCCO 2) | `pdftotext` + SHA256 | confronto sul testo estratto dall'agente; se incerto → **stop**, non cancellare |
| Integrita MD5 (passo 6) | `Get-FileHash` (sempre disponibile) | — |

Segnalare sempre quando si opera in modalita degradata.

---

## BLOCCO 1 — Mappa archivio e header CSV

### Cartelle generali

`00_DA_VERIFICARE`, `00_FUORI_PERIMETRO`, `00_INDICI\indice_generale.csv`,
`00_MODELLI\modello_scheda_forense.txt`, `00_CONFIG\archivio.config.json`.

### Materie

Le materie, le rispettive cartelle, gli indici specifici e le sottocartelle PDF sono quelli dichiarati in
`materie[]` del config. Ogni materia ha la struttura `PDF\` + `SCHEDE\` + `INDICI\indice_<materia>.csv`.
I progetti multiforo sono quelli di `progetti_multiforo[]`.

### Regola per materie senza sottocartelle PDF

Collocare i PDF pertinenti direttamente in `PDF\` della materia. Se nel batch emergono raggruppamenti utili
(es. "AnnoXXXX" o per fattispecie), **proporre** la creazione di sottocartelle e attendere conferma.

### Header CSV (27 colonne con BOM)

Tutti gli indici condividono l'header a 27 colonne di `indice.header_csv`, con BOM UTF-8 e doppi apici su
ogni campo. Le righe terminano con CRLF. Ogni append preserva BOM e terminatore esistenti.

```
"ID","Ufficio","Giudice","TipoProvvedimento","NumeroProvvedimento","AnnoProvvedimento","RG","DataProvvedimento","DataPubblicazione","Fattispecie","Sottofattispecie","DomandeLavoratore","DifeseDatore","FattiDecisivi","NormeRichiamate","Principio","OnereDellaProva","Esito","TipoTutela","Quantificazione","PassaggiUtili","UtilitaDifensiva","ParoleChiaveStudio","Stato","PercorsoBDM","NomeFileLocale","IndiceRiferimento"
```

### Standard di rinomina

Formato dal `rinomina.template` del config. Default:

```
{data}_{ufficio}_SentN-{num}-{anno}_RG-{rg}-{annoRG}_Giud-{giudice}_{fattispecie}_{esito}.pdf
```

Regole. La data di pubblicazione e ISO `AAAA-MM-GG`. I caratteri non ammessi su Windows
(`/ \ : * ? " < > |`) sono eliminati o sostituiti con `-`/`_`. Gli spazi diventano underscore. Per cognomi
composti (es. "Lo Bello", "De Rossi") unire le parole senza spazi (`LOBELLO`, `DEROSSI`). La coerenza tra
nome PDF, nome scheda (stessa base + `.txt`) e righe indice e **assoluta**.

Esempi:

```
2026-04-28_Asti_SentN-164-2026_RG-615-2024_Giud-MANZONI_GMO_AccoltoParziale.pdf
2025-11-10_Asti_SentN-312-2025_RG-201-2024_Giud-ROSSI_DiffRetributive_Accolto.pdf
```

### Numero / anno / data mancanti

Se il PDF non riporta `Sentenza n. XXX/YYYY pubbl. il GG/MM/AAAA`: numero non noto →
`SentN-NA-AAAA` (se l'anno e ricavabile) o `SentN-NA-NA`; anno non noto → `SentN-NUM-NA`; data di
pubblicazione non nota → usare data di udienza (pronunce ex art. 429 c.p.c.) o data stimata da metadati
(BLOCCO 4). Marcare PARZIALE solo nei casi del BLOCCO 11 e annotare in scheda la fonte della stima.

---

## BLOCCO 2 — Gestione versioni multiple BDM

Il viewer puo restituire versioni diverse della stessa sentenza, con MD5 differenti:

(a) **pseudonimizzata BDM** (`Parte_1`, `Controparte_1`, ...): versione pubblica ufficiale;
(b) **in chiaro** (nomi reali), talora con varianti di metadata/firma;
(c) **redatta a mano** (omissis/rettangoli neri), tipicamente piu grande;
(d) **dispositivo separato** ex art. 429 c.p.c. (2-3 pagine): non e sentenza autonoma.

### Versione canonica

Default: la **pseudonimizzata** e la versione da archiviare (minimizzazione). In sua assenza tra i file
scaricati, chiedere all'utente come procedere (accettare temporaneamente la in chiaro con nota in scheda,
oppure rinviare).

### Versioni non canoniche

In chiaro, redatte a mano e dispositivi separati: **cancellare** da Downloads con log (BLOCCO 7). Mai
archiviati come autonomi.

### Verifica identita prima di cancellare un duplicato logico

Verificare la coincidenza di **tutti**: RG; numero+anno (se header presente in entrambi); data di pronuncia;
parti; dispositivo (blocco P.Q.M.). Se anche uno solo diverge → **stop**, chiedere conferma.

### Confronto al netto di paginazione e firma

Se l'MD5 differisce ma sembrano la stessa sentenza: con poppler, SHA256 del testo `pdftotext` eliminando
(i) firma digitale (`Firmato Da:`, `Emesso Da:`, `Serial#:`), (ii) paginazione (`pagina N di M`),
(iii) numeri di pagina isolati, (iv) header BDM ripetuti. SHA256 coincidenti → contenuti identici.
Differenti → valutare pseudonimizzata vs in chiaro (occorrenze `Parte_1` vs nomi reali).
**Senza poppler**: confronto sul testo estratto dall'agente; se l'esito resta incerto → **stop**, non cancellare.

---

## BLOCCO 4 — Numero sentenza e data mancanti

### Recupero data dai metadati

Con poppler, `pdfinfo`: `CreationDate` ≈ data redazione/firma (per art. 429 c.p.c. ≈ data udienza);
`ModDate` ≈ data deposito BDM o firma successiva (stima plausibile della pubblicazione). **Senza poppler**:
l'agente apre il PDF e ricava/stima la data dal contenuto. Quando si usa una data stimata, dichiararlo in
scheda (campo "Note operative": "Data stimata da metadata PDF (`ModDate`)" o equivalente) e nella riga di
indice (campo `PercorsoBDM`).

### Stati

Numero non disponibile ne nel testo ne nei metadati → **PARZIALE**, filename `SentN-NA-NA`, scheda "Numero
da reperire da BDM". Sola incertezza sulla data, stimata in modo plausibile → resta **COMPLETO**, purche la
stima sia dichiarata; la verifica successiva potra aggiornare la riga senza ricreare il PDF.

---

## BLOCCO 5 — Filtro di perimetro materiale

Applicare **solo se** `perimetro.attivo = true`. Se `false`, ogni sentenza individuata e archiviata e
nessun filtro automatico esclude (resta comunque la classificazione procedimentale del BLOCCO 6).

### Criterio

`perimetro.include_descrizione` definisce cosa rientra (e cosa e PERTINENTE SECONDARIO);
`perimetro.esclude_descrizione` cosa va escluso e cancellato con log.

### Pattern automatici

Applicare, case-insensitive, i `perimetro.pattern_fuori_perimetro[]` (ciascuno con `nome`, `regex`,
`categoria`). Ogni match → FUORI PERIMETRO con la `categoria` come motivo di log. I pattern marcati come
PERTINENTE SECONDARIO (es. NASpI/dimissioni, Fondo di Garanzia) → INCLUDE nella materia indicata.

### Tabella decisionale

| Esito pattern | Decisione | Categoria log |
|---|---|---|
| match pattern FUORI PERIMETRO | FUORI PERIMETRO | la `categoria` del pattern |
| match pattern PERTINENTE SECONDARIO | INCLUDE (materia indicata) | — |
| nessun match fuori perimetro | PERTINENTE / DA VERIFICARE | secondo materia |

### Casi limite

Se il pattern e ambiguo (es. dubbio sulla qualifica del ricorrente), inserire in `00_DA_VERIFICARE` o
chiedere con `AskUserQuestion`. Non cancellare mai al buio.

---

## BLOCCO 6 — Classificazione provvedimenti procedimentali

L'archivio raccoglie **sentenze** (definitive e non definitive ex art. 429 c.p.c.) e gli eventuali
**provvedimenti autonomi** previsti dal profilo (es., per il lavoro, ordinanze cautelari ex artt. 671 e
700 c.p.c. in materia 14). Tutti gli altri provvedimenti del fascicolo (verbali, decreti gestionali,
ordinanze istruttorie, fissazioni, designazioni, differimenti, conciliazioni, dispositivi separati) **non**
si archiviano e si cancellano con log.

### Pattern

Usare `perimetro.pattern_classificazione_procedimentale[]`, con campo `tipo`:
`sentenza_archivio`, `cancella_dispositivo_separato`, `cancella_procedimentale`,
`materia_14_sequestro`, `materia_14_700` (vedi `docs/ESEMPI_PERIMETRO.md`).

### Albero decisionale

1. Se matcha un pattern `cancella_dispositivo_separato` → dispositivo separato: **non archiviare, cancellare**
   (la sentenza completa arrivera con header proprio).
2. Se matcha un pattern `materia_14_*` e il provvedimento ha forma di ordinanza autonoma (intestazione tipo
   `IL GIUDICE/IL TRIBUNALE ... sciogliendo la riserva ... P.Q.M.` con dispositivo cautelare): provvedimento
   autonomo → archiviare nella materia indicata col **prefisso `OrdN-`** (es.
   `2025-12-29_Asti_OrdN-1278-2025_RG-1278-1-2025_Giud-LOBELLO_SequestroConservativo_Rigettato.pdf`).
   In scheda, `TipoProvvedimento` = "Ordinanza cautelare ex art. 671 c.p.c." o "Ordinanza ex art. 700 c.p.c.".
3. Se matcha `sentenza_archivio` (header `Sentenza n. .../...` o forma "ha pronunciato la seguente SENTENZA")
   e non e dispositivo separato → sentenza candidata all'archivio.
4. Se matcha un pattern `cancella_procedimentale` (e non i `materia_14_*`) → procedurale: **cancellare con log**.
5. Se nessun pattern matcha → **ferma il batch e chiedi**.

### Verifica prima della cancellazione massiva

Prima di cancellare massivamente procedimentali, generare la lista aggregata per RG e tipo e farla validare
con `AskUserQuestion` **quando il batch supera 50 file**. Sotto 50, procedere con log e report finale.

---

## BLOCCO 7 — Log delle cancellazioni

### Posizione

```
<RADICE>\00_FUORI_PERIMETRO\log_cancellazioni_fuori_perimetro.csv
<RADICE>\00_FUORI_PERIMETRO\log_cancellazioni_procedimentali.csv
```

### Header

```
fuori perimetro (14 col, BOM):
"DataCancellazione","Sessione","FileSorgente","MD5","SizeBytes","Tribunale","RG","NumeroProvvedimento","DataPubblicazione","Giudice","Parti","Oggetto","MotivoEsclusione","CategoriaPerimetro"

procedimentali (12 col, BOM):
"DataCancellazione","Sessione","FileSorgente","MD5","SizeBytes","Tribunale","RG","TipoProvvedimento","DataProvvedimento","Giudice","Motivo","Categoria"
```

### Regola (INVARIANTE)

Per ogni file da cancellare: calcolare **MD5 e dimensione prima** di rimuovere, scrivere la riga nel log
corrispondente, ed eseguire la rimozione **solo dopo** aver scritto la riga. **Mai cancellare senza log.**
Il campo "Sessione" e una stringa libera (es. "batch-N cleanup procedimentali") per l'audit.

### Audit periodico

Almeno una volta al mese, controllare la consistenza dei log (conteggio righe via CSV reader, gestendo i
newline interni ai campi). Disallineamenti = corruzione → escalation.

---

## BLOCCO 8 — Doppia archiviazione per fattispecie cumulative

Quando una sentenza tratta piu materie:

- **Materia primaria** = quella su cui poggia la ratio decidendi prevalente; in dubbio chiedere con `AskUserQuestion`.
- PDF fisicamente in `PDF\` della **primaria**; scheda in `SCHEDE\` della primaria.
- Riga primaria in `indice_<primaria>.csv` con `IndiceRiferimento` = `indice_<primaria>.csv`.
- Riga secondaria in `indice_<secondaria>.csv` con `IndiceRiferimento` =
  `indice_<primaria>.csv (rinvio: archiviazione cumulativa in <primaria>; vedi PDF in <primaria>\PDF\)`.
- **Una sola** riga nell'`indice_generale.csv`, con `IndiceRiferimento` = `indice_<primaria>.csv`.
- **Niente duplicazione fisica del PDF**: la doppia archiviazione e solo a indice (per cross-ricerca).
- In scheda: campo "Materia" con etichette "primaria"/"secondaria"; "Note operative" con
  "Archiviazione cumulativa: PDF in <primaria>; riga di rinvio anche in indice <secondaria>".

---

## BLOCCO 9 — Self-check perimetrale dell'archivio preesistente

All'avvio, in fase di assessment (solo se `perimetro.attivo = true`): applicare i pattern del BLOCCO 5 ai
campi `Fattispecie` e `Sottofattispecie` delle righe di `indice_generale.csv`. Ogni hit fuori perimetro
genera una segnalazione, **senza modificare nulla**. Proporre con `AskUserQuestion` come gestirle: lasciare
invariate (eccezione esplicita); spostare in `00_FUORI_PERIMETRO\PDF\<motivo>\` conservando scheda e voce di
indice; eliminare con log dedicato. La sanatoria adotta lo stato `FUORI_PERIMETRO` (BLOCCO 11).

---

## BLOCCO 10 — File BDM di tribunali fuori perimetro

Un file e "altro tribunale" se nel testo manca il pattern dell'ufficio-filtro del profilo e compaiono altri
uffici (`TRIBUNALE DI <Altro>`, `CORTE D'APPELLO DI ...`, `CORTE DI CASSAZIONE`).

- **Default**: nessuna azione automatica; restano in Downloads.
- Su richiesta: spostare in `00_DA_VERIFICARE\ALTRI_TRIBUNALI\<Tribunale>\` senza creare schede ne aggiornare indici.
- **Cassazione e Corti d'Appello** sono fonti dottrinali, non merito locale: lasciare in Downloads o
  spostare in `00_DA_VERIFICARE\CASSAZIONE\` / `00_DA_VERIFICARE\CORTE_APPELLO\` se l'utente lo desidera.

---

## BLOCCO 11 — Stati ammessi (INVARIANTE)

`COMPLETO`, `PARZIALE`, `DUPLICATO`, `ARRESTATO`, `FUORI_PERIMETRO`.

- **COMPLETO** (cumulativi): PDF allineato a scheda e indici (stesso nome); numero certo nel filename; data
  di pubblicazione certa (anche stimata da metadati, se dichiarata); materia certa; esito certo; motivazione
  letta integralmente fino a 15 pagine, oltre lettura dispositivo + estratti dichiarata in scheda. Le non
  definitive ex art. 429 c.p.c. sono sentenze normali: PARZIALE non e automatico.
- **PARZIALE**: numero non reperibile ne testo ne metadati; data totalmente assente; materia incerta in
  attesa di decisione; esito incerto (solo dispositivo, motivazione ambigua); motivazione non letta
  integralmente per sentenze lunghe con riserva di completamento.
- **DUPLICATO**: sentenza (RG+numero+anno) gia in archivio. Il file in Downloads si cancella con log; se
  differisce per versione, applicare BLOCCO 2.
- **ARRESTATO**: impossibilita tecnica (PDF corrotto, struttura indice inattesa, errore di scrittura,
  conflitto perimetrale non risolto). Produrre mini-report e chiedere.
- **FUORI_PERIMETRO**: solo per voci d'archivio **gia esistenti** emerse fuori perimetro al self-check
  (BLOCCO 9). **Mai** in prima archiviazione (li il fuori perimetro si cancella con log). Modalita con
  conferma `AskUserQuestion`: mantenere la riga d'indice; spostare il PDF in
  `00_FUORI_PERIMETRO\PDF\<categoria>\`; scheda di norma lasciata in `SCHEDE\` della materia originaria
  (replica ammessa); aggiornare `Stato`=`FUORI_PERIMETRO`, `NomeFileLocale`, `PercorsoBDM` (vecchio+nuovo,
  data e motivo); allineare anche l'indice specifico (e l'altro indice se voce cumulativa); log dedicato.
  Le voci `FUORI_PERIMETRO` restano contate nell'indice generale ma escluse dalle statistiche di pertinenza.

---

## BLOCCO 12 — Rigenerazione del prospetto riepilogativo HTML

A fine di ogni micro-batch (`ambiente.batch_size`, default 5), e comunque a chiusura per stop condition o
esaurimento file, rigenerare `00_INDICI\prospetto_riepilogativo.html`.

- Se `python_disponibile = true`: eseguire
  `python "<RADICE>\00_INDICI\genera_prospetto.py" --radice "<RADICE>"`.
  Output atteso: `OK: scritto ...prospetto_riepilogativo.html` + conteggi.
- Se `python_disponibile = false`: l'agente legge `indice_generale.csv` e **scrive direttamente** l'HTML
  (tabella filtrabile per data/ufficio/giudice/fattispecie/esito/stato/principio), con lo stesso scopo.

**Non bloccante**: se la rigenerazione fallisce (errore Python, file in lock, permessi), il batch non si
arresta. Segnalare nel mini-report e lasciare all'utente la decisione di rilanciare. Qualita del prospetto:
`Esito` deve iniziare con una macro-categoria riconoscibile (Accolto, Accolto parzialmente, Rigettato,
Rigettato integralmente, Cessata materia, Inammissibile); `NormeRichiamate` nello standard "art. N c. M
legge/codice del GG/MM/AAAA n. XX"; `Principio` come massima sintetica autonoma.

Rigenerare in via obbligatoria: a fine di ogni micro-batch (dopo l'aggiornamento di indice generale e
specifico, prima della conferma sul batch successivo); a fine sessione (anche se l'ultimo batch e < batch_size);
dopo qualsiasi intervento manuale su `indice_generale.csv`.

---

## Sequenza obbligatoria per ogni provvedimento (INVARIANTE — non saltare passaggi)

1. Verificare il perimetro (BLOCCO 5, se attivo) e classificare il provvedimento (BLOCCO 6).
2. Verificare se gia presente (cross-check RG + numero + anno su indice specifico e generale): se DUPLICATO → BLOCCO 2.
3. Individuare il PDF in Downloads (il nome BDM e tipo `NNNNNs.pdf`); verificare la corrispondenza con gli estremi prima di procedere.
4. Determinare la cartella di destinazione (BLOCCO 1). Se materia ambigua → BLOCCO 8 o chiedere.
5. Copiare da Downloads alla destinazione, rinominando secondo lo standard (BLOCCO 1).
6. Verificare l'integrita con **MD5 sorgente/destinazione**. Mismatch → ARRESTATO.
7. Verificare che il file rinominato sia nella sottocartella corretta.
8. Aprire `00_MODELLI\modello_scheda_forense.txt` e compilare la scheda dal contenuto del PDF.
9. Salvare la scheda in `SCHEDE\` con nome coerente al PDF (stessa base, `.txt`).
10. Aggiornare l'indice specifico della materia (header 27 col, CRLF, BOM preservato).
11. Aggiornare l'indice generale `00_INDICI\indice_generale.csv`.
12. Se doppia archiviazione (BLOCCO 8), aggiungere la riga di rinvio nell'indice secondario.
13. Registrare lo stato (BLOCCO 11).
14. **Cancellare il file sorgente da Downloads solo dopo la verifica MD5 (passo 6) e il completamento dei passi precedenti.**
15. Passare al provvedimento successivo.
16. A fine micro-batch (ogni `batch_size`) o a fine sessione, rigenerare il prospetto (BLOCCO 12, non bloccante).

---

## Regola fondamentale

Le cartelle personali BDM hanno funzione solo ausiliaria di triage. Non sostituiscono l'archiviazione locale,
la scheda forense e l'indice.

## Stop conditions obbligatorie

Fermarsi e produrre mini-report di arresto se: il config manca o il percorso di destinazione non e chiaro;
il PDF non e individuabile in Downloads con certezza; spostamento/rinomina falliscono; MD5
sorgente/destinazione non coincide; non si riesce ad aggiornare scheda o indice; raggiunto il limite batch;
dubbio serio su pertinenza/duplicazione/versione/fattispecie cumulativa; una sentenza in archivio risulta
fuori perimetro al self-check (BLOCCO 9).

**Non** sono stop condition (operazioni non bloccanti): il fallimento della rigenerazione del prospetto
(BLOCCO 12) — segnalare e lasciare all'utente la decisione di rilanciare.

Il mini-report di arresto contiene: provvedimento interessato, fase di arresto, ultima operazione riuscita,
operazione non riuscita, istruzione richiesta all'utente.
