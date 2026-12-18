#!/usr/bin/env python3
"""
emails.py - gespeicherte E-Mails lesen (.eml und Outlook-.msg).

Warum: Eine Auskunft nach Art. 15 DSGVO umfasst auch E-Mails. In Kanzleien
liegen sie oft als einzelne Dateien in der Akte - aus Outlook per Ziehen
gespeichert (.msg) oder aus anderen Programmen (.eml). Bis 1.2.0 hat
Lockara sie nicht gelesen; die Personensuche sah sie nicht.

Gelesen werden Kopfzeilen (Von, An, Cc, Datum, Betreff), der Text und die
NAMEN der Anhaenge. Der Inhalt der Anhaenge wird nicht gelesen - das steht
so auch in den Nutzungsbedingungen (Ziffer 9) und gehoert in den Bericht
("nicht durchsucht").

.msg ist ein Microsoft-Verbunddokument (OLE). Gelesen mit olefile
(BSD-Lizenz) - bewusst nicht mit extract-msg, das unter GPL steht.
"""

import datetime
import email
import email.policy
import html
import re
import struct

# MAPI-Eigenschaften in .msg-Dateien (Stream "__substg1.0_<ID><TYP>")
_BETREFF = "0037"
_ABSENDER_NAME = "0C1A"
_ABSENDER_MAIL = "0C1F"
_AN = "0E04"
_CC = "0E03"
_TEXT = "1000"
_HTML = "1013"
_ANHANG_NAME_LANG = "3707"
_ANHANG_NAME = "3704"
_GESENDET = 0x0039           # PR_CLIENT_SUBMIT_TIME (FILETIME)


def _html_zu_text(roh):
    roh = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", roh)
    roh = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>|</li>", "\n", roh)
    roh = re.sub(r"<[^>]+>", " ", roh)
    roh = html.unescape(roh)
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n\n", roh)).strip()


def _zusammensetzen(kopf, text, anhaenge):
    zeilen = [f"{name}: {wert}" for name, wert in kopf if wert]
    if anhaenge:
        zeilen.append("Anhänge: " + ", ".join(anhaenge))
    return "\n".join(zeilen) + "\n\n" + (text or "").strip()


# ---------------------------------------------------------------------------
# .eml
# ---------------------------------------------------------------------------

def lies_eml(pfad):
    with open(pfad, "rb") as f:
        nachricht = email.message_from_binary_file(f, policy=email.policy.default)

    text, html_text, anhaenge = "", "", []
    for teil in nachricht.walk():
        if teil.is_multipart():
            continue
        dateiname = teil.get_filename()
        if dateiname or teil.get_content_disposition() == "attachment":
            anhaenge.append(dateiname or "(ohne Namen)")
            continue
        art = teil.get_content_type()
        try:
            inhalt = teil.get_content()
        except Exception:
            continue
        if art == "text/plain" and isinstance(inhalt, str) and not text:
            text = inhalt
        elif art == "text/html" and isinstance(inhalt, str) and not html_text:
            html_text = inhalt
    if not text and html_text:
        text = _html_zu_text(html_text)

    kopf = [("Von", nachricht.get("From", "")), ("An", nachricht.get("To", "")),
            ("Cc", nachricht.get("Cc", "")), ("Datum", nachricht.get("Date", "")),
            ("Betreff", nachricht.get("Subject", ""))]
    return _zusammensetzen([(k, str(v)) for k, v in kopf], text, anhaenge)


# ---------------------------------------------------------------------------
# .msg (Outlook)
# ---------------------------------------------------------------------------

def _msg_text(ole, prefix, eigenschaft):
    """Liest eine Text-Eigenschaft (Unicode 001F, sonst ANSI 001E)."""
    for typ, kodierung in (("001F", "utf-16-le"), ("001E", "cp1252")):
        name = f"{prefix}__substg1.0_{eigenschaft}{typ}"
        if ole.exists(name):
            roh = ole.openstream(name).read()
            return roh.decode(kodierung, errors="ignore").rstrip("\x00")
    return ""


def _msg_gesendet(ole):
    """PR_CLIENT_SUBMIT_TIME aus dem Eigenschaften-Stream (FILETIME)."""
    if not ole.exists("__properties_version1.0"):
        return ""
    roh = ole.openstream("__properties_version1.0").read()
    # Kopf der obersten Ebene: 32 Bytes, danach Eintraege zu je 16 Bytes:
    # Tag (4), Flags (4), Wert (8).
    for pos in range(32, len(roh) - 15, 16):
        tag, _flags, wert = struct.unpack_from("<IIQ", roh, pos)
        if tag >> 16 == _GESENDET and tag & 0xFFFF == 0x0040 and wert:
            try:
                zeit = datetime.datetime(1601, 1, 1) + datetime.timedelta(microseconds=wert // 10)
                return zeit.strftime("%d.%m.%Y %H:%M") + " UTC"
            except OverflowError:
                return ""
    return ""


def lies_msg(pfad):
    import olefile

    with olefile.OleFileIO(pfad) as ole:
        absender = _msg_text(ole, "", _ABSENDER_NAME)
        mail = _msg_text(ole, "", _ABSENDER_MAIL)
        if mail and mail not in absender:
            absender = f"{absender} <{mail}>" if absender else mail
        text = _msg_text(ole, "", _TEXT)
        if not text:
            name = "__substg1.0_" + _HTML + "0102"
            if ole.exists(name):
                text = _html_zu_text(ole.openstream(name).read().decode("utf-8", errors="ignore"))

        anhaenge = []
        ordner = sorted({e[0] for e in ole.listdir() if e and e[0].startswith("__attach_version1.0_")})
        for o in ordner:
            name = (_msg_text(ole, o + "/", _ANHANG_NAME_LANG)
                    or _msg_text(ole, o + "/", _ANHANG_NAME))
            anhaenge.append(name or "(ohne Namen)")

        kopf = [("Von", absender), ("An", _msg_text(ole, "", _AN)), ("Cc", _msg_text(ole, "", _CC)),
                ("Datum", _msg_gesendet(ole)), ("Betreff", _msg_text(ole, "", _BETREFF))]
    return _zusammensetzen(kopf, text, anhaenge)
