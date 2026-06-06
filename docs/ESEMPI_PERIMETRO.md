# Come scrivere il filtro di perimetro

Il "perimetro" e l'insieme di regole che decide se un provvedimento scaricato dalla BDM:

- **rientra** (va archiviato),
- e' **pertinente secondario** (rientra ma in una materia di confine),
- e' **fuori perimetro** (va cancellato con log),
- o e' un **provvedimento procedimentale** (verbale, fissazione, ecc.: va cancellato con log).

Tutto questo vive in `perimetro` dentro `archivio.config.json`. Puoi anche **disattivarlo**
(`"attivo": false`): in tal caso ogni sentenza individuata viene archiviata e nessun filtro
automatico esclude nulla (utile per chi vuole un archivio onnicomprensivo di un singolo ufficio/materia).

## Struttura

```jsonc
"perimetro": {
  "attivo": true,
  "include_descrizione": "...in parole tue, cosa rientra...",
  "esclude_descrizione": "...in parole tue, cosa va escluso...",
  "pattern_fuori_perimetro": [
    { "nome": "PATTERN_XXX", "regex": "...", "categoria": "Etichetta per il log" }
  ],
  "pattern_classificazione_procedimentale": [
    { "nome": "PATTERN_YYY", "regex": "...", "tipo": "cancella_procedimentale" }
  ]
}
```

## Regole sulle regex

- Sono applicate **case-insensitive** sul testo del PDF.
- Sintassi: regex standard (stile Python `re`). Nel JSON il backslash va **raddoppiato**:
  `\\s` per `\s`, `\\.` per `\.`, `\\d` per `\d`.
- `categoria` finisce nel campo `MotivoEsclusione`/`CategoriaPerimetro` del log: scegli etichette
  brevi e stabili (diventano cartelle in `00_FUORI_PERIMETRO\PDF\<categoria>\`).

## Valori di `tipo` per i pattern procedimentali

| `tipo` | Significato | Azione |
|---|---|---|
| `sentenza_archivio` | E' una sentenza da archiviare | Procede con la sequenza |
| `cancella_dispositivo_separato` | Dispositivo letto in udienza ex art. 429 c.p.c. | Cancella con log (la sentenza completa arrivera dopo) |
| `cancella_procedimentale` | Verbale, fissazione, ordinanza istruttoria, ecc. | Cancella con log |
| `materia_14_sequestro` | Ordinanza cautelare ex art. 671 c.p.c. | Archivia in materia cautelari (prefisso `OrdN-`) |
| `materia_14_700` | Ordinanza ex art. 700 c.p.c. | Archivia in materia cautelari (prefisso `OrdN-`) |

> Nota: i `tipo` `materia_14_*` presuppongono una materia cautelari nel tuo config. Se la tua
> materia non e il lavoro, rinomina liberamente queste categorie o rimuovile.

## Esempio: riconvertire il perimetro ad altra materia (es. locazioni)

```jsonc
"perimetro": {
  "attivo": true,
  "include_descrizione": "Controversie su contratti di locazione abitativa e commerciale, sfratti, morosita, equo canone.",
  "esclude_descrizione": "Comodato, usufrutto, diritti reali, esecuzioni per rilascio gia in fase esecutiva.",
  "pattern_fuori_perimetro": [
    { "nome": "PATTERN_ESECUZIONE_RILASCIO", "regex": "ufficiale\\s+giudiziario.{0,60}rilascio|esecuzione\\s+per\\s+rilascio", "categoria": "Esecuzione rilascio" }
  ],
  "pattern_classificazione_procedimentale": [
    { "nome": "PATTERN_SENTENZA_HEADER", "regex": "Sentenza\\s+n\\.\\s*\\d+/\\d+", "tipo": "sentenza_archivio" },
    { "nome": "PATTERN_VERBALE", "regex": "Verbale\\s+di\\s+udienza", "tipo": "cancella_procedimentale" }
  ]
}
```

## Consiglio

Parti sempre dal profilo di esempio `templates/profilo_ESEMPIO_lavoro_asti.json`, che contiene un set
completo e collaudato di pattern per il diritto del lavoro. Modifica le descrizioni e i pattern, prova
su un piccolo batch (5 file) e affina. In caso di pattern ambiguo, la skill mette il file in
`00_DA_VERIFICARE` o chiede conferma: non cancella mai al buio.
