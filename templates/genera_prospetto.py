#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
genera_prospetto.py - Rigenera il prospetto riepilogativo HTML dell'archivio BDM.

USO:
    python genera_prospetto.py
    python genera_prospetto.py --radice "C:\\Archivio_Giurisprudenza"

Legge <RADICE>\\00_INDICI\\indice_generale.csv (27 colonne, BOM UTF-8, CRLF) e
riscrive da zero <RADICE>\\00_INDICI\\prospetto_riepilogativo.html.

E' un ARTEFATTO DERIVATO e idempotente: non modifica indici, schede o PDF.
Usa solo la libreria standard di Python (nessuna dipendenza esterna).

Se nel tuo ambiente Python non e disponibile, la skill bdm-archivio rigenera
lo stesso prospetto leggendo il CSV e scrivendo l'HTML direttamente (fallback).
"""

import csv
import os
import sys
import html
import json

MACRO_ESITO = ["Accolto parzialmente", "Accolto", "Rigettato integralmente",
               "Rigettato", "Cessata materia", "Inammissibile"]


def trova_radice(argv):
    for i, a in enumerate(argv):
        if a == "--radice" and i + 1 < len(argv):
            return argv[i + 1]
    # default: la radice e il genitore della cartella 00_INDICI in cui sta lo script
    qui = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(qui).upper() == "00_INDICI":
        return os.path.dirname(qui)
    # ultima risorsa: prova il config
    return os.getcwd()


def classifica_esito(valore):
    v = (valore or "").strip()
    for macro in MACRO_ESITO:
        if v.lower().startswith(macro.lower()):
            return macro
    return "Altro/Non classificato"


def main():
    radice = trova_radice(sys.argv[1:])
    indici_dir = os.path.join(radice, "00_INDICI")
    csv_path = os.path.join(indici_dir, "indice_generale.csv")
    out_path = os.path.join(indici_dir, "prospetto_riepilogativo.html")

    if not os.path.isfile(csv_path):
        print("ERRORE: indice generale non trovato in", csv_path)
        sys.exit(1)

    righe = []
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            righe.append(r)

    # conteggi per stato
    stati = {}
    for r in righe:
        s = (r.get("Stato") or "").strip() or "(vuoto)"
        stati[s] = stati.get(s, 0) + 1

    # corpo tabella
    body_rows = []
    for r in righe:
        esito_macro = classifica_esito(r.get("Esito"))
        nome_file = (r.get("NomeFileLocale") or "").strip()
        cella_file = html.escape(nome_file)
        body_rows.append(
            "<tr>"
            + f"<td>{html.escape((r.get('DataPubblicazione') or '').strip())}</td>"
            + f"<td>{html.escape((r.get('Ufficio') or '').strip())}</td>"
            + f"<td>{html.escape((r.get('Giudice') or '').strip())}</td>"
            + f"<td>{html.escape((r.get('Fattispecie') or '').strip())}</td>"
            + f"<td>{html.escape(esito_macro)}</td>"
            + f"<td>{html.escape((r.get('Stato') or '').strip())}</td>"
            + f"<td>{html.escape((r.get('Principio') or '').strip())}</td>"
            + f"<td>{cella_file}</td>"
            + "</tr>"
        )

    riepilogo = " | ".join(f"{k}: {v}" for k, v in sorted(stati.items()))

    html_doc = f"""<!doctype html>
<html lang="it"><head><meta charset="utf-8">
<title>Prospetto riepilogativo archivio BDM</title>
<style>
 body{{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#1a1a1a}}
 h1{{font-size:20px}} .meta{{color:#555;margin-bottom:16px}}
 input{{padding:6px;width:320px;margin-bottom:12px}}
 table{{border-collapse:collapse;width:100%;font-size:13px}}
 th,td{{border:1px solid #ccc;padding:6px;text-align:left;vertical-align:top}}
 th{{background:#f0f0f0;position:sticky;top:0;cursor:pointer}}
 tr:nth-child(even){{background:#fafafa}}
</style></head><body>
<h1>Prospetto riepilogativo - Archivio giurisprudenza di merito (BDM)</h1>
<div class="meta">Totale provvedimenti: {len(righe)} &nbsp; | &nbsp; {html.escape(riepilogo)}</div>
<input id="q" placeholder="Filtra (giudice, fattispecie, norma, principio...)" onkeyup="filtra()">
<table id="t"><thead><tr>
 <th>Data pubbl.</th><th>Ufficio</th><th>Giudice</th><th>Fattispecie</th>
 <th>Esito</th><th>Stato</th><th>Principio</th><th>File</th>
</tr></thead><tbody>
{chr(10).join(body_rows)}
</tbody></table>
<script>
function filtra(){{
 var q=document.getElementById('q').value.toLowerCase();
 var tr=document.querySelectorAll('#t tbody tr');
 tr.forEach(function(r){{r.style.display=r.innerText.toLowerCase().indexOf(q)>-1?'':'none';}});
}}
</script>
</body></html>"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)

    print("OK: scritto", out_path)
    print(f"   {len(righe)} provvedimenti totali, " + riepilogo)


if __name__ == "__main__":
    main()
