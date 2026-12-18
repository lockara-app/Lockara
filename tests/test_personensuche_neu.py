#!/usr/bin/env python3
"""Prueft die Neuerungen der Personensuche in 1.3.0 - ohne Index, ohne Modell.

    python -m tests.test_personensuche_neu

- E-Mails (.eml) werden gelesen, Kopf + Text + Anhangsnamen
- weitere Namen (Geburtsname) werden gefunden
- Frist nach Art. 12 Abs. 3 DSGVO (Monatsende, Wochenende)
- Daten Dritter (fremde E-Mail, Telefon, IBAN), eigene nicht
- Bericht mit Frist, Pruefer, Entscheidungen und Dritten
"""
import datetime
import os
import tempfile
from email.message import EmailMessage

_ARBEIT = tempfile.mkdtemp(prefix="lockara-test-")
os.environ["LOCKARA_DATENORDNER"] = os.path.join(_ARBEIT, "daten")

from lockara.kern import bericht, dateien, personensuche as ps  # noqa: E402

FEHLER = []


def pruefe(bedingung, text):
    print(f"  {'ok  ' if bedingung else 'FEHL'} {text}")
    if not bedingung:
        FEHLER.append(text)


def test_eml():
    print("E-Mail (.eml)")
    m = EmailMessage()
    m["From"] = "Sabine Wortmann <s.wortmann@example.org>"
    m["To"] = "kanzlei@example.de"
    m["Subject"] = "Ihr Schreiben vom 3. März"
    m["Date"] = "Tue, 01 Dec 2026 10:00:00 +0100"
    m.set_content("Sehr geehrte Damen und Herren,\nanbei die Unterlagen.\nSabine Wortmann")
    m.add_attachment(b"%PDF-1.4", maintype="application", subtype="pdf", filename="Vollmacht.pdf")
    pfad = os.path.join(_ARBEIT, "mail.eml")
    with open(pfad, "wb") as f:
        f.write(bytes(m))
    text = dateien.lies_datei(pfad) or ""
    pruefe("Von: Sabine Wortmann" in text, "Absender steht im Text")
    pruefe("Betreff: Ihr Schreiben vom 3. März" in text, "Betreff mit Umlaut")
    pruefe("anbei die Unterlagen" in text, "Nachrichtentext")
    pruefe("Anhänge: Vollmacht.pdf" in text, "Anhangsname")
    pruefe(".eml" in dateien.UNTERSTUETZT and ".msg" in dateien.UNTERSTUETZT, ".eml/.msg unterstuetzt")
    kaputt = os.path.join(_ARBEIT, "kaputt.msg")
    with open(kaputt, "wb") as f:
        f.write(b"keine OLE-Datei")
    pruefe(dateien.lies_datei(kaputt) is None, "kaputte .msg -> None statt Absturz")


def test_weitere_namen():
    print("Weitere Namen")
    person = ps.Person(name="Sabine Wortmann", weitere_namen=["Sabine Kruse"])
    plan = ps.suchplan(person)
    stellen = ps.abschnitt_pruefen("Kontoinhaberin: Sabine Kruse, geb. 1980", plan)
    pruefe(any(s.merkmal == ps.NAME_VOLL and "Kruse" in s.treffer for s in stellen), "Geburtsname als voller Name")
    stellen = ps.abschnitt_pruefen("Frau Kruse hat angerufen.", plan)
    pruefe(any(s.merkmal == ps.NAME_TEIL for s in stellen), "Geburtsname allein als Teilname")
    stellen = ps.abschnitt_pruefen("Sabine Wortmann", plan)
    pruefe([s.merkmal for s in stellen] == [ps.NAME_VOLL], "Hauptname nicht doppelt gezaehlt")


