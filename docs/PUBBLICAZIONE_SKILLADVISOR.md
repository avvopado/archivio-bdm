# Pubblicazione su SkillAdvisor (gruppo Giuristi AI)

Piattaforma: https://micheleloi.github.io/skill-sharing-giuristi-x/
La pubblicazione avviene **tramite form sul sito** (pulsante "Condividi le tue istruzioni"),
non via pull request su GitHub. Il codice del plugin vive su una repo GitHub linkata dal form.
La piattaforma e **append-only**: per aggiornare, pubblica una nuova versione (v2), non editare.

Qui sotto i testi pronti da incollare nei campi del form.

---

## Campo: Tipo contributo
Tua (opera propria).

## Campo: Tipo artifact
Orchestrazione MCP (in subordine: SKILL.md formale).

## Campo: Titolo
archivio-bdm — Archivio locale di giurisprudenza di merito (BDM)

## Campo: Area giuridica
Diritto del lavoro (riconvertibile a qualsiasi materia — strumento trasversale).

## Campo: Descrizione
Plugin per Claude Cowork che costruisce e mantiene un archivio locale di giurisprudenza
di merito a partire dalla Banca Dati di Merito (BDM) del Ministero della Giustizia.
Flusso in due fasi interamente gestite in Claude: (1) ricerca e scarico delle sentenze
con Claude in Chrome su sessione autenticata CIE/SPID/CNS; (2) indicizzazione forense in
Cowork (spostamento da Downloads, rinomina standard, verifica MD5, scheda forense, indici
CSV a 27 colonne, log delle cancellazioni, stati univoci, doppia archiviazione a indice,
prospetto HTML). Architettura a due strati: un nucleo invariante (la disciplina operativa,
non modificabile) e uno strato configurabile (archivio.config.json: tribunale, materie,
percorsi, perimetro, studio) che ogni collega adatta alla propria realta tramite un wizard
o a mano, senza alterare lo schema logico. Include un profilo di esempio per il diritto del
lavoro (Tribunale di Asti, 14 materie) riconvertibile ad altre materie. Python e poppler
sono opzionali (fallback sicuri). Tre skill: bdm-setup (wizard), bdm-ricerca (Chrome),
bdm-archivio (Cowork).

## Campo: when_to_use (se richiesto)
Quando un avvocato vuole creare/mantenere un archivio locale e ricercabile di sentenze di
merito di un dato tribunale, scaricandole dalla BDM e indicizzandole con scheda forense e
indici, in modo disciplinato e tracciabile.

## Campo: Riferimenti normativi (opzionale)
art. 429 c.p.c.; artt. 671 e 700 c.p.c. (provvedimenti cautelari); art. 28 L. 300/1970
(per il profilo lavoro). GDPR per il trattamento dei dati dei provvedimenti.

## Campo: GitHub repo link
<INSERISCI QUI L'URL DELLA TUA REPO PUBBLICA, es. https://github.com/<utente>/archivio-bdm>

## Campo: Testo istruzione
Incollare il contenuto di skills/bdm-archivio/SKILL.md (skill principale, rappresentativa),
premettendo una riga: "Plugin completo (3 skill + template + docs) nella repo GitHub linkata."

## Campo: Licenza
CC BY-SA 4.0 (default della piattaforma; coerente con il file LICENSE della repo).

---

## Checklist pre-pubblicazione
- [ ] Repo GitHub pubblica creata e push effettuato.
- [ ] Profilo di esempio genericizzato (nessun username/percorso personale sensibile).
- [ ] File LICENSE presente (CC BY-SA 4.0).
- [ ] README e GUIDA_PERSONALIZZAZIONE leggibili dalla repo.
- [ ] Link repo inserito nel form.
