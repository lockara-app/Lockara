#!/usr/bin/env python3
"""
updates.py - Gibt es eine neuere Fassung? Fragt GitHub nach dem neuesten
Release und vergleicht die Versionsnummern.

Kennt keine Oberflaeche: das Hinweisfenster baut oberflaeche/dialoge/
meldungen.py, der Anstoss kommt aus dem Hauptfenster.
"""

import datetime
import json
import re
import sys
import time
import urllib.error
import urllib.request

from lockara import version

# Die Update-Prüfung fragt GitHub direkt nach dem neuesten Release.
#
# WARUM NICHT MEHR die eigene Website (bis 1.0.2: version.json): Sie liegt
# hinter Cloudflare, und dessen Bot-Erkennung weist Anfragen mit dem
# Standard-User-Agent von Python ("Python-urllib/...") mit HTTP 403 ab -
# nachweislich auch dann, wenn die Browserintegritätsprüfung abgeschaltet
# ist. Genau daran ist die Prüfung in Fassung 1.0.1 gescheitert, ohne dass
# es auffiel: der Fehler wird im Hintergrund still verschluckt. GitHub
# rechnet mit Programmen als Aufrufern und blockt sie nicht.
#
# Kostenlos und ohne Anmeldung. Das Limit liegt bei 60 Anfragen je Stunde
# und IP-Adresse; die App fragt einmal pro Start, das reicht mit großem
# Abstand. Ein Zugangsschlüssel würde das Limit anheben, hat aber in einer
# ausgelieferten App nichts zu suchen - er wäre auslesbar.
GITHUB_RELEASES_API = "https://api.github.com/repos/lockara-app/Lockara/releases/latest"

# Ab 1.3.0 fragt die App zuerst die eigene Adresse (website/functions/api/
# version.js). Die holt die neueste Fassung ihrerseits bei GitHub und zaehlt
# dabei mit, wie viele Installationen pro Tag starten - ohne IP-Adresse, nur
# mit der zufaelligen Installationsnummer (einstellungen.installations_id),
# Version und Betriebssystem. Antwortet sie nicht (Bot-Schutz, Stoerung),
# geht die Pruefung wie bisher direkt an GitHub. Die Installationsnummer
# geht nur mit Einwilligung mit (Frage beim Start, Schalter in den
# Einstellungen); ohne sie zaehlt der Server nichts. Ein Ausfall der eigenen
# Adresse verhindert also nie den Update-Hinweis.
LOCKARA_VERSION_API = "https://lockara.de/api/version"

# Wohin der "Herunterladen"-Knopf im Update-Fenster fuehrt.
#
# Bewusst die eigene Adresse und nicht die des Releases: Wer Lockara
# benutzt, hat mit GitHub nichts zu tun und soll dort auch nicht landen.
# lockara.de/Lockara.dmg leitet still zur Datei im neuesten
# Release weiter (siehe website/_redirects) - sichtbar ist nur die eigene
# Adresse, und der Download startet sofort.
#
# Die PRUEFUNG laeuft weiterhin ueber GitHub, nur der Knopf nicht. Das ist
# kein Widerspruch: die Pruefung stellt ein Programm, und solche Anfragen
# weist die Bot-Erkennung des Webhosters ab. Den Knopf klickt ein Mensch,
# es oeffnet sich ein Browser - und Browser werden nicht abgewiesen.
DOWNLOAD_ADRESSE = "https://lockara.de/Lockara.dmg"
UPDATE_CHECK_TIMEOUT_SEK = 5