def test_frist():
    print("Frist")
    d = datetime.date
    pruefe(ps.frist(d(2026, 12, 1)) == (d(2027, 1, 1), d(2027, 3, 1)),
           "01.12.2026 -> 01.01.2027 (Freitag) / 01.03.2027 (Montag)")
    bis, _ = ps.frist(d(2026, 12, 1))
    pruefe(bis.weekday() < 5, "Fristende ist ein Werktag")
    bis, _ = ps.frist(d(2027, 1, 31))
    pruefe(bis == d(2027, 3, 1), "31.01. -> 28.02. (Sonntag) -> Montag 01.03.")
    pruefe(ps.eingang_lesen("") is None, "leeres Eingangsdatum")
    try:
        ps.eingang_lesen("31.02.2026")
        pruefe(False, "unmoegliches Datum abgelehnt")
    except ps.EingabeFehler as f:
        pruefe(f.args[0] == "eingang_unlesbar", "unmoegliches Datum abgelehnt")


def test_dritte():
    print("Daten Dritter")
    person = ps.Person(name="Sabine Wortmann", email="s.wortmann@example.org", telefon="0521 123456")
    plan = ps.suchplan(person)
    text = ("Sabine Wortmann, s.wortmann@example.org, Tel. 0521 123456. Kopie an "
            "max.muster@example.com, Tel. +49 170 9876543, IBAN DE89 3704 0044 0532 0130 00. "
            "Betrag 1.234,56 EUR am 01.12.2026, PLZ 33609.")
    d = ps.dritte_in(text, plan)
    pruefe(d.get(ps.DRITTE_EMAIL) == {"max.muster@example.com"}, "nur die fremde E-Mail")
    pruefe(len(d.get(ps.DRITTE_TELEFON, ())) == 1, "nur die fremde Telefonnummer")
    pruefe(len(d.get(ps.DRITTE_IBAN, ())) == 1, "IBAN erkannt")


def test_bericht():
    print("Bericht")
    from pypdf import PdfReader
    from lockara.oberflaeche.dialoge.personensuche import bericht_texte, merkmal_namen
    person = ps.Person(name="Sabine Wortmann", weitere_namen=["Sabine Kruse"], eingang="01.12.2026")
    stelle = ps.Fundstelle(ps.NAME_VOLL, "Herrn/Frau ", "Sabine Wortmann", " schreibt")
    funde = [ps.Fund("/akte/a.pdf", ps.SICHER, {ps.NAME_VOLL}, [stelle], {ps.DRITTE_EMAIL: 2}, ps.BESTAETIGT),
             ps.Fund("/akte/b.pdf", ps.PRUEFEN, {ps.NAME_TEIL}, [stelle], {}, ps.ZURUECKGEHALTEN)]
    eingang = datetime.date(2026, 12, 1)
    erg = ps.Ergebnis(person, funde, 2, [], ["/akte"], datetime.datetime.now(), None,
                      eingang=eingang, frist_bis=ps.frist(eingang)[0],
                      frist_verlaengert_bis=ps.frist(eingang)[1], pruefer="RAin Muster")
    pfad = os.path.join(_ARBEIT, "bericht.pdf")
    bericht.schreiben(pfad, erg, bericht_texte(), merkmal_namen(), "1.3.0")
    text = " ".join((s.extract_text() or "") for s in PdfReader(pfad).pages)
    text = " ".join(text.split())
    pruefe("Sabine Kruse" in text, "weiterer Name im Bericht")
    pruefe("01.01.2027" in text and "01.03.2027" in text, "Fristen im Bericht")
    pruefe("RAin Muster" in text, "Pruefer im Bericht")
    pruefe("1 bestätigt" in text and "1 zurückgehalten" in text, "Zusammenfassung der Entscheidungen")
    pruefe("Daten Dritter" in text, "Hinweis auf Daten Dritter")


if __name__ == "__main__":
    test_eml()
    test_weitere_namen()
    test_frist()
    test_dritte()
    test_bericht()
    print()
    if FEHLER:
        print(f"{len(FEHLER)} Fehler")
        raise SystemExit(1)
    print("Alles in Ordnung.")
