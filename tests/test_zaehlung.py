#!/usr/bin/env python3
"""Prueft die automatische Update-Pruefung samt Nutzungszaehlung: wann sie
faellig ist und was dabei verschickt wird. Ohne Fenster und ohne Internet -
lockara.de und GitHub spielt ein kleiner Server auf dem eigenen Rechner.

Aufruf (im Projektordner):
    venv/bin/python -m tests.test_zaehlung
"""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from lockara.kern import updates

MINUTE, STUNDE, TAG = 60, 3600, 86400
START = 1_798_000_000 // TAG * TAG + 9 * STUNDE  # 9 Uhr UTC

fehler = 0


def pruefe(name, ist, soll):
    global fehler
    if ist != soll:
        fehler += 1
        print(f"  FEHL {name}: {ist!r} statt {soll!r}")


def plan_pruefen():
    # Der Fall vom 23.12.2026: Autostart, das Netz steht noch nicht.
    p = updates.Pruefplan()
    pruefe("beim Start faellig", p.faellig(True, START), True)
    p.ergebnis(False, False, True, START)
    pruefe("nicht sofort wieder", p.faellig(True, START + 30), False)
    pruefe("nach einer Minute wieder", p.faellig(True, START + MINUTE), True)
    p.ergebnis(True, True, True, START + MINUTE)
    pruefe("gemeldet: Ruhe am selben Tag", p.faellig(True, START + 10 * STUNDE), False)
    pruefe("naechster Tag: wieder faellig", p.faellig(True, START + TAG), True)

    # Nur GitHub hat geantwortet: Fassung bekannt, aber nicht gezaehlt.
    p = updates.Pruefplan()
    p.ergebnis(True, False, True, START)
    pruefe("nur GitHub, mit Einwilligung", p.faellig(True, START + MINUTE), True)
    p = updates.Pruefplan()
    p.ergebnis(True, False, False, START)
    pruefe("nur GitHub, ohne Einwilligung", p.faellig(False, START + 3 * TAG), False)

    # Ohne Einwilligung keine taegliche Meldung.
    p = updates.Pruefplan()
    p.ergebnis(True, True, False, START)
    pruefe("ohne Einwilligung kein Tagestakt", p.faellig(False, START + 3 * TAG), False)
    pruefe("Ja im Nachhinein zaehlt gleich", p.faellig(True, START + MINUTE), True)

    # Dauerhaft ohne Netz: hoechstens ein Versuch je Stunde.
    p, versuche = updates.Pruefplan(), 0
    for sekunde in range(0, TAG, MINUTE):
        if p.faellig(True, START + sekunde):
            versuche += 1
            p.ergebnis(False, False, True, START + sekunde)
    pruefe("Versuche an einem Tag ohne Netz", versuche <= 28, True)

    # Uhr wurde zurueckgestellt.
    p = updates.Pruefplan()
    p.ergebnis(False, False, True, START + 30 * TAG)
    pruefe("Uhr zurueckgestellt", p.faellig(True, START), True)


def anfrage_pruefen():
    empfangen, lage = [], {"lockara": 200}

    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            empfangen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self._antworten(lage["lockara"], {"version": "9.9.9", "notizen": ""})

        def do_GET(self):
            self._antworten(200, {"tag_name": "v8.8.8", "body": ""})

        def _antworten(self, status, daten):
            inhalt = json.dumps(daten).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(inhalt)))
            self.end_headers()
            self.wfile.write(inhalt)

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    adresse = f"http://127.0.0.1:{server.server_port}/"
    alt = updates.LOCKARA_VERSION_API, updates.GITHUB_RELEASES_API
    updates.LOCKARA_VERSION_API = updates.GITHUB_RELEASES_API = adresse
    try:
        gemeldet = []
        nummer = "a" * 32
        fassung, _ = updates.neueste_fassung_abfragen(nummer, gemeldet=lambda: gemeldet.append(1))
        pruefe("Fassung von lockara.de", fassung, "9.9.9")
        pruefe("Nummer geht mit", empfangen[-1].get("id"), nummer)
        pruefe("als gemeldet vermerkt", len(gemeldet), 1)

        updates.neueste_fassung_abfragen(None)
        pruefe("ohne Einwilligung keine Nummer", sorted(empfangen[-1]), ["system", "version"])

        lage["lockara"] = 502
        fassung, _ = updates.neueste_fassung_abfragen(nummer, gemeldet=lambda: gemeldet.append(1))
        pruefe("Ersatz GitHub", fassung, "8.8.8")
        pruefe("Ersatz GitHub gilt nicht als gemeldet", len(gemeldet), 1)
    finally:
        updates.LOCKARA_VERSION_API, updates.GITHUB_RELEASES_API = alt
        server.shutdown()


if __name__ == "__main__":
    plan_pruefen()
    anfrage_pruefen()
    print(f"{fehler} Faelle weichen ab." if fehler else "Zaehlung: alles wie erwartet.")
    sys.exit(1 if fehler else 0)
