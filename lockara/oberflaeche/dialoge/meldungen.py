#!/usr/bin/env python3
"""dialoge/meldungen.py - kleinere Hinweisfenster: neue Fassung verfuegbar,
Programmteil (z. B. das Suchmodell) fehlt."""

import webbrowser

import customtkinter as ctk

from lockara.kern import einstellungen
from lockara.oberflaeche import farben
from lockara.oberflaeche.i18n import t
from lockara import version


def update_verfuegbar(app, neue_version, download_url, notizen):
    app.attributes("-topmost", False)
    top = ctk.CTkToplevel(app)
    top.title(t("update.available_title"))
    # Ohne Änderungstext reichen 260 Pixel; mit einem längeren würden
    # die Knöpfe sonst aus dem Fenster geschoben.
    top.geometry("400x340" if len(notizen or "") > 160 else "400x260")
    top.attributes("-topmost", True)
    app.nebenfenster_anmelden(top)
    top.grab_set()

    ctk.CTkLabel(
        top, text=t("update.available_heading", version=neue_version), font=("Helvetica", 14, "bold")
    ).pack(padx=20, pady=(20, 4), anchor="w")
    ctk.CTkLabel(
        top, text=t("update.available_current", version=version.APP_VERSION), font=("Helvetica", 11), text_color="#78909c"
    ).pack(padx=20, pady=(0, 10), anchor="w")

    if notizen:
        ctk.CTkLabel(
            top, text=notizen, font=("Helvetica", 10), text_color="#78909c",
            justify="left", wraplength=360
        ).pack(padx=20, pady=(0, 10), anchor="w")

    def herunterladen():
        if download_url:
            webbrowser.open(download_url)
        top.destroy()

    button_zeile = ctk.CTkFrame(top, fg_color="transparent")
    button_zeile.pack(side="bottom", fill="x", padx=20, pady=20)
    ctk.CTkButton(
        button_zeile, text=t("update.later_button"), fg_color="transparent", hover_color=("#e0e0e0", "#3a3a3a"),
        command=top.destroy
    ).pack(side="left")
    ctk.CTkButton(
        button_zeile, text=t("update.download_button"), fg_color=farben.SEITE_KNOPF, hover_color=farben.SEITE_KNOPF_HOVER,
        command=herunterladen
    ).pack(side="right")


def nutzungszaehlung_fragen(app, danach=None):
    """Einmalige Frage: anonyme Nutzungszaehlung erlauben? Ja/Nein wird
    gespeichert (einstellungen.setze_nutzungszaehlung) und ist in den
    Einstellungen jederzeit umstellbar. Schliessen ohne Antwort = Nein."""
    app.attributes("-topmost", False)
    top = ctk.CTkToplevel(app)
    top.title(t("count.title"))
    top.geometry("440x300")
    top.attributes("-topmost", True)
    app.nebenfenster_anmelden(top)

    ctk.CTkLabel(top, text=t("count.heading"), font=("Helvetica", 14, "bold"),
                 justify="left", wraplength=400).pack(padx=20, pady=(20, 8), anchor="w")
    ctk.CTkLabel(top, text=t("count.text"), font=("Helvetica", 11), text_color="#78909c",
                 justify="left", wraplength=400).pack(padx=20, pady=(0, 10), anchor="w")

    def antworten(ja):
        einstellungen.setze_nutzungszaehlung(ja)
        top.destroy()
        if danach:
            danach()

    top.protocol("WM_DELETE_WINDOW", lambda: antworten(False))
    zeile = ctk.CTkFrame(top, fg_color="transparent")
    zeile.pack(side="bottom", fill="x", padx=20, pady=20)
    ctk.CTkButton(zeile, text=t("count.no"), fg_color="transparent",
                  hover_color=("#e0e0e0", "#3a3a3a"), command=lambda: antworten(False)).pack(side="left")
    ctk.CTkButton(zeile, text=t("count.yes"), fg_color=farben.SEITE_KNOPF,
                  hover_color=farben.SEITE_KNOPF_HOVER, command=lambda: antworten(True)).pack(side="right")


def programm_unvollstaendig(app, fehler):
    """Der Gegenfall zum Download-Dialog: hier fehlt kein Modell,
    sondern ein Programmteil. Kein "Erneut versuchen" - das würde nur
    denselben Fehler ein zweites Mal zeigen."""
    app._buttons_entsperren()
    app.verstecke_fortschritt()
    app.setze_status(t("model.incomplete_status"))

    app.attributes("-topmost", False)
    top = ctk.CTkToplevel(app)
    top.title(t("model.incomplete_title"))
    top.geometry("460x300")
    top.attributes("-topmost", True)
    app.nebenfenster_anmelden(top)

    ctk.CTkLabel(
        top, text=t("model.incomplete_heading"), font=("Helvetica", 15, "bold")
    ).pack(padx=20, pady=(20, 8), anchor="w")

    ctk.CTkLabel(
        top, text=t("model.incomplete_body"), font=("Helvetica", 11),
        text_color="#78909c", justify="left", wraplength=410
    ).pack(padx=20, pady=(0, 10), anchor="w")

    ctk.CTkLabel(
        top, text=t("model.download_failed_details", fehler=fehler),
        font=("Helvetica", 10), text_color="#90a4ae", justify="left", wraplength=410
    ).pack(padx=20, pady=(0, 12), anchor="w")

    zeile = ctk.CTkFrame(top, fg_color="transparent")
    zeile.pack(side="bottom", fill="x", padx=20, pady=16)

    ctk.CTkButton(
        zeile, text=t("model.download_failed_close"), fg_color="transparent",
        hover_color=("#e0e0e0", "#3a3a3a"), command=top.destroy
    ).pack(side="left")

    def melden():
        top.destroy()
        app.oeffne_rueckmeldung(vorbelegung=str(fehler))

    ctk.CTkButton(
        zeile, text=t("model.incomplete_report"), fg_color=farben.SEITE_KNOPF,
        hover_color=farben.SEITE_KNOPF_HOVER, command=melden
    ).pack(side="right")
