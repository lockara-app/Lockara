#!/usr/bin/env python3
"""Prueft den Scan-Eingang (kern/scaneingang.py) - ohne Modell, ohne Scanner.

    python -m tests.test_scaneingang

Arbeitet in einem eigenen, leeren Datenordner (LOCKARA_DATENORDNER); die
echten Einstellungen werden nicht angefasst.
"""
import os
import shutil
import sys
import tempfile

# MUSS vor dem ersten Import aus lockara stehen: pfade.py legt den
# Datenordner beim Import fest.
_ARBEIT = tempfile.mkdtemp(prefix="lockara-test-")
os.environ["LOCKARA_DATENORDNER"] = os.path.join(_ARBEIT, "daten")

from lockara.kern import einstellungen, scaneingang  # noqa: E402
from lockara.oberflaeche.i18n import TRANSLATIONS  # noqa: E402

FEHLER = []


def pruefe(bedingung, text):
    print(f"  {'ok  ' if bedingung else 'FEHL'} {text}")
    if not bedingung:
        FEHLER.append(text)


def anlegen(ordner, name):
    with open(os.path.join(ordner, name), "w", encoding="utf-8") as f:
        f.write("x")


def scaneingang_pruefen():
    print("Scan-Eingang")
    scans = os.path.join(_ARBEIT, "Scans")
    os.makedirs(scans)
    anlegen(scans, "alt.pdf")

    pruefe(scaneingang.ordner() is None, "ohne Einstellung aus")
    pruefe(scaneingang.neue_scans_abholen() == [], "ohne Einstellung keine Meldung")

    pruefe(scaneingang.setzen(scans) is True, "Ordner neu -> Ordnerliste geaendert")
    pruefe(scans in einstellungen.ueberwachte_ordner(), "Ordner wird ueberwacht")
    pruefe(scaneingang.setzen(scans) is False, "zweimal setzen -> keine Doppelung")
    pruefe(einstellungen.ueberwachte_ordner().count(scans) == 1, "Ordner nur einmal in der Liste")
    pruefe(scaneingang.neue_scans_abholen() == [], "alte Scans werden nicht gemeldet")

    anlegen(scans, "SCAN_0001.pdf")
    anlegen(scans, ".versteckt.pdf")
    anlegen(scans, "bild.heic")
    os.makedirs(os.path.join(scans, "Unterordner"))
    pruefe(scaneingang.neue_scans_abholen() == ["SCAN_0001.pdf"], "neuer Scan wird gemeldet, Rest nicht")
    pruefe(scaneingang.neue_scans_abholen() == [], "jeder Scan nur einmal")

    os.remove(os.path.join(scans, "alt.pdf"))
    scaneingang.neue_scans_abholen()
    bekannt = einstellungen.lade_config().get("scan_eingang_bekannt")
    pruefe(bekannt == ["SCAN_0001.pdf"], "geloeschte Scans fallen aus der Liste")

    scaneingang.setzen(None)
    pruefe(scaneingang.ordner() is None, "ausschalten")
    pruefe(scans in einstellungen.ueberwachte_ordner(), "Ordner bleibt nach dem Ausschalten durchsuchbar")


def texte_pruefen():
    print("Texte")
    for schluessel in ("de", "en"):
        texte = TRANSLATIONS[schluessel]
        fehlend = [k for k in ("card.print", "print.status_sent", "print.status_error",
                               "settings.tab_scanner", "scan.description", "scan.setup_hint",
                               "scan.notification_one", "scan.notification_many")
                   if k not in texte]
        pruefe(not fehlend, f"{schluessel}: alle Scan-/Druck-Texte vorhanden {fehlend or ''}")


def main():
    try:
        scaneingang_pruefen()
        texte_pruefen()
    finally:
        shutil.rmtree(_ARBEIT, ignore_errors=True)
    print()
    if FEHLER:
        print(f"{len(FEHLER)} Fall/Faelle nicht wie erwartet.")
        return 1
    print("Alle Scan-Eingang-Faelle wie erwartet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