def release_notizen(text, max_zeilen=5, max_zeichen=400):
    """Macht aus dem Release-Text von GitHub ein paar lesbare Zeilen.

    Der Text ist Markdown und enthält neben den Änderungen oft auch
    Installationshinweise. Im Hinweisfenster interessiert nur der Anfang:
    alles ab einer Trennlinie (---) entfällt, Überschriften ebenso,
    Aufzählungszeichen werden zu Punkten.

    Zur Einrückung: Eine Zeile gilt nur dann als Fortsetzung der
    vorherigen, wenn sie eingerückt ist UND darüber eine Aufzählung stand.
    Ohne diese Bedingung würden fünf gleichwertige Absätze - so sieht der
    Text von 1.0.2 aus - zu einem einzigen Klumpen zusammenlaufen.
    """
    zeilen = []
    letzte_war_aufzaehlung = False

    for rohzeile in (text or "").splitlines():
        zeile = rohzeile.strip()
        if zeile.startswith("---"):
            break
        if not zeile or zeile.startswith("#"):
            letzte_war_aufzaehlung = False
            continue

        eingerueckt = rohzeile[:1] in (" ", "\t")
        if zeile.startswith(("- ", "* ")):
            if len(zeilen) >= max_zeilen:
                break
            zeilen.append("• " + zeile[2:])
            letzte_war_aufzaehlung = True
        elif eingerueckt and letzte_war_aufzaehlung and zeilen:
            zeilen[-1] += " " + zeile
        else:
            if len(zeilen) >= max_zeilen:
                break
            zeilen.append(zeile)
            letzte_war_aufzaehlung = False

    ergebnis = "\n".join(zeilen)
    if len(ergebnis) > max_zeichen:
        ergebnis = ergebnis[:max_zeichen].rstrip() + " …"
    return ergebnis


def version_tuple(v):
    """Wandelt einen Versionsstring wie '1.2.10' in (1, 2, 10) um, damit
    Versionen NUMERISCH statt als Text verglichen werden - ein reiner
    Textvergleich würde z.B. '1.9.0' fälschlich für neuer als '1.10.0'
    halten."""
    teile = []
    for stueck in v.strip().split("."):
        ziffern = re.match(r"\d+", stueck)
        teile.append(int(ziffern.group()) if ziffern else 0)
    return tuple(teile)


def betriebssystem():
    """Grobe Angabe fuer die Zaehlung: mac, windows oder linux."""
    if sys.platform == "darwin":
        return "mac"
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"


