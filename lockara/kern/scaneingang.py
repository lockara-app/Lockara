#!/usr/bin/env python3
"""
scaneingang.py - ein Ordner, in den ein Netzwerkscanner (Multifunktions-
geraet, "Scan to Folder" per SMB) seine PDFs legt.

Lockara braucht dafuer kaum etwas Neues: Der Ordner wird einfach zu den
ueberwachten Ordnern hinzugefuegt. Die Ordnerueberwachung bemerkt den neuen
Scan, die Indexierung liest ihn mit Texterkennung (kern/ocr.py) - danach
ist er durchsuchbar. Diese Datei merkt sich nur, WELCHER Ordner der
Scan-Eingang ist, und welche Scans dort schon bekannt sind. So kann nach
dem Indexlauf gemeldet werden: "Neuer Scan durchsuchbar: ...".

In config.json:
    "scan_eingang": "/Users/.../Scans"        der Ordner (fehlt = aus)
    "scan_eingang_bekannt": ["a.pdf", ...]    schon gemeldete Dateien
"""

import os

from lockara.kern.dateien import UNTERSTUETZT
from lockara.kern.einstellungen import lade_config, speichere_config


def ordner():
    """Der eingestellte Scan-Eingang (absolut) oder None."""
    pfad = lade_config().get("scan_eingang")
    if not isinstance(pfad, str) or not pfad:
        return None
    return os.path.abspath(os.path.expanduser(pfad))


def _dateien_im_ordner(pfad):
    """Namen der lesbaren Dokumente direkt im Ordner (nicht in
    Unterordnern - Scanner legen ihre Dateien flach ab)."""
    try:
        namen = os.listdir(pfad)
    except OSError:
        return set()
    return {
        n for n in namen
        if not n.startswith(".")
        and os.path.splitext(n)[1].lower() in UNTERSTUETZT
        and os.path.isfile(os.path.join(pfad, n))
    }


def setzen(pfad):
    """Stellt den Scan-Eingang ein (None = ausschalten).

    Der Ordner kommt dabei zu den ueberwachten Ordnern, falls er dort noch
    fehlt. Was schon darin liegt, gilt als bekannt - sonst kaeme beim
    ersten Lauf eine Meldung fuer jeden alten Scan. Beim Ausschalten bleibt
    der Ordner in der Ordnerliste: Die Scans sollen ja auffindbar bleiben.
    Entfernen geht wie bei jedem Ordner unter "Ordner verwalten".

    Gibt True zurueck, wenn die Ordnerliste sich geaendert hat (dann muss
    die Ueberwachung neu starten und neu indexiert werden).
    """
    config = lade_config()
    if not pfad:
        config.pop("scan_eingang", None)
        config.pop("scan_eingang_bekannt", None)
        speichere_config(config)
        return False

    pfad = os.path.abspath(os.path.expanduser(pfad))
    config["scan_eingang"] = pfad
    config["scan_eingang_bekannt"] = sorted(_dateien_im_ordner(pfad))

    ordner_neu = pfad not in [
        os.path.abspath(os.path.expanduser(o)) for o in config["ordner"]
    ]
    if ordner_neu:
        config["ordner"].append(pfad)
    speichere_config(config)
    return ordner_neu


def neue_scans_abholen():
    """Dateien im Scan-Eingang, die seit dem letzten Aufruf dazugekommen
    sind (Namen, sortiert). Merkt sie sich gleich als bekannt - jeder Scan
    wird also genau einmal gemeldet.

    Aufrufen NACH einem vollstaendigen Indexlauf: Dann sind die gemeldeten
    Scans auch wirklich schon durchsuchbar.
    """
    pfad = ordner()
    if not pfad or not os.path.isdir(pfad):
        return []
    config = lade_config()
    bekannt = config.get("scan_eingang_bekannt")
    if not isinstance(bekannt, list):
        bekannt = []
    jetzt = _dateien_im_ordner(pfad)
    neu = sorted(jetzt - set(bekannt))
    # Geloeschte Dateien fallen dabei heraus - die Liste waechst nicht
    # endlos mit Scans, die laengst verschoben wurden.
    if neu or set(bekannt) != jetzt:
        config["scan_eingang_bekannt"] = sorted(jetzt)
        speichere_config(config)
    return neu
