# Struttura cartelle dell'archivio

Il wizard `/bdm-setup` crea questa struttura sotto la **radice locale** indicata nel config
(`ambiente.radice_locale`). Qui sotto la mappa, per riferimento e per ricostruzione manuale.

```
<RADICE>\
├── 00_CONFIG\
│   └── archivio.config.json              <-- LA TUA configurazione (cuore della personalizzazione)
├── 00_DA_VERIFICARE\
│   ├── ALTRI_TRIBUNALI\                   sottocartelle per tribunale (Alessandria\, Torino\, ...)
│   ├── CASSAZIONE\
│   └── CORTE_APPELLO\
├── 00_FUORI_PERIMETRO\
│   ├── PDF\                               sottocartelle per categoria (ATA_DOCENTI\, GESTIONE_AUTONOMI\, ...)
│   ├── SCHEDE\
│   ├── log_cancellazioni_fuori_perimetro.csv
│   └── log_cancellazioni_procedimentali.csv
├── 00_INDICI\
│   ├── indice_generale.csv               header 27 colonne, BOM UTF-8, CRLF
│   ├── genera_prospetto.py               (solo se Python disponibile)
│   └── prospetto_riepilogativo.html       (artefatto derivato, rigenerato a fine micro-batch)
├── 00_MODELLI\
│   └── modello_scheda_forense.txt
│
└── <una cartella per ciascuna materia del config>\
    ├── PDF\                              (+ eventuali sottocartelle per fattispecie)
    ├── SCHEDE\
    └── INDICI\
        └── indice_<materia>.csv          stesso header 27 colonne, BOM, CRLF
```

## Regole

- Ogni materia dichiarata in `materie[]` del config genera una cartella con la terna `PDF\` + `SCHEDE\` + `INDICI\`.
- Le `sottocartelle_pdf` del config diventano sottocartelle dentro `PDF\` di quella materia.
- I `progetti_multiforo[]` generano cartelle sotto `MULTIFORO\` con la stessa terna.
- Gli indici (generale e specifici) condividono **lo stesso header a 27 colonne** con BOM UTF-8 e righe CRLF.
- La cartella `00_CONFIG` sta nella radice dell'archivio, **non nel plugin**: gli aggiornamenti del plugin non la toccano.