def _eigene_adresse_fragen(installations_id):
    """Fragt lockara.de nach der neuesten Fassung; zaehlt dabei den Start."""
    daten_senden = {"version": version.APP_VERSION, "system": betriebssystem()}
    if installations_id:
        daten_senden["id"] = installations_id
    nutzdaten = json.dumps(daten_senden).encode("utf-8")
    anfrage = urllib.request.Request(
        LOCKARA_VERSION_API,
        data=nutzdaten,
        method="POST",
        headers={
            "User-Agent": f"Lockara/{version.APP_VERSION}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(anfrage, timeout=UPDATE_CHECK_TIMEOUT_SEK) as antwort:
        daten = json.loads(antwort.read().decode("utf-8"))
    neueste = str(daten.get("version", "")).strip().lstrip("vV")
    if not re.match(r"^\d+(\.\d+)*$", neueste):
        raise ValueError(f"Unerwartete Antwort von lockara.de: {neueste!r}")
    return neueste, release_notizen(daten.get("notizen", ""))


def neueste_fassung_abfragen(installations_id=None, eigene_adresse=True, gemeldet=None):
    """Fragt nach der neuesten Fassung: zuerst lockara.de, sonst GitHub.

    installations_id: nur mit Einwilligung (einstellungen.nutzungszaehlung);
    ohne sie zaehlt der Server nichts. eigene_adresse=False fragt nur GitHub.
    gemeldet: wird aufgerufen, wenn lockara.de geantwortet hat. Springt nur
    GitHub ein, ist die Fassung zwar bekannt, der Start aber nicht gezaehlt.

    Rueckgabe: (versionsnummer, notizen) - z. B. ("1.0.7", "• Behebt ...").
    Wirft bei jedem Fehler (kein Netz, GitHub gestoert, Anfragelimit) eine
    Ausnahme; was damit geschieht, entscheidet der Aufrufer.
    """
    if eigene_adresse:
        try:
            ergebnis = _eigene_adresse_fragen(installations_id)
        except Exception:
            pass  # weiter mit GitHub
        else:
            if gemeldet:
                gemeldet()
            return ergebnis
    # Mit eigenem User-Agent anfragen. Ohne einen solchen sendet urllib
    # "Python-urllib/3.x", und Schutzmechanismen vor automatisierten
    # Zugriffen - bei Cloudflare etwa der Bot-Schutz - weisen solche
    # Anfragen ab. Das Ergebnis war ein HTTP 403, das in der Oberflaeche wie
    # ein Netzwerkproblem aussah, obwohl die Verbindung stand.
    anfrage = urllib.request.Request(
        GITHUB_RELEASES_API,
        headers={
            # GitHub verlangt einen User-Agent und weist Anfragen ohne einen
            # ab. WELCHER es ist, ist ihnen egal - anders als der
            # Bot-Erkennung von Cloudflare.
            "User-Agent": f"Lockara/{version.APP_VERSION}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(anfrage, timeout=UPDATE_CHECK_TIMEOUT_SEK) as antwort:
        daten = json.loads(antwort.read().decode("utf-8"))

    # GitHub liefert die Markierung als "v1.0.3"; version_tuple() rechnet
    # mit reinen Ziffern.
    neueste = str(daten.get("tag_name", "")).strip().lstrip("vV")
    return neueste, release_notizen(daten.get("body", ""))


class Pruefplan:
    """Wann die automatische Pruefung (wieder) an der Reihe ist.

    Bis 1.3.0 gab es genau einen Versuch je Programmstart. Startet Lockara
    mit der Anmeldung, steht das Netz da oft noch nicht: weder gab es dann
    einen Update-Hinweis, noch wurde der Rechner gezaehlt. Und wer seinen
    Mac tagelang laufen laesst, zaehlte nur am ersten Tag.

    Deshalb: nach einem Fehlschlag in wachsenden Abstaenden erneut. Danach
    ist ohne Einwilligung Ruhe bis zum naechsten Start; mit Einwilligung
    wird einmal je Tag gemeldet. Der Tag ist wie auf dem Server UTC.
    Doppelte Meldungen schaden nicht, der Server fuehrt je Nummer und Tag
    nur eine Zeile."""

    ABSTAENDE_SEK = (60, 5 * 60, 15 * 60, 60 * 60)

    def __init__(self):
        self.fassung_bekannt = False
        self.gemeldet_am = None
        self._fehlversuche = 0
        self._naechster_versuch = 0.0

    @staticmethod
    def _tag(jetzt):
        return datetime.datetime.fromtimestamp(jetzt, datetime.timezone.utc).date()

    def faellig(self, mit_nummer, jetzt=None):
        jetzt = time.time() if jetzt is None else jetzt
        offen = (not self.fassung_bekannt
                 or (mit_nummer and self.gemeldet_am != self._tag(jetzt)))
        # Der zweite Vergleich faengt eine zurueckgestellte Uhr ab.
        wartet = 0 < self._naechster_versuch - jetzt <= self.ABSTAENDE_SEK[-1]
        return offen and not wartet

    def ergebnis(self, fassung_bekannt, gemeldet, mit_nummer, jetzt=None):
        """Nach jedem Versuch aufrufen."""
        jetzt = time.time() if jetzt is None else jetzt
        self.fassung_bekannt = self.fassung_bekannt or fassung_bekannt
        if gemeldet and mit_nummer:
            self.gemeldet_am = self._tag(jetzt)
        if fassung_bekannt and (gemeldet or not mit_nummer):
            self._fehlversuche = 0
            self._naechster_versuch = 0.0
            return
        stufe = min(self._fehlversuche, len(self.ABSTAENDE_SEK) - 1)
        self._naechster_versuch = jetzt + self.ABSTAENDE_SEK[stufe]
        self._fehlversuche += 1


def ist_neuer(andere_version):
    """True, wenn andere_version neuer ist als die laufende Fassung.

    Liest version.APP_VERSION bei JEDEM Aufruf neu (statt sie beim Import
    festzuhalten) - so kann tests/test_update_hinweis.py die Nummer im
    Arbeitsspeicher herabsetzen.
    """
    return bool(andere_version) and version_tuple(andere_version) > version_tuple(version.APP_VERSION)
