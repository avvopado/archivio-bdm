# Guida alla personalizzazione

Questo plugin e fatto per essere adattato alla **tua** realta (tribunale, materia, percorsi) **senza
toccare lo schema logico-operativo**. Tutte le personalizzazioni legittime passano da un solo file:

```
<RADICE>\00_CONFIG\archivio.config.json
```

Puoi generarlo/aggiornarlo col wizard `/bdm-setup`, oppure editarlo a mano seguendo questa guida.
Prima di toccare il nucleo, leggi `docs/SCHEMA_INVARIANTE.md`: spiega cosa NON si cambia e perche.

---

## 1. Cambiare studio, foro, percorsi

```jsonc
"studio":   { "nome": "Studio Legale Rossi", "foro_principale": "Cuneo" },
"ambiente": {
  "radice_locale":  "D:\\Archivio_Giurisprudenza",
  "downloads_path": "C:\\Users\\rossi\\Downloads",
  "batch_size": 5
}
```

Se cambi `radice_locale` su un archivio gia popolato, **sposta anche i contenuti**: la radice e il punto da
cui tutto pende.

## 2. Cambiare tribunale / ufficio-filtro

```jsonc
"ricerca_bdm": {
  "autenticazione": "SPID",
  "ufficio_filtro": "Tribunale di Cuneo",
  "tribunali_in_perimetro": ["Cuneo"],
  "parole_chiave_controllate": ["LICENZIAMENTO", "..."]
}
```

L'`ufficio_filtro` e quello che `bdm-ricerca` usa nel filtro Ufficio della BDM e che `bdm-archivio` usa per
riconoscere i file "di altri tribunali" (BLOCCO 10).

## 3. Aggiungere, togliere o rinominare materie

Ogni voce di `materie[]` genera una cartella con `PDF\` + `SCHEDE\` + `INDICI\`:

```jsonc
{ "codice": "15", "cartella": "15_PART_TIME", "indice": "indice_part_time.csv",
  "sottocartelle_pdf": ["Supplementare", "Straordinario"] }
```

Dopo aver editato il config a mano, **rilancia `/bdm-setup`** (che crea le nuove cartelle/indici mancanti
senza toccare l'esistente) oppure crea a mano cartelle e indice (header 27 colonne, BOM, CRLF — vedi
`templates/header_indice.csv`).

> Non rimuovere una materia che contiene gia provvedimenti senza prima spostarli: perderesti il collegamento
> tra indice e PDF.

## 4. Modificare il perimetro

Vedi la guida dedicata `docs/ESEMPI_PERIMETRO.md`. In sintesi:

- `perimetro.attivo`: `true` filtra, `false` archivia tutto (nessun filtro automatico).
- `include_descrizione` / `esclude_descrizione`: in parole tue.
- `pattern_fuori_perimetro[]`: regex per scartare con log (ricorda: nel JSON i backslash si raddoppiano).
- `pattern_classificazione_procedimentale[]`: regex per distinguere sentenze / dispositivi separati /
  procedimentali / provvedimenti autonomi.

## 5. Cambiare il template del nome file

```jsonc
"rinomina": { "template": "{data}_{ufficio}_SentN-{num}-{anno}_RG-{rg}-{annoRG}_Giud-{giudice}_{fattispecie}_{esito}.pdf" }
```

Segnaposto disponibili: `{data}` (ISO AAAA-MM-GG), `{ufficio}`, `{num}`, `{anno}`, `{rg}`, `{annoRG}`,
`{giudice}` (COGNOME maiuscolo, parole unite), `{fattispecie}`, `{esito}`.
Vincolo invariante: il nome deve restare **deterministico e univoco**, e la base del nome deve coincidere tra
PDF, scheda `.txt` e righe di indice.

## 6. Riconvertire il plugin ad un'altra materia (es. da lavoro a locazioni)

1. Lancia `/bdm-setup` e scegli "profilo nuovo da zero" (oppure copia `templates/archivio.config.template.json`).
2. Definisci le tue materie in `materie[]`.
3. Riscrivi `perimetro` (descrizioni + pattern) con i criteri della nuova materia (vedi esempio locazioni in
   `docs/ESEMPI_PERIMETRO.md`).
4. Aggiorna `ricerca_bdm` (ufficio, parole chiave).
5. Rigenera la scheda profilo ricerca (la produce il wizard) per `bdm-ricerca`.

Lo schema logico (sequenza, MD5, dedup, log, stati, prospetto) resta identico: e questo che garantisce che
l'archivio resti integro e tracciabile qualunque sia la materia.

---

## Cosa NON modificare

Numero/ordine delle 27 colonne dell'indice, encoding BOM e CRLF, i 5 stati, la regola "MD5 e log prima di
ogni cancellazione", la doppia archiviazione solo a indice, le stop conditions, la separazione
Chrome/Cowork. Dettaglio e motivazioni in `docs/SCHEMA_INVARIANTE.md`.

---

## Condivisione tra colleghi

- **Distribuisci il plugin** (repository git): contiene solo nucleo + template, **nessun dato** dello studio.
- Ogni collega lancia `/bdm-setup` e ottiene il **proprio** `archivio.config.json` nella propria radice.
- Gli aggiornamenti del plugin (`git pull`) migliorano la disciplina senza toccare i config dei colleghi.
- Il file `templates/profilo_ESEMPIO_lavoro_asti.json` e solo un **esempio di riferimento**, non una
  configurazione attiva: nessun dato sensibile, solo la struttura delle materie del lavoro.
