# Schema invariante — cosa NON modificare

Questo plugin separa due strati:

- **Strato configurabile** → `archivio.config.json` (tribunale, materie, percorsi, perimetro, nome studio).
  Modificalo liberamente: e fatto per essere adattato alla tua realta.
- **Nucleo invariante** → la disciplina operativa codificata nelle tre skill.
  **Non modificarlo.** E' lo "schema logico ed operativo" che garantisce integrita e tracciabilita
  dell'archivio. Cambiarlo significa rompere le garanzie su cui si regge l'intero sistema.

Se modifichi il nucleo, l'archivio puo perdere coerenza tra PDF/scheda/indice, puo cancellare file
senza traccia, o puo archiviare provvedimenti che andavano scartati. Le personalizzazioni legittime
passano **tutte** dal config.

## Elenco del nucleo invariante

1. **Sequenza obbligatoria per ogni provvedimento (16 passi).**
   L'ordine e tassativo: perimetro → dedup → individuazione file → destinazione → copia+rinomina →
   verifica MD5 → verifica posizione → scheda → indice specifico → indice generale → eventuale
   doppia archiviazione → registrazione stato → cancellazione sorgente SOLO dopo MD5 ok → prossimo →
   prospetto a fine micro-batch. Nessun passo si salta, nessun passo si anticipa.

2. **Verifica MD5 prima di ogni cancellazione.**
   Il file sorgente in Downloads si cancella solo dopo che l'MD5 sorgente/destinazione coincide.
   Mismatch = stato ARRESTATO, non cancellare.

3. **Log obbligatorio prima di ogni cancellazione.**
   Nessun file viene cancellato senza prima aver scritto la riga nel log corrispondente
   (`log_cancellazioni_fuori_perimetro.csv` o `log_cancellazioni_procedimentali.csv`), con MD5 e size.

4. **Dedup su RG + Numero + Anno.**
   L'identita di una sentenza si verifica su RG + numero + anno (+ confronto dispositivo per versioni
   hash-diverse). Prima di cancellare un "duplicato logico" si verificano TUTTI gli elementi previsti;
   se anche uno solo diverge, si ferma e si chiede conferma.

5. **Cinque stati ammessi e i loro criteri.**
   `COMPLETO`, `PARZIALE`, `DUPLICATO`, `ARRESTATO`, `FUORI_PERIMETRO`. Definizioni e criteri univoci
   non si toccano. `FUORI_PERIMETRO` si applica solo a voci storiche emerse al self-check, mai in
   prima archiviazione (in prima archiviazione il fuori perimetro si cancella con log).

6. **Doppia archiviazione solo a livello di indice.**
   Per sentenze cumulative: il PDF sta fisicamente in UNA sola cartella (materia primaria); la materia
   secondaria riceve solo una riga di rinvio. Mai duplicare fisicamente il PDF.

7. **Header indice a 27 colonne, BOM UTF-8, righe CRLF.**
   La struttura del CSV e fissa. Puoi cambiare i *valori*, mai il numero/ordine delle colonne ne
   l'encoding. Ogni append preserva BOM e terminatori di riga esistenti.

8. **Stop conditions.**
   Ci si ferma e si produce mini-report di arresto quando: percorso non chiaro, PDF non individuabile
   con certezza, rinomina/spostamento falliti, MD5 non coincidente, scheda/indice non aggiornabili,
   limite batch raggiunto, dubbio serio su pertinenza/duplicazione/versione/fattispecie cumulativa,
   voce d'archivio risultata fuori perimetro al self-check.

9. **Handoff Chrome → Cowork.**
   La ricerca (Chrome) non tocca il filesystem; l'indicizzazione (Cowork) non apre il browser.
   Il passaggio avviene solo tramite la tabella di handoff. Le due fasi restano separate.

10. **Versione canonica = pseudonimizzata BDM.**
    Si archivia la versione pseudonimizzata (principio di minimizzazione). Le versioni in chiaro,
    redatte a mano e i dispositivi separati si cancellano con log; mai archiviati come autonomi.

## Cosa invece e LEGITTIMO cambiare (via config)

- Nome studio, foro, radice locale, cartella Downloads.
- Metodo di autenticazione BDM (CIE / SPID / CNS).
- Tassonomia delle materie e relative sottocartelle PDF.
- Progetti multiforo.
- Descrizione del perimetro e i pattern regex (incluso disattivarlo del tutto: `perimetro.attivo = false`).
- Parole chiave controllate della ricerca.
- Template del nome file (purche resti deterministico e univoco).
- Dimensione del micro-batch.
