---
name: bdm-ricerca
description: "Ricerca e scarico di provvedimenti di merito nella Banca Dati di Merito (BDM) del Ministero della Giustizia via Claude in Chrome, su sessione gia autenticata (CIE/SPID/CNS). Imposta filtri strutturati e parole chiave controllate, legge le card, deduplica, classifica (PERTINENTE/PERTINENTE SECONDARIO/DA VERIFICARE/FUORI PERIMETRO), scarica i PDF dal viewer in Downloads e produce la tabella di handoff per bdm-archivio. Configurabile per qualsiasi tribunale e materia tramite la scheda profilo ricerca generata da bdm-setup. USARE quando l'utente vuole cercare/scaricare sentenze dalla BDM. Non accede al filesystem locale: rinomina, archiviazione, schede e indici spettano a bdm-archivio in Cowork."
version: "1.0.0"
author: "Studio Legale Padovani"
---

# bdm-ricerca — ricerca e scarico dalla BDM (Claude in Chrome)

## Ambiente operativo

Gira con **Claude in Chrome** su una sessione BDM (`bdp.giustizia.it`) **gia autenticata** dall'utente.
**Non** ha accesso al filesystem locale: spostamento, rinomina, schede e indici spettano a **bdm-archivio**
in Cowork, in sessione separata.

## Parametrizzazione — scheda profilo ricerca (obbligatoria)

Siccome in Chrome non c'e accesso al filesystem, questa skill **non legge il config**. All'avvio chiede
all'utente di **incollare la "scheda profilo ricerca"** generata da `bdm-setup` (file
`00_CONFIG\scheda_profilo_ricerca.txt`). Da essa ricava: ufficio-filtro, tribunali in perimetro,
autenticazione, parole chiave controllate (con eventuali refusi della UI da usare alla lettera),
descrizione del perimetro (include/esclude), materie e sotto-fattispecie disponibili.

Se l'utente non incolla la scheda profilo, chiederla prima di iniziare. In mancanza, chiedere almeno:
ufficio-filtro e parole chiave/materia da cercare.

## Parametri iniziali obbligatori

Prima di iniziare, chiedere sempre (oltre alla scheda profilo):

1. periodo temporale su Data pubblicazione;
2. numero massimo di risultati da processare;
3. batch massimo di apertura/verifica/download;
4. se usare solo "Provvedimenti" o anche "Abstract";
5. quali materie/fattispecie cercare (tutte quelle del profilo o un sottoinsieme);
6. temi da includere;
7. temi da escludere.

Se manca uno di questi dati, non iniziare.

## Autenticazione

L'utente si autentica (CIE/SPID/CNS, secondo profilo) su `bdp.giustizia.it` **prima** di avviare la skill.
La skill opera sulla sessione gia aperta e non gestisce il processo di autenticazione.

## Percorso di accesso alla ricerca

1. Verificare di essere sulla Home Page BDM dopo l'autenticazione.
2. Selezionare "Provvedimenti" nella sezione Ricerche.
3. Nel campo di testo digitare il criterio e selezionare il **filtro strutturato** dalla lista proposta
   (es. Ufficio: l'ufficio-filtro del profilo).
4. Aggiungere progressivamente i filtri per affinare.

## Regole di ricerca

- Limitare sempre la ricerca all'**ufficio-filtro** del profilo (filtro Ufficio).
- Privilegiare la **parola chiave controllata** della UI rispetto al full-text.
- Usare le voci controllate del profilo. **Se la UI espone una voce con un refuso** (indicato nel profilo),
  usarla **alla lettera, senza correggerla**.
- Se la parola chiave controllata non produce risultati sufficienti, passare in subordine al full-text
  (filtro "Testo").
- Escludere i temi fuori perimetro indicati dal profilo/utente.
- Usare gli operatori logici AND, OR, NOT disponibili nella sezione Strumenti.
- Salvare la ricerca con "Salva ricerca" quando il set di filtri e stabile e riutilizzabile.

## Navigazione alternativa tramite Archivio

Se la ricerca per parola chiave e difficile da filtrare, usare il percorso strutturato:
`Archivio > [Distretto] > [Ufficio] > [Materia] > [Anno] > [Mese] > Provvedimenti`.
Garantisce copertura completa per periodo e materia.

## Lettura della card

Per ogni risultato leggere: tipo e numero provvedimento; N.R.G.; date di deposito e pubblicazione; ufficio;
materia/ruolo; giudice assegnatario; parole chiave associate; riferimenti normativi (se presenti).

## Classificazione obbligatoria

Ogni risultato e classificato come: **PERTINENTE**, **PERTINENTE SECONDARIO**, **DA VERIFICARE**,
**FUORI PERIMETRO**, secondo la descrizione del perimetro nel profilo. Quando possibile dalla card,
indicare anche la **sotto-fattispecie** tra quelle dichiarate nel profilo.

## Procedura di download

Per ogni provvedimento PERTINENTE o PERTINENTE SECONDARIO (e DA VERIFICARE se incluso nelle istruzioni di avvio):

1. Cliccare "Mostra" sulla card.
2. Attendere il caricamento completo del viewer BDM.
3. Cliccare "Scarica" in alto a destra nel viewer.
4. Il file viene salvato in Downloads (Chrome impostato con download automatico senza dialogo).
5. Registrare il nome del file scaricato e associarlo agli estremi del provvedimento.
6. Cliccare "Chiudi" e passare al successivo.

> Nota sulla versione: la BDM puo offrire la versione **pseudonimizzata** (pubblica) e/o **in chiaro**.
> Quando disponibile, scaricare la **pseudonimizzata** (e' la versione canonica d'archivio). Se scarichi
> anche altre versioni, segnalalo nella tabella: sara bdm-archivio a tenere la canonica e a loggare le altre.

## Organizzazione in cartelle personali BDM (facoltativo)

Per i pertinenti, usare "Organizza" sulla card e collocarli in una cartella personale BDM dedicata
(da creare la prima volta). Funzione **solo ausiliaria di triage**: non sostituisce l'archivio locale.

## Deduplica

In presenza di pubblicazioni multiple della stessa decisione: segnalare il duplicato; conservare distinta
una versione solo se ha utilita autonoma; non gonfiare il conteggio delle sentenze utili.

## Batch limit

Non superare il batch autorizzato. Raggiunto il limite, fermarsi e chiedere conferma.

## Output finale obbligatorio — tabella di handoff

Restituire una tabella con le colonne:

```
N. | Tipo | Numero | N.R.G. | DataPubblicazione | Giudice | ParoleChiave | Fattispecie | Classificazione | NomeFileScaricato
```

E' il testo da copiare e incollare in Cowork per avviare `bdm-archivio`.

## Handoff obbligatorio

Formula finale:

> "La ricerca e conclusa. I provvedimenti utili sono stati selezionati, classificati e scaricati nella
> cartella Downloads. Copia la tabella sopra e incollala in Cowork attivando la skill **bdm-archivio** per
> eseguire spostamento, rinomina, archiviazione, scheda forense e aggiornamento indice. Non procedo a quella
> fase senza attivazione separata in Cowork."
