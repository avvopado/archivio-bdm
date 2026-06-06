# Changelog

Tutte le modifiche rilevanti a questo plugin sono documentate qui.
Formato ispirato a [Keep a Changelog](https://keepachangelog.com/it/1.1.0/);
versionamento [SemVer](https://semver.org/lang/it/).

## [1.0.0] — prima release distribuibile

Prima versione pacchettizzata come plugin Cowork, derivata dalle skill personali
`asti-lic` (ricerca) e `batch-index` v3.1 (indicizzazione).

### Aggiunto
- **Architettura a due strati**: nucleo invariante (nelle skill) + strato configurabile
  (`archivio.config.json` nella radice dell'archivio, fuori dal plugin).
- **`bdm-setup`**: wizard di prima configurazione (intervista, rilevamento ambiente, generazione di config,
  struttura cartelle, indici CSV con BOM, modello scheda, script prospetto, scheda profilo ricerca).
- **`bdm-ricerca`**: generalizzazione di `asti-lic`, parametrica via "scheda profilo ricerca" (poiche in
  Chrome non c'e accesso al filesystem).
- **`bdm-archivio`**: generalizzazione di `batch-index` v3.1; carica il config come passo 0 e parametrizza
  materie, percorsi, perimetro, rinomina e header indice.
- **Fallback Python/poppler opzionali**: prospetto HTML, data da metadati e confronto testo degradano in
  modo sicuro quando gli strumenti non sono installati, senza mai violare il nucleo (MD5 + log prima di ogni
  cancellazione).
- **Template e documentazione**: `archivio.config.template.json`, profilo di esempio lavoro/Asti,
  `modello_scheda_forense.txt`, `header_indice.csv`, `genera_prospetto.py`, `struttura_cartelle.md`,
  `docs/SCHEMA_INVARIANTE.md`, `docs/ESEMPI_PERIMETRO.md`, README e guida di personalizzazione.

### Preservato (nucleo invariante)
- Sequenza obbligatoria a 16 passi, verifica MD5 pre-cancellazione, deduplica RG+numero+anno, doppio log
  delle cancellazioni, 5 stati univoci, doppia archiviazione solo a indice, stop conditions, handoff
  Chrome→Cowork, versione canonica pseudonimizzata.
