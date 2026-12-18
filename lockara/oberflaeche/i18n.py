#!/usr/bin/env python3
"""
i18n.py - Übersetzungsmodul für Lockara (Deutsch / Englisch).

Funktionsweise:
- Alle Nutzer-sichtbaren Texte liegen hier als Key -> Text in
  TRANSLATIONS["de"] bzw. TRANSLATIONS["en"]. Die Oberflaeche referenziert nur noch
  t("irgendein.key", ...), nie mehr feste deutsche Strings direkt im
  Widget-Code (interne print()-Meldungen/Kommentare/Docstrings sind davon
  ausgenommen - die sieht nie ein Nutzer, nur du beim Debuggen).
- Die Sprache wird beim Programmstart ermittelt:
    1. Manuelle Auswahl aus config.json ("sprache": "de"/"en"), falls
       vorhanden - hat immer Vorrang vor der Systemsprache.
    2. Sonst: Systemsprache (plattform.systemsprache).
    3. Fallback: Deutsch.
- Ein Sprachwechsel im Einstellungsfenster wirkt sofort: setze_sprache()
  stellt um, danach baut das Hauptfenster seine Oberflaeche neu auf.
"""

from lockara import plattform
from lockara.kern.einstellungen import lade_config, speichere_config

UNTERSTUETZTE_SPRACHEN = ("de", "en")


def _lade_gespeicherte_sprache():
    try:
        sprache = lade_config().get("sprache")
        if sprache in UNTERSTUETZTE_SPRACHEN:
            return sprache
    except Exception:
        pass
    return None


def _ermittle_startsprache():
    # Die Systemsprache fragt plattform/ ab - auf dem Mac ueber NSLocale,
    # unter Windows ueber die Anzeigesprache. Frueher stand hier nur der
    # Mac-Weg, unter Windows startete die Oberflaeche immer auf Deutsch.
    return (_lade_gespeicherte_sprache()
            or plattform.systemsprache(UNTERSTUETZTE_SPRACHEN)
            or "de")


# Einmal beim Import ermittelt, danach nur noch ueber setze_sprache().
SPRACHE = _ermittle_startsprache()


def aktuelle_sprache():
    return SPRACHE


def setze_sprache(code):
    """Stellt die Sprache um - SOFORT fuer alle folgenden t()-Aufrufe und
    dauerhaft in config.json. Die Oberflaeche baut danach ihre Fenster neu
    auf (siehe Hauptfenster.wende_sprache_live_an)."""
    global SPRACHE
    if code not in UNTERSTUETZTE_SPRACHEN:
        return
    SPRACHE = code
    try:
        config = lade_config()
        config["sprache"] = code
        speichere_config(config)
    except Exception:
        pass


def t(key, **kwargs):
    """Liefert den übersetzten Text zu 'key' in der aktuell aktiven Sprache.
    Platzhalter (z.B. {anzahl}) werden über **kwargs befüllt. Fehlt ein Key
    in der aktiven Sprache, wird auf Deutsch zurückgefallen; fehlt er dort
    auch, wird der Key selbst zurückgegeben (auffälliger als ein Absturz,
    falls doch mal eine Übersetzung vergessen wurde)."""
    text = TRANSLATIONS.get(SPRACHE, {}).get(key)
    if text is None:
        text = TRANSLATIONS["de"].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


TRANSLATIONS = {
    "de": {
        # ------------------------------------------------------------------
        # Grundsatz fuer alle Texte in dieser Datei:
        # Sachlich, per Sie, ohne Ausrufezeichen und ohne Symbole in
        # Beschriftungen. Schaltflaechen benennen die Handlung ("Ordner
        # hinzufuegen"), Statusmeldungen berichten einen Zustand
        # ("Index aktualisiert") - sie kommentieren ihn nicht.
        # ------------------------------------------------------------------

        # Seitenleiste
        "sidebar.title": "Aktionen",
        "sidebar.appearance": "Darstellung",
        "sidebar.theme_system": "System",
        "sidebar.theme_light": "Hell",
        "sidebar.theme_dark": "Dunkel",
        "sidebar.quit": "Beenden",
        "sidebar.favorites": "Favoriten",
        "sidebar.add_folder": "Ordner hinzufügen",
        "sidebar.manage_folders": "Ordner verwalten",
        "sidebar.update_index": "Index aktualisieren",
        "sidebar.settings": "Einstellungen …",
        "sidebar.errors_button": "{anzahl} Dateien ohne Text",

        # Suchbereich
        "search.placeholder": "Wonach suchen Sie?",
        "search.button": "Suchen",
        "history.title": "Letzte Suchen",
        "history.clear": "Suchverlauf löschen",
        "history.cleared": "Suchverlauf gelöscht",
        "filter.all_time": "Alle Zeiträume",
        "filter.7_days": "Letzte 7 Tage",
        "filter.this_month": "Dieser Monat",
        "filter.this_year": "Dieses Jahr",
        "welcome.text": "Bereit.\n\nGeben Sie oben ein, wonach Sie suchen.",
        "status.ready": "Bereit",
        "cancel": "Abbrechen",

        # Statusmeldungen
        "status.autoreindex_started": "Änderung erkannt, Index wird aktualisiert",
        "status.autostart_enabled": "Start mit dem Mac aktiviert",
        "status.autostart_disabled": "Start mit dem Mac deaktiviert",
        "status.autostart_error": "Start mit dem Mac konnte nicht eingerichtet werden: {fehler}",
        "status.no_favorites": "Keine Favoriten vorhanden",

        # Trefferkarte
        "card.similar": "Ähnliche",
        "card.preview": "Vorschau",
        "card.finder": "Im Finder",
        "card.open": "Öffnen",
        "card.print": "Drucken",
        "print.status_sent": "An den Drucker gesendet: {name}",
        "print.status_error": "Drucken nicht möglich ({name}): {fehler}",
        "similar.query_prefix": "Ähnlich zu: {name}",
        "similar.status_searching": "Ähnliche Dokumente werden gesucht",
        "similar.status_no_vector": "Für diese Datei liegen keine Suchdaten vor. Sie konnte vermutlich nicht gelesen werden.",

        # Indexierung
        "index.status_already_running": "Die Indexierung läuft bereits",
        "index.status_need_folder": "Fügen Sie zunächst einen Ordner hinzu",
        "index.status_starting": "Indexierung gestartet. Sie können bereits suchen.",
        "index.status_cancelling": "Indexierung wird abgebrochen",
        "index.status_done": "Index aktualisiert",
        "index.status_cancelled": "Indexierung abgebrochen",
        "index.status_error": "Die Indexierung ist fehlgeschlagen: {fehler}",
        "index.notification_title": "Lockara",
        "index.notification_body": "Die Indexierung ist abgeschlossen.",
        "index.progress_indexing": "Indexiere {n} von {gesamt}: {name} – noch etwa {zeit}",
        "index.progress_calculating": "{text} – noch etwa {zeit}",
        "time.under_minute": "< 1 Min.",
        "time.minutes": "{minuten} Min.",
        "time.hours": "{stunden} Std. {minuten} Min.",
        "index.progress_vectors": "Bereite die Suche vor ({batch} von {batches})",

        # Nicht lesbare Dateien
        "errors.dialog_title": "Dateien ohne durchsuchbaren Text",
        "errors.dialog_heading": "Aus {anzahl} Dateien ließ sich kein Text gewinnen",
        "errors.dialog_reason": "Das ist meist kein Fehler. Häufig handelt es sich um reine Bilddateien —\nein eingescanntes Foto oder eine Grafik enthält keinen Text, der sich\ndurchsuchen ließe.\n\nSeltenere Ursachen: ein beschädigtes PDF, ein abgebrochener Download,\noder ein Ordner, für den macOS den Zugriff verweigert.",
        "errors.retry_button": "Bei der nächsten Indexierung erneut versuchen",
        "errors.close_button": "Schließen",
        "errors.retry_status": "{anzahl} Dateien werden jetzt erneut gelesen",

        # Suche
        "search.status_searching": "Suche läuft",
        "search.status_refining": "Treffer werden geprüft …",
        "search.status_error": "Die Suche ist fehlgeschlagen: {fehler}",
        "search.status_no_index": "Kein Index vorhanden. Aktualisieren Sie zunächst den Index.",
        "search.status_no_results": "Keine Treffer",
        "search.status_results_loaded": "{anzahl} Treffer",
        "results.none_no_folder": "Es wurde noch kein Ordner hinzugefügt.\n\nWählen Sie links »Ordner hinzufügen«, um festzulegen, was durchsucht werden soll.",
        "results.none_filtered": "Keine Treffer für »{anfrage}« mit den gesetzten Filtern.\n\nMöglicherweise ist der Dateityp des gesuchten Dokuments oben abgewählt.",
        "results.none_never_indexed": "Es wurde noch nicht indexiert.\n\nWählen Sie links »Index aktualisieren«, um die Ordner einzulesen.",
        "results.none_generic": "Keine Treffer für »{anfrage}«.\n\nIn den überwachten Ordnern passt kein Dokument zu dieser Anfrage.\nLiegt das gesuchte Dokument woanders, fügen Sie den Ordner links hinzu.",

        # Ordnerverwaltung
        "folders.dialog_title": "Durchsuchte Ordner",
        "folders.heading": "Durchsuchte Ordner",
        "folders.empty": "Es wurde noch kein Ordner hinzugefügt.",
        "folders.remove_confirm_title": "Ordner entfernen",
        "folders.remove_confirm_body": "Soll dieser Ordner nicht mehr durchsucht werden?\n\n{pfad}\n\nBereits indexierte Inhalte bleiben bis zur nächsten Aktualisierung erhalten.",
        "folders.remove_button": "Entfernen",
        "folders.add_button": "Ordner hinzufügen",
        "folders.close_button": "Schließen",
        "folders.picker_title": "Ordner auswählen",
        "folders.status_added": "Hinzugefügt: {ordner}",

        # Einstellungen
        "settings.window_title": "Einstellungen",
        "settings.tab_general": "Allgemein",
        "settings.tab_help": "Hilfe",
        "settings.tab_scanner": "Scanner",
        "scan.description": "Scan-Eingang: Legen Sie fest, in welchen Ordner Ihr Scanner speichert. Jeder neue Scan wird automatisch gelesen (auch mit Texterkennung) und ist danach durchsuchbar.",
        "scan.none": "Kein Scan-Eingang eingestellt",
        "scan.picker_title": "Scan-Eingang auswählen",
        "scan.choose_button": "Ordner wählen …",
        "scan.off_button": "Ausschalten",
        "scan.status_set": "Scan-Eingang: {ordner}",
        "scan.status_off": "Scan-Eingang ausgeschaltet. Bisherige Scans bleiben durchsuchbar.",
        "scan.setup_hint": "Einrichten am Drucker (z. B. Canon imageRUNNER): Ordner am Mac freigeben (Systemeinstellungen › Allgemein › Teilen › Dateifreigabe), dann am Drucker unter „Scannen und Senden“ ein Ziel „Datei (SMB)“ mit Rechnername, Freigabe, Benutzer und Passwort anlegen. Dateiformat: PDF.",
        "scan.notification_one": "Neuer Scan durchsuchbar: {name}",
        "scan.notification_many": "{n} neue Scans durchsuchbar",
        "settings.tab_backup": "Sicherung",
        "settings.tab_privacy": "Datenschutz",
        "settings.autostart_checkbox": "Lockara mit dem Mac starten",
        "settings.version_label": "Version {version}",
        "settings.check_updates_button": "Nach Updates suchen",
        "settings.auto_update_checkbox": "Beim Start nach neuen Fassungen suchen",
        "settings.auto_update_hint": "Fragt einmal bei lockara.de (ersatzweise GitHub) nach der neuesten Versionsnummer. Übertragen werden Programmversion und Betriebssystem, nichts aus Ihren Dateien.",
        "settings.count_checkbox": "Anonym mitzählen, dass Lockara benutzt wird",
        "settings.count_hint": "Schickt bei der Update-Prüfung zusätzlich eine zufällige Nummer mit, damit ein Rechner nur einmal pro Tag gezählt wird. Kein Name, keine Dateien, keine Suchanfragen.",
        "count.title": "Lockara verbessern",
        "count.heading": "Darf Lockara anonym mitzählen, dass es benutzt wird?",
        "count.text": "Lockara wird von einer Person in Bielefeld entwickelt. Um zu sehen, ob sich die Arbeit lohnt, würde die App bei der Update-Prüfung eine zufällige Nummer mitschicken – nur damit Ihr Rechner einmal pro Tag gezählt wird.\n\nKein Name, keine Dateien, keine Suchanfragen. In den Einstellungen jederzeit abschaltbar.",
        "count.yes": "Ja, gern",
        "count.no": "Nein danke",
        "settings.tab_license": "Lizenz",
        "license.valid_title": "Lizenziert",
        "license.valid_text": "Lizenziert für {name}\n{plaetze} Arbeitsplätze, gültig bis {bis}",
        "license.grace_title": "Lizenz abgelaufen – bitte verlängern",
        "license.grace_text": "Die Lizenz für {name} ist am {bis} abgelaufen. Lockara läuft {tage} Tage normal weiter, damit Zeit zum Verlängern bleibt.",
        "license.expired_title": "Lizenz abgelaufen",
        "license.expired_text": "Die Lizenz für {name} ist am {bis} abgelaufen. Die Suche funktioniert weiter; bitte laden Sie eine verlängerte Lizenzdatei.",
        "license.invalid_title": "Lizenzdatei ungültig",
        "license.invalid_text": "Diese Datei ist keine gültige Lockara-Lizenz oder wurde verändert. Bitte verwenden Sie die Datei so, wie Sie sie erhalten haben.",
        "license.none_title": "Keine Lizenz geladen",
        "license.none_text": "Wenn Sie eine Lizenzdatei erhalten haben, laden Sie sie hier.",
        "license.load_button": "Lizenzdatei laden …",
        "license.file_type": "Lockara-Lizenz",
        "license.offline_hint": "Die Lizenz wird ausschließlich auf diesem Rechner geprüft. Dafür besteht keine Verbindung ins Internet.",
        "license.status_expired": "Lizenz abgelaufen am {bis} – bitte verlängern (Einstellungen › Lizenz)",
        "settings.language_label": "Sprache",

        # Sicherung
        "backup.description": "Sichert die durchsuchten Ordner und Favoriten in einer Datei –\nfür ein Backup oder für die Einrichtung auf einem weiteren Mac.",
        "backup.export_button": "Einstellungen sichern",
        "backup.import_button": "Einstellungen wiederherstellen",
        "backup.export_title": "Einstellungen sichern",
        "backup.export_status": "Einstellungen gesichert: {name}",
        "backup.export_error": "Die Sicherung ist fehlgeschlagen: {fehler}",
        "backup.import_title": "Einstellungen wiederherstellen",
        "backup.import_filetype": "JSON-Datei",
        "backup.import_status": "Wiederhergestellt: {ordner} Ordner, {favoriten} Favoriten. Aktualisieren Sie nun den Index.",
        "backup.import_error": "Die Wiederherstellung ist fehlgeschlagen: {fehler}",

        # Ersteinrichtung: Suchmodell
        "model.download_failed_details": "Meldung: {fehler}",
        "model.download_failed_close": "Später",
        "model.incomplete_status": "Der Programmteil für die Suche fehlt",
        "model.incomplete_title": "Programm unvollständig",
        "model.incomplete_heading": "Ein Programmteil fehlt",
        "model.incomplete_body": "Dieser Fassung von Lockara fehlt ein Bestandteil, der beim Erstellen des Programms hätte mitgeliefert werden müssen. An Ihrer Internetverbindung oder Ihrem Mac liegt es nicht, und ein erneuter Versuch führt zum selben Ergebnis.\n\nBitte laden Sie die aktuelle Fassung herunter. Ist der Fehler dort noch vorhanden, melden Sie ihn bitte mit der Meldung unten.",
        "model.incomplete_report": "Fehler melden",

        # Texterkennung
        "help.ocr_heading": "Eingescannte Dokumente",
        "help.ocr_available": "Texterkennung aktiv über {engine}. Eingescannte PDF-Dateien werden mit durchsucht.",
        "help.ocr_missing": "Auf diesem Mac steht keine Texterkennung zur Verfügung. Eingescannte PDF-Dateien werden übersprungen, alle übrigen Formate normal durchsucht.",

        # Rückmeldung und fehlende Berechtigungen
        "help.feedback_heading": "Etwas funktioniert nicht?",
        "help.feedback_text": "Schildern Sie kurz, was Sie erwartet haben und was stattdessen geschah. Version und Systemangaben werden automatisch eingetragen — Dateinamen oder Inhalte werden nicht übermittelt.",
        "help.feedback_button": "Rückmeldung schreiben",
        "help.feedback_failed": "Das E-Mail-Programm ließ sich nicht öffnen. Schreiben Sie stattdessen an {adresse}",
        "feedback.bar_text": "Kommen Sie mit Lockara zurecht? Eine kurze Rückmeldung hilft mir sehr.",
        "feedback.bar_button": "Rückmeldung schreiben",
        "feedback.bar_later": "Nicht jetzt",
        "permission.status": "{anzahl} Ordner ohne Zugriffsberechtigung",
        "permission.dialog_title": "Zugriff verweigert",
        "permission.dialog_heading": "macOS erlaubt den Zugriff auf {anzahl} Ordner nicht",
        "permission.dialog_body": "Diese Ordner konnten nicht gelesen werden. macOS schützt bestimmte Bereiche und fragt normalerweise einmal nach Erlaubnis.\n\nÖffnen Sie Systemeinstellungen › Datenschutz & Sicherheit › Festplattenvollzugriff und setzen Sie dort den Haken bei Lockara. Danach genügt ein Klick auf »Index aktualisieren«.",
        "permission.open_settings": "Systemeinstellungen öffnen",

        # Hilfe
        "help.guide_heading": "Einführung",
        "help.guide_text": "Zeigt die Einführung erneut: Suchprinzip, Funktionsumfang, Umgang mit Ihren Daten und Bedienung.",
        "help.guide_button": "Einführung anzeigen",
        "help.trouble_heading": "Wenn nichts gefunden wird",
        "help.trouble_text": "Prüfen Sie der Reihe nach:\n\nIst der betreffende Ordner unter »Ordner verwalten« eingetragen?\nIst die Indexierung abgeschlossen? Der Stand steht unten im Hauptfenster.\nIst der Dateityp in der Filterleiste möglicherweise abgewählt?\n\nGelesen werden PDF, Word, Excel, PowerPoint, Text- und Markdown-Dateien.",

        # Datenschutz
        "privacy.heading": "Ihre Daten bleiben auf Ihrem Mac",
        "privacy.intro": "In durchsuchten Ordnern liegen häufig vertrauliche Unterlagen – Verträge,\nRechnungen, Ausweiskopien. Deshalb im Einzelnen, was mit ihnen geschieht:",
        "privacy.section1_title": "Keine Datei verlässt diesen Mac.",
        "privacy.section1_text": "Jede Datei wird lokal gelesen und lokal durchsucht. Es findet keine Übertragung an einen Server statt.",
        "privacy.section2_title": "Auch die Auswertung erfolgt lokal.",
        "privacy.section2_text": "Das Modell, das Ihre Suchanfragen auswertet, arbeitet vollständig offline auf diesem Mac. Es besteht keine Verbindung, über die Inhalte abfließen könnten.",
        "privacy.section3_title": "Die Suche braucht kein Internet.",
        "privacy.section3_text": "Das Suchmodell ist Teil des Programms und wird nicht nachgeladen. Lockara baut für die Suche keine Verbindung ins Internet auf – auch nicht beim ersten Start. Einzige Verbindung: die Frage nach neuen Fassungen beim Start, ohne Inhalte, unter „Allgemein“ abschaltbar.",
        "privacy.section4_title": "Der Index bleibt in Ihrer Hand.",
        "privacy.section4_text": "Er liegt als gewöhnliche Datei in Ihrem Benutzerordner und lässt sich jederzeit einsehen oder löschen.",
        "privacy.closing": "Lockara sieht Ihre Dateien für Sie durch – und sonst niemand.",

        # ------------------------------------------------------------------
        # Einführung (fünf Schritte)
        # ------------------------------------------------------------------
        "guide.title": "Lockara",
        "guide.step_label": "{n} von {gesamt}",
        "guide.back": "Zurück",
        "guide.next": "Weiter",
        "guide.skip": "Überspringen",
        "guide.finish": "Fertig",

        # Schritt 1 – Suchprinzip
        "guide.s1_heading": "Suche nach Inhalten, nicht nach Dateinamen",
        "guide.s1_text": "Die Dateisuche des Systems vergleicht Zeichenketten. Lockara wertet\naus, worum es in einem Dokument geht. Sie beschreiben den Inhalt, der\nDateiname spielt keine Rolle.",
        "guide.s1_examples_title": "Beispiele",
        "guide.s1_ex1_query": "Rechnung Autowerkstatt",
        "guide.s1_ex1_hit": "findet  scan_2024_11.pdf",
        "guide.s1_ex2_query": "Kündigung Mobilfunkvertrag",
        "guide.s1_ex2_hit": "findet  Schreiben_final_v3.docx",
        "guide.s1_ex3_query": "Notizen zur Budgetbesprechung",
        "guide.s1_ex3_hit": "findet  Meeting 14.03..md",
        "guide.s1_footer": "Ergänzend läuft eine klassische Stichwortsuche mit, sodass auch exakte\nBegriffe, Namen und Nummern zuverlässig gefunden werden.",

        # Schritt 2 – Funktionsumfang
        "guide.s2_heading": "Funktionsumfang",
        "guide.s2_text": "Ein Überblick über das, was Ihnen zur Verfügung steht.",
        "guide.s2_g1_title": "Suche",
        "guide.s2_g1_items": "Inhaltliche Suche, kombiniert mit Stichwortsuche\nÄhnliche Dokumente zu einem Treffer\nFilter nach Dateityp und Zeitraum\nVerlauf der letzten Suchanfragen\nHervorgehobene Fundstellen in der Trefferliste",
        "guide.s2_g2_title": "Unterstützte Formate",
        "guide.s2_g2_items": "PDF, Word, Excel, PowerPoint\nText- und Markdown-Dateien\nEingescannte PDF-Dateien über Texterkennung",
        "guide.s2_g3_title": "Umgang mit Treffern",
        "guide.s2_g3_items": "Öffnen per Doppelklick\nVorschau ohne Öffnen der Anwendung\nAnzeigen im Finder\nFavoriten für wiederkehrende Dokumente",
        "guide.s2_g4_title": "Index",
        "guide.s2_g4_items": "Beliebig viele Ordner gleichzeitig\nAutomatische Aktualisierung bei Änderungen\nParallele Verarbeitung, Suche bleibt möglich\nÜbersicht nicht lesbarer Dateien",
        "guide.s2_g5_title": "Programm",
        "guide.s2_g5_items": "Aufruf mit Befehl-Umschalt-F aus jeder Anwendung\nStart mit dem Mac\nHelle und dunkle Darstellung\nDeutsch und Englisch\nSicherung und Wiederherstellung der Einstellungen",

        # Schritt 3 – Datenschutz
        "guide.s3_heading": "Ihre Daten bleiben auf Ihrem Mac",
        "guide.s3_text": "In durchsuchten Ordnern liegen häufig vertrauliche Unterlagen. Deshalb\nim Einzelnen, was mit ihnen geschieht:",
        "guide.s3_point1": "Jede Datei wird lokal gelesen. Es findet keine Übertragung an einen Server statt.",
        "guide.s3_point2": "Auch die Auswertung erfolgt lokal. Es besteht keine Verbindung, über die Inhalte abfließen könnten.",
        "guide.s3_point3": "Der Index liegt als gewöhnliche Datei in Ihrem Benutzerordner und lässt sich jederzeit löschen.",
        "guide.s3_download_title": "Ohne Internet",
        "guide.s3_download_text": "Das Suchmodell ist Teil des Programms. Es wird nichts nachgeladen, und\nLockara braucht für die Suche keine Internetverbindung – auch nicht\nbeim ersten Start.",

        # Schritt 4 – Ordner
        "guide.s4_heading": "Zu durchsuchende Ordner",
        "guide.s4_text": "Beginnen Sie mit wenigen Ordnern. Weitere lassen sich jederzeit ergänzen.\nUmfangreiche Ordner benötigen beim ersten Einlesen entsprechend Zeit.",

        # Schritt 5 – Bedienung
        "guide.s5_heading": "Zur Bedienung",
        "guide.s5_text": "Die Ordner werden nun einmalig eingelesen. Der Fortschritt wird im\nHauptfenster angezeigt; suchen können Sie bereits währenddessen.",
        "guide.s5_tips_title": "Drei Hinweise für die tägliche Arbeit",
        "guide.s5_tip1": "Formulieren Sie ganze Sätze. »Wo war der Vertrag mit der langen Kündigungsfrist?« liefert bessere Ergebnisse als ein einzelnes Stichwort.",
        "guide.s5_tip2": "Befehl-Umschalt-F öffnet Lockara aus jeder Anwendung heraus, ohne den Arbeitsablauf zu unterbrechen.",
        "guide.s5_tip3": "Neue und geänderte Dateien werden selbsttätig nachgelesen. Ein manuelles Aktualisieren ist nur nach dem Hinzufügen eines Ordners nötig.",
        "guide.s5_footer": "Die Einführung finden Sie jederzeit unter Einstellungen › Hilfe.",

        # Ordnerauswahl (auch im Guide verwendet)
        "onboarding.title": "Lockara einrichten",
        "onboarding.heading": "Willkommen bei Lockara",
        "onboarding.subtitle": "Wählen Sie, welche Ordner durchsucht werden sollen.",
        "onboarding.documents": "Dokumente",
        "onboarding.downloads": "Downloads",
        "onboarding.desktop": "Schreibtisch",
        "onboarding.add_folder_button": "Weiteren Ordner wählen …",
        "onboarding.picker_title": "Ordner hinzufügen",
        "onboarding.extra_prefix": "Zusätzlich ausgewählt:\n",
        "onboarding.skip": "Überspringen",
        "onboarding.start": "Fertig",
        "onboarding.status_none_selected": "Kein Ordner ausgewählt. Sie können jederzeit über »Ordner hinzufügen« beginnen.",
        "onboarding.status_skipped": "Einrichtung übersprungen. Fügen Sie bei Bedarf über »Ordner hinzufügen« einen Ordner hinzu.",

        # Updates
        "index.rebuild_title": "Suchindex wird neu aufgebaut",
        "index.rebuild_body": "Das Suchmodell hat sich mit dieser Fassung geändert. Der gespeicherte Index passt nicht mehr dazu und wird jetzt neu aufgebaut.\n\nSie können Lockara währenddessen weiter benutzen - bis der Aufbau durch ist, findet die Suche allerdings noch nicht alles.",
        "update.check_failed_title": "Update-Prüfung nicht möglich",
        "update.check_failed_body": "Es konnte nicht nach Updates gesucht werden.\n\nMöglich ist eine fehlende Internetverbindung, aber ebenso eine Störung auf unserer Seite. Lockara selbst arbeitet unabhängig davon normal weiter.\n\nMeldung: {fehler}",
        "update.up_to_date_title": "Keine neue Version",
        "update.up_to_date_body": "Sie verwenden bereits die aktuelle Version {version}.",
        "update.available_title": "Update verfügbar",
        "update.available_heading": "Version {version} steht bereit",
        "update.available_current": "Installiert ist derzeit Version {version}.",
        "update.later_button": "Später",
        "update.download_button": "Herunterladen",
        # --- Personensuche (DSGVO), dialoge/personensuche.py ---
        "sidebar.person_search": "Personensuche (DSGVO)",
        "person.window_title": "Personensuche (DSGVO)",
        "person.heading": "In welchen Dokumenten kommt eine Person vor?",
        "person.intro": "Für Auskunftsersuchen (Art. 15 DSGVO) und Löschanträge (Art. 17). Lockara durchsucht den vorhandenen Index – auch Scans – nach allen Schreibweisen. Es wird nichts gelöscht und nichts gespeichert.",
        "person.field_name": "Name *",
        "person.field_name_hint": "z. B. Sabine Wortmann oder Wortmann, Sabine",
        "person.field_birth": "Geburtsdatum",
        "person.field_birth_hint": "TT.MM.JJJJ",
        "person.field_address": "Anschrift",
        "person.field_address_hint": "Straße und Hausnummer",
        "person.field_email": "E-Mail",
        "person.field_phone": "Telefon",
        "person.field_more": "Weitere Merkmale",
        "person.field_more_hint": "Aktenzeichen, Kunden- oder Mandantennummer – eins pro Zeile",
        "person.field_names": "Weitere Namen",
        "person.field_names_hint": "z. B. Geburtsname, früherer Name – mit Komma trennen",
        "person.field_received": "Anfrage eingegangen am",
        "person.error_eingang_unlesbar": "Datum nicht lesbar",
        "person.error_eingang_zukunft": "liegt in der Zukunft",
        "person.deadline": "Antwort fällig bis {bis} – noch {tage} Tage (verlängerbar bis {lang}, Verlängerung vorher mitteilen)",
        "person.deadline_today": "Antwort heute fällig ({bis}) – verlängerbar bis {lang}, wenn das vorher mitgeteilt wurde",
        "person.deadline_over": "Frist abgelaufen am {bis} – verlängert nur, wenn das rechtzeitig mitgeteilt wurde (bis {lang})",
        "person.third_chip": "Daten Dritter: {arten} – vor Herausgabe schwärzen",
        "person.third_email": "E-Mail",
        "person.third_telefon": "Telefon",
        "person.third_iban": "IBAN",
        "person.reviewer_prompt": "Wer hat die Treffer geprüft? (steht im Bericht, kann leer bleiben)",
        "person.search_button": "Suchen",
        "person.cancel_button": "Abbrechen",
        "person.close_button": "Schließen",
        "person.report_button": "Bericht als PDF speichern …",
        "person.open_button": "Öffnen",
        "person.show_button": "Zeigen",
        "person.searching": "Durchsuche {n} von {gesamt} Dateien …",
        "person.summary": "{gesamt} Dateien gefunden: {sicher} sicher, {wahrscheinlich} wahrscheinlich, {pruefen} prüfen · {durchsucht} Dateien durchsucht",
        "person.no_results": "Keine Fundstellen in {durchsucht} durchsuchten Dateien.",
        "person.unreadable_warning": "{anzahl} Dateien sind ohne lesbaren Text und konnten nicht durchsucht werden – sie stehen im Bericht.",
        "person.cancelled": "Abgebrochen – das Ergebnis ist unvollständig.",
        "person.indexing_warning": "Die Indexierung läuft noch. Dateien, die noch nicht eingelesen sind, fehlen im Ergebnis.",
        "person.no_index": "Es ist noch nichts indexiert. Fügen Sie zuerst Ordner hinzu und lassen Sie sie einlesen.",
        "person.error_name": "Bitte einen Namen eingeben.",
        "person.error_birth": "Das Geburtsdatum ist nicht lesbar. Bitte als TT.MM.JJJJ eingeben.",
        "person.error_general": "Die Suche ist fehlgeschlagen: {fehler}",
        "person.report_saved": "Bericht gespeichert: {pfad}",
        "person.report_failed": "Der Bericht konnte nicht gespeichert werden: {fehler}",
        "person.report_filename": "Personensuche_{name}_{datum}.pdf",
        "person.locked_heading": "Die Personensuche gehört zur Lizenz",
        "person.locked_text": "Mit der Personensuche beantworten Kanzleien und Unternehmen Auskunftsersuchen in Minuten statt Tagen – mit einem Bericht als Nachweis für die Akte. Sie ist in der Lizenz für Kanzleien und Unternehmen enthalten.\n\nProbieren Sie sie 14 Tage kostenlos aus: Auf lockara.de bekommen Sie sofort einen Lizenzcode, den Sie hier einfügen.",
        "person.request_trial": "Testlizenz sofort holen",
        "person.code_label": "Lizenzcode",
        "person.code_hint": "Den Lizenzcode (beginnt mit LOCKARA-) hier einfügen",
        "person.activate": "Freischalten",
        "person.code_invalid": "Dieser Code ist ungültig. Bitte vollständig kopieren – er beginnt mit LOCKARA-.",
        "person.code_expired": "Dieser Code ist abgelaufen (gültig bis {bis}).",
        "person.trial_expired": "Ihre Testlizenz ist am {bis} abgelaufen. Für die weitere Nutzung schreiben Sie an kontakt@lockara.de.",
        "person.trial_active": "Testlizenz für {name} · gültig bis {bis}",
        "person.mail_subject": "Testlizenz für die Lockara-Personensuche",
        "person.mail_body": "Guten Tag,\n\nich möchte die Personensuche (DSGVO) von Lockara testen.\n\nKanzlei / Firma: \nAnsprechpartner: \nAnzahl Arbeitsplätze: \n\nViele Grüße",
        "report.trial_suffix": "{name} (Testlizenz bis {bis})",
        "license.trial_title": "Testlizenz",
        "license.trial_text": "Testlizenz für {name}, gültig bis {bis}. Danach ist die Personensuche wieder gesperrt; die normale Suche bleibt frei.",
        "license.trial_expired_title": "Testlizenz abgelaufen",
        "license.trial_expired_text": "Die Testlizenz für {name} ist am {bis} abgelaufen. Für eine Lizenz: kontakt@lockara.de",
        "license.code_label": "Lizenzcode einfügen",
        "license.code_button": "Code aktivieren",
        "person.locked_settings": "Lizenz laden …",
        "person.level_sicher": "Sicher",
        "person.level_wahrscheinlich": "Wahrscheinlich",
        "person.level_pruefen": "Prüfen",
        "person.level_sicher_explain": "Name zusammen mit einem weiteren Merkmal der Person.",
        "person.level_wahrscheinlich_explain": "Voller Name, oder ein eindeutiges Merkmal (z. B. Anschrift, E-Mail, Aktenzeichen) ohne Namen.",
        "person.level_pruefen_explain": "Nur der Nachname oder nur das Geburtsdatum – kann auch jemand anderes sein.",
        "person.trait_name_voll": "Name",
        "person.trait_name_teil": "Nachname",
        "person.trait_geburtsdatum": "Geburtsdatum",
        "person.trait_anschrift": "Anschrift",
        "person.trait_email": "E-Mail",
        "person.trait_telefon": "Telefon",
        "person.trait_weitere": "Weiteres Merkmal",
        "person.trait_iban": "IBAN",
        "person.lead": "Für Auskunftsersuchen (Art. 15) und Löschanträge (Art. 17). Durchsucht den Index – auch Scans – in allen Schreibweisen. Nichts wird gelöscht oder gespeichert.",
        "person.required": "Pflichtfeld",
        "person.trial_badge": "Testlizenz · noch {tage} Tage",
        "person.trial_badge_last": "Testlizenz · letzter Tag",
        "person.empty_title": "Noch keine Suche",
        "person.empty_text": "Der Name genügt. Jedes weitere Merkmal macht die Treffer sicherer.",
        "person.running_title": "Suche läuft",
        "person.results_title": "Ergebnis",
        "person.files_searched": "{anzahl} Dateien durchsucht",
        "person.no_results_title": "Keine Fundstellen",
        "person.no_results_text": "Die Person kommt in {durchsucht} durchsuchten Dateien nicht vor. Auch das lässt sich als Bericht für die Akte speichern.",
        "person.no_index_title": "Noch nichts indexiert",
        "person.error_title": "Die Suche ist fehlgeschlagen",
        "person.more_rows": "{anzahl} weitere Dateien stehen im Bericht.",
        "person.locked_try_title": "14 Tage kostenlos testen",
        "person.locked_try_text": "Auf lockara.de ein kurzes Formular ausfüllen – der Lizenzcode erscheint sofort. Ihn dann unten einfügen.",
        "report.title": "Suche nach personenbezogenen Daten",
        "report.created": "Erstellt am",
        "report.searched_for": "Gesucht nach",
        "report.details": "Angaben",
        "report.folders": "Durchsuchte Ordner",
        "report.files": "Durchsuchte Dateien",
        "report.index_date": "Stand des Index",
        "report.program": "Programm",
        "report.licensee": "Lizenznehmer",
        "report.summary": "Ergebnis: {gesamt} Dateien – {sicher} sicher, {wahrscheinlich} wahrscheinlich, {pruefen} prüfen",
        "report.no_results": "In den durchsuchten Dateien wurde keine Fundstelle zu dieser Person gefunden.",
        "report.cancelled": "Die Suche wurde abgebrochen. Dieses Ergebnis ist unvollständig.",
        "report.unreadable_title": "Nicht durchsuchbare Dateien",
        "report.unreadable_text": "Diese Dateien liegen in den durchsuchten Ordnern, enthalten aber keinen lesbaren Text (z. B. Bilder, geschützte oder beschädigte Dateien). Sie müssen von Hand geprüft werden.",
        "report.note_title": "Hinweis",
        "report.note_text": "Durchsucht wurden ausschließlich die Dateien im Suchindex von Lockara zum angegebenen Stand, also die Dateien in den oben genannten Ordnern. Gespeicherte E-Mails (.eml, .msg) sind enthalten, nicht aber E-Mail-Postfächer selbst, der Inhalt von E-Mail-Anhängen, Fachanwendungen, Datenbanken und Papierakten. Gefunden werden die angegebenen Merkmale in üblichen Schreibweisen; Tippfehler oder stark abweichende Schreibweisen können fehlen. Der Bericht ist ein Hilfsmittel und keine rechtliche Bewertung. Ob und welche Daten zu beauskunften oder zu löschen sind, entscheidet der Verantwortliche – Aufbewahrungspflichten sind zu beachten.",
        "report.page": "Seite {n}",
        "report.more_spots": "+ {n} weitere Fundstellen",
        "report.date_format": "%d.%m.%Y, %H:%M Uhr",
        "report.traits": "Gefunden:",
        "report.other_name": "Auch gesucht nach",
        "report.received": "Anfrage eingegangen am",
        "report.deadline": "Antwort fällig bis",
        "report.deadline_extended": "Bei Verlängerung bis",
        "report.reviewer": "Geprüft von",
        "report.decisions": "Prüfung: {bestaetigt} bestätigt, {kein_bezug} ohne Bezug, {zurueckgehalten} zurückgehalten, {offen} offen",
        "report.decision": "Entscheidung:",
        "report.third_party": "Enthält Daten Dritter ({arten}) – vor Herausgabe prüfen und gegebenenfalls schwärzen (Art. 15 Abs. 4 DSGVO).",
        "report.third_email": "{n} fremde E-Mail-Adresse(n)",
        "report.third_telefon": "{n} Telefonnummer(n)",
        "report.third_iban": "{n} IBAN",
        "report.day_format": "%d.%m.%Y",
        "person.decision_offen": "offen",
        "person.decision_bestaetigt": "gehört dazu",
        "person.decision_kein_bezug": "kein Bezug",
        "person.decision_zurueckgehalten": "zurückgehalten",
    },
    "en": {
        # Same principle as the German section: plain, factual wording, no
        # exclamation marks, no symbols inside labels.

        # Sidebar
        "sidebar.title": "Actions",
        "sidebar.appearance": "Appearance",
        "sidebar.theme_system": "System",
        "sidebar.theme_light": "Light",
        "sidebar.theme_dark": "Dark",
        "sidebar.quit": "Quit",
        "sidebar.favorites": "Favorites",
        "sidebar.add_folder": "Add folder",
        "sidebar.manage_folders": "Manage folders",
        "sidebar.update_index": "Update index",
        "sidebar.settings": "Preferences …",
        "sidebar.errors_button": "{anzahl} files without text",

        # Search area
        "search.placeholder": "What are you looking for?",
        "search.button": "Search",
        "history.title": "Recent searches",
        "history.clear": "Clear search history",
        "history.cleared": "Search history cleared",
        "filter.all_time": "All dates",
        "filter.7_days": "Last 7 days",
        "filter.this_month": "This month",
        "filter.this_year": "This year",
        "welcome.text": "Ready.\n\nEnter above what you are looking for.",
        "status.ready": "Ready",
        "cancel": "Cancel",

        # Status messages
        "status.autoreindex_started": "Change detected, index is being updated",
        "status.autostart_enabled": "Start with Mac enabled",
        "status.autostart_disabled": "Start with Mac disabled",
        "status.autostart_error": "Start with Mac could not be configured: {fehler}",
        "status.no_favorites": "No favorites saved",

        # Result card
        "card.similar": "Similar",
        "card.preview": "Preview",
        "card.finder": "In Finder",
        "card.open": "Open",
        "card.print": "Print",
        "print.status_sent": "Sent to printer: {name}",
        "print.status_error": "Could not print {name}: {fehler}",
        "similar.query_prefix": "Similar to: {name}",
        "similar.status_searching": "Searching for similar documents",
        "similar.status_no_vector": "No search data available for this file. It could probably not be read.",

        # Indexing
        "index.status_already_running": "Indexing is already running",
        "index.status_need_folder": "Add a folder first",
        "index.status_starting": "Indexing started. You can already search.",
        "index.status_cancelling": "Cancelling indexing",
        "index.status_done": "Index updated",
        "index.status_cancelled": "Indexing cancelled",
        "index.status_error": "Indexing failed: {fehler}",
        "index.notification_title": "Lockara",
        "index.notification_body": "Indexing has finished.",
        "index.progress_indexing": "Indexing {n} of {gesamt}: {name} – about {zeit} left",
        "index.progress_calculating": "{text} – about {zeit} left",
        "time.under_minute": "< 1 min",
        "time.minutes": "{minuten} min",
        "time.hours": "{stunden} h {minuten} min",
        "index.progress_vectors": "Preparing search ({batch} of {batches})",

        # Unreadable files
        "errors.dialog_title": "Files without searchable text",
        "errors.dialog_heading": "No text could be extracted from {anzahl} files",
        "errors.dialog_reason": "This is usually not an error. Most often these are pure image files —\na scanned photo or a graphic contains no text that could be searched.\n\nRarer causes: a damaged PDF, an incomplete download, or a folder for\nwhich macOS denies access.",
        "errors.retry_button": "Retry during the next indexing run",
        "errors.close_button": "Close",
        "errors.retry_status": "{anzahl} files are being read again now",

        # Search
        "search.status_searching": "Searching",
        "search.status_refining": "Checking results …",
        "search.status_error": "The search failed: {fehler}",
        "search.status_no_index": "No index available. Update the index first.",
        "search.status_no_results": "No results",
        "search.status_results_loaded": "{anzahl} results",
        "results.none_no_folder": "No folder has been added yet.\n\nChoose “Add folder” on the left to define what should be searched.",
        "results.none_filtered": "No results for “{anfrage}” with the current filters.\n\nThe file type you are looking for may be deselected above.",
        "results.none_never_indexed": "Nothing has been indexed yet.\n\nChoose “Update index” on the left to read in your folders.",
        "results.none_generic": "No results for “{anfrage}”.\n\nNo document in the monitored folders matches this query.\nIf the document is stored elsewhere, add its folder on the left.",

        # Folder management
        "folders.dialog_title": "Searched folders",
        "folders.heading": "Searched folders",
        "folders.empty": "No folder has been added yet.",
        "folders.remove_confirm_title": "Remove folder",
        "folders.remove_confirm_body": "Should this folder no longer be searched?\n\n{pfad}\n\nAlready indexed content remains until the next update.",
        "folders.remove_button": "Remove",
        "folders.add_button": "Add folder",
        "folders.close_button": "Close",
        "folders.picker_title": "Select folder",
        "folders.status_added": "Added: {ordner}",

        # Preferences
        "settings.window_title": "Preferences",
        "settings.tab_general": "General",
        "settings.tab_help": "Help",
        "settings.tab_scanner": "Scanner",
        "scan.description": "Scan inbox: choose the folder your scanner saves to. Every new scan is read automatically (with text recognition) and becomes searchable.",
        "scan.none": "No scan inbox set",
        "scan.picker_title": "Choose scan inbox",
        "scan.choose_button": "Choose folder …",
        "scan.off_button": "Turn off",
        "scan.status_set": "Scan inbox: {ordner}",
        "scan.status_off": "Scan inbox turned off. Existing scans stay searchable.",
        "scan.setup_hint": "Printer setup (e.g. Canon imageRUNNER): share the folder on your Mac (System Settings › General › Sharing › File Sharing), then on the printer add a \"File (SMB)\" destination under Scan and Send with computer name, share, user and password. File format: PDF.",
        "scan.notification_one": "New scan is searchable: {name}",
        "scan.notification_many": "{n} new scans are searchable",
        "settings.tab_backup": "Backup",
        "settings.tab_privacy": "Privacy",
        "settings.autostart_checkbox": "Start Lockara with the Mac",
        "settings.version_label": "Version {version}",
        "settings.check_updates_button": "Check for updates",
        "settings.auto_update_checkbox": "Check for new versions at startup",
        "settings.auto_update_hint": "Asks lockara.de (or GitHub as a fallback) once for the latest version number. Only the program version and operating system are transmitted, nothing from your files.",
        "settings.count_checkbox": "Count anonymously that Lockara is being used",
        "settings.count_hint": "Also sends a random number with the update check so that a computer is counted only once a day. No name, no files, no searches.",
        "count.title": "Help improve Lockara",
        "count.heading": "May Lockara count anonymously that it is being used?",
        "count.text": "Lockara is developed by one person in Bielefeld. To see whether the work is worth it, the app would send a random number with the update check – only so that your computer is counted once a day.\n\nNo name, no files, no searches. You can turn it off in the settings at any time.",
        "count.yes": "Yes, sure",
        "count.no": "No thanks",
        "settings.tab_license": "License",
        "license.valid_title": "Licensed",
        "license.valid_text": "Licensed to {name}\n{plaetze} seats, valid until {bis}",
        "license.grace_title": "License expired – please renew",
        "license.grace_text": "The license for {name} expired on {bis}. Lockara keeps working normally for {tage} days so there is time to renew.",
        "license.expired_title": "License expired",
        "license.expired_text": "The license for {name} expired on {bis}. Search keeps working; please load a renewed license file.",
        "license.invalid_title": "Invalid license file",
        "license.invalid_text": "This file is not a valid Lockara license or has been modified. Please use the file exactly as you received it.",
        "license.none_title": "No license loaded",
        "license.none_text": "If you have received a license file, load it here.",
        "license.load_button": "Load license file …",
        "license.file_type": "Lockara license",
        "license.offline_hint": "The license is checked on this computer only. No internet connection is used for this.",
        "license.status_expired": "License expired on {bis} – please renew (Settings › License)",
        "settings.language_label": "Language",

        # Backup
        "backup.description": "Saves the searched folders and favorites to a file –\nfor a backup or to set up another Mac.",
        "backup.export_button": "Save settings",
        "backup.import_button": "Restore settings",
        "backup.export_title": "Save settings",
        "backup.export_status": "Settings saved: {name}",
        "backup.export_error": "Saving failed: {fehler}",
        "backup.import_title": "Restore settings",
        "backup.import_filetype": "JSON file",
        "backup.import_status": "Restored: {ordner} folders, {favoriten} favorites. Update the index now.",
        "backup.import_error": "Restoring failed: {fehler}",

        # First run: search model
        "model.download_failed_details": "Message: {fehler}",
        "model.download_failed_close": "Later",
        "model.incomplete_status": "A component required for searching is missing",
        "model.incomplete_title": "Incomplete installation",
        "model.incomplete_heading": "A component is missing",
        "model.incomplete_body": "This build of Lockara is missing a component that should have been included when the application was packaged. This is not caused by your internet connection or your Mac, and trying again will produce the same result.\n\nPlease download the current version. If the error persists there, please report it together with the message below.",
        "model.incomplete_report": "Report problem",

        # Text recognition
        "help.ocr_heading": "Scanned documents",
        "help.ocr_available": "Text recognition active via {engine}. Scanned PDF files are searched as well.",
        "help.ocr_missing": "No text recognition is available on this Mac. Scanned PDF files are skipped, all other formats are searched normally.",

        # Feedback and missing permissions
        "help.feedback_heading": "Something not working?",
        "help.feedback_text": "Briefly describe what you expected and what happened instead. Version and system details are filled in automatically — no file names or contents are transmitted.",
        "help.feedback_button": "Write feedback",
        "help.feedback_failed": "The mail application could not be opened. Please write to {adresse} instead.",
        "feedback.bar_text": "How are you getting on with Lockara? A short note would help me a lot.",
        "feedback.bar_button": "Write feedback",
        "feedback.bar_later": "Not now",
        "permission.status": "{anzahl} folders without access permission",
        "permission.dialog_title": "Access denied",
        "permission.dialog_heading": "macOS does not permit access to {anzahl} folders",
        "permission.dialog_body": "These folders could not be read. macOS protects certain areas and normally asks for permission once.\n\nOpen System Settings › Privacy & Security › Full Disk Access and tick the box for Lockara. A click on “Update index” is then enough.",
        "permission.open_settings": "Open System Settings",

        # Help
        "help.guide_heading": "Introduction",
        "help.guide_text": "Shows the introduction again: search principle, features, handling of your data, and operation.",
        "help.guide_button": "Show introduction",
        "help.trouble_heading": "If nothing is found",
        "help.trouble_text": "Check in this order:\n\nIs the folder in question listed under “Manage folders”?\nHas indexing finished? The status is shown at the bottom of the main window.\nIs the file type possibly deselected in the filter bar?\n\nLockara reads PDF, Word, Excel, PowerPoint, text and Markdown files.",

        # Privacy
        "privacy.heading": "Your data stays on your Mac",
        "privacy.intro": "Searched folders often hold confidential documents – contracts, invoices,\ncopies of identification. So here is what happens to them in detail:",
        "privacy.section1_title": "No file leaves this Mac.",
        "privacy.section1_text": "Every file is read locally and searched locally. Nothing is transmitted to a server.",
        "privacy.section2_title": "Analysis is local as well.",
        "privacy.section2_text": "The model that interprets your queries runs entirely offline on this Mac. There is no connection through which content could leave.",
        "privacy.section3_title": "Searching needs no internet.",
        "privacy.section3_text": "The search model is part of the application and is never downloaded. Lockara does not connect to the internet to search – not even on first launch. The only connection: checking for new versions at startup, without any content, can be turned off under “General”.",
        "privacy.section4_title": "The index remains yours.",
        "privacy.section4_text": "It is an ordinary file in your user folder and can be inspected or deleted at any time.",
        "privacy.closing": "Lockara looks through your files for you – and nobody else does.",

        # Introduction (five steps)
        "guide.title": "Lockara",
        "guide.step_label": "{n} of {gesamt}",
        "guide.back": "Back",
        "guide.next": "Continue",
        "guide.skip": "Skip",
        "guide.finish": "Done",

        "guide.s1_heading": "Search by content, not by file name",
        "guide.s1_text": "The system's file search compares character strings. Lockara evaluates\nwhat a document is about. You describe the content; the file name is\nirrelevant.",
        "guide.s1_examples_title": "Examples",
        "guide.s1_ex1_query": "invoice car repair shop",
        "guide.s1_ex1_hit": "finds  scan_2024_11.pdf",
        "guide.s1_ex2_query": "cancelling my phone contract",
        "guide.s1_ex2_hit": "finds  letter_final_v3.docx",
        "guide.s1_ex3_query": "notes on the budget meeting",
        "guide.s1_ex3_hit": "finds  Meeting 14.03..md",
        "guide.s1_footer": "A conventional keyword search runs alongside, so exact terms, names and\nnumbers are found reliably as well.",

        "guide.s2_heading": "Features",
        "guide.s2_text": "An overview of what is available to you.",
        "guide.s2_g1_title": "Search",
        "guide.s2_g1_items": "Content-based search combined with keyword search\nSimilar documents for any result\nFilters by file type and time range\nHistory of recent queries\nHighlighted matches in the result list",
        "guide.s2_g2_title": "Supported formats",
        "guide.s2_g2_items": "PDF, Word, Excel, PowerPoint\nText and Markdown files\nScanned PDF files via text recognition",
        "guide.s2_g3_title": "Working with results",
        "guide.s2_g3_items": "Open with a double click\nPreview without launching the application\nReveal in Finder\nFavorites for recurring documents",
        "guide.s2_g4_title": "Index",
        "guide.s2_g4_items": "Any number of folders at once\nAutomatic updates when files change\nParallel processing, search stays available\nOverview of unreadable files",
        "guide.s2_g5_title": "Application",
        "guide.s2_g5_items": "Opens with Command-Shift-F from any application\nStarts with the Mac\nLight and dark appearance\nGerman and English\nBackup and restore of settings",

        "guide.s3_heading": "Your data stays on your Mac",
        "guide.s3_text": "Searched folders often hold confidential documents. So here is what\nhappens to them in detail:",
        "guide.s3_point1": "Every file is read locally. Nothing is transmitted to a server.",
        "guide.s3_point2": "Analysis is local as well. There is no connection through which content could leave.",
        "guide.s3_point3": "The index is an ordinary file in your user folder and can be deleted at any time.",
        "guide.s3_download_title": "No internet required",
        "guide.s3_download_text": "The search model is part of the application. Nothing is downloaded, and\nLockara needs no internet connection to search – not even on first\nlaunch.",

        "guide.s4_heading": "Folders to be searched",
        "guide.s4_text": "Start with a few folders. More can be added at any time.\nExtensive folders require a corresponding amount of time on first reading.",

        "guide.s5_heading": "Operation",
        "guide.s5_text": "Your folders will now be read once. Progress is shown in the main window;\nyou can already search while it runs.",
        "guide.s5_tips_title": "Three notes for daily use",
        "guide.s5_tip1": "Phrase full sentences. “Where was the contract with the long notice period?” yields better results than a single keyword.",
        "guide.s5_tip2": "Command-Shift-F opens Lockara from any application without interrupting your work.",
        "guide.s5_tip3": "New and changed files are picked up automatically. Manual updating is only required after adding a folder.",
        "guide.s5_footer": "You can find the introduction at any time under Preferences › Help.",

        # Folder selection (also used by the guide)
        "onboarding.title": "Set up Lockara",
        "onboarding.heading": "Welcome to Lockara",
        "onboarding.subtitle": "Select which folders should be searched.",
        "onboarding.documents": "Documents",
        "onboarding.downloads": "Downloads",
        "onboarding.desktop": "Desktop",
        "onboarding.add_folder_button": "Choose another folder …",
        "onboarding.picker_title": "Add folder",
        "onboarding.extra_prefix": "Additionally selected:\n",
        "onboarding.skip": "Skip",
        "onboarding.start": "Done",
        "onboarding.status_none_selected": "No folder selected. You can start at any time via “Add folder”.",
        "onboarding.status_skipped": "Setup skipped. Add a folder via “Add folder” when needed.",

        # Updates
        "index.rebuild_title": "Rebuilding the search index",
        "index.rebuild_body": "The search model changed with this version. The stored index no longer matches it and is being rebuilt now.\n\nYou can keep using Lockara in the meantime - until the rebuild has finished, search will not find everything yet.",
        "update.check_failed_title": "Update check not possible",
        "update.check_failed_body": "Could not check for updates.\n\nThis may be a missing internet connection, but it may equally be a problem on our side. Lockara itself continues to work normally either way.\n\nMessage: {fehler}",
        "update.up_to_date_title": "No new version",
        "update.up_to_date_body": "You are already using the current version {version}.",
        "update.available_title": "Update available",
        "update.available_heading": "Version {version} is available",
        "update.available_current": "Version {version} is currently installed.",
        "update.later_button": "Later",
        "update.download_button": "Download",
        # --- Person search (GDPR), dialoge/personensuche.py ---
        "sidebar.person_search": "Person search (GDPR)",
        "person.window_title": "Person search (GDPR)",
        "person.heading": "Which documents mention a person?",
        "person.intro": "For subject access requests (Art. 15 GDPR) and erasure requests (Art. 17). Lockara searches the existing index – scans included – for every common spelling. Nothing is deleted and nothing is stored.",
        "person.field_name": "Name *",
        "person.field_name_hint": "e.g. Sabine Wortmann or Wortmann, Sabine",
        "person.field_birth": "Date of birth",
        "person.field_birth_hint": "DD.MM.YYYY",
        "person.field_address": "Address",
        "person.field_address_hint": "Street and house number",
        "person.field_email": "Email",
        "person.field_phone": "Phone",
        "person.field_more": "Other identifiers",
        "person.field_more_hint": "File reference, customer or client number – one per line",
        "person.field_names": "Other names",
        "person.field_names_hint": "e.g. birth name, former name – separate with commas",
        "person.field_received": "Request received on",
        "person.error_eingang_unlesbar": "date not readable",
        "person.error_eingang_zukunft": "is in the future",
        "person.deadline": "Response due by {bis} – {tage} days left (extendable to {lang} if notified beforehand)",
        "person.deadline_today": "Response due today ({bis}) – extendable to {lang} if notified beforehand",
        "person.deadline_over": "Deadline passed on {bis} – extended only if notified in time (to {lang})",
        "person.third_chip": "Third-party data: {arten} – redact before disclosure",
        "person.third_email": "email",
        "person.third_telefon": "phone",
        "person.third_iban": "IBAN",
        "person.reviewer_prompt": "Who reviewed the matches? (shown in the report, may be left empty)",
        "person.search_button": "Search",
        "person.cancel_button": "Cancel",
        "person.close_button": "Close",
        "person.report_button": "Save report as PDF …",
        "person.open_button": "Open",
        "person.show_button": "Show",
        "person.searching": "Searching {n} of {gesamt} files …",
        "person.summary": "{gesamt} files found: {sicher} certain, {wahrscheinlich} likely, {pruefen} to check · {durchsucht} files searched",
        "person.no_results": "No matches in {durchsucht} searched files.",
        "person.unreadable_warning": "{anzahl} files contain no readable text and could not be searched – they are listed in the report.",
        "person.cancelled": "Cancelled – the result is incomplete.",
        "person.indexing_warning": "Indexing is still running. Files not yet read are missing from the result.",
        "person.no_index": "Nothing has been indexed yet. Add folders first and let them be read.",
        "person.error_name": "Please enter a name.",
        "person.error_birth": "The date of birth can't be read. Please enter it as DD.MM.YYYY.",
        "person.error_general": "The search failed: {fehler}",
        "person.report_saved": "Report saved: {pfad}",
        "person.report_failed": "The report could not be saved: {fehler}",
        "person.report_filename": "Person_search_{name}_{datum}.pdf",
        "person.locked_heading": "Person search is part of the licence",
        "person.locked_text": "With person search, law firms and companies answer subject access requests in minutes instead of days – with a report as proof for the file. It is included in the licence for law firms and companies.\n\nTry it free for 14 days: get a licence code instantly on lockara.de and paste it here.",
        "person.request_trial": "Get a trial licence now",
        "person.code_label": "Licence code",
        "person.code_hint": "Paste the licence code (starts with LOCKARA-) here",
        "person.activate": "Activate",
        "person.code_invalid": "This code is not valid. Please copy all of it – it starts with LOCKARA-.",
        "person.code_expired": "This code has expired (valid until {bis}).",
        "person.trial_expired": "Your trial licence expired on {bis}. To keep using it, write to kontakt@lockara.de.",
        "person.trial_active": "Trial licence for {name} · valid until {bis}",
        "person.mail_subject": "Trial licence for Lockara person search",
        "person.mail_body": "Hello,\n\nI would like to try Lockara's person search (GDPR).\n\nFirm / company: \nContact person: \nNumber of workstations: \n\nBest regards",
        "report.trial_suffix": "{name} (trial licence until {bis})",
        "license.trial_title": "Trial licence",
        "license.trial_text": "Trial licence for {name}, valid until {bis}. After that, person search is locked again; normal search stays free.",
        "license.trial_expired_title": "Trial licence expired",
        "license.trial_expired_text": "The trial licence for {name} expired on {bis}. For a licence: kontakt@lockara.de",
        "license.code_label": "Paste licence code",
        "license.code_button": "Activate code",
        "person.locked_settings": "Load licence …",
        "person.level_sicher": "Certain",
        "person.level_wahrscheinlich": "Likely",
        "person.level_pruefen": "To check",
        "person.level_sicher_explain": "Name together with another identifier of the person.",
        "person.level_wahrscheinlich_explain": "Full name, or a unique identifier (e.g. address, email, file reference) without the name.",
        "person.level_pruefen_explain": "Only the surname or only the date of birth – may be someone else.",
        "person.trait_name_voll": "Name",
        "person.trait_name_teil": "Surname",
        "person.trait_geburtsdatum": "Date of birth",
        "person.trait_anschrift": "Address",
        "person.trait_email": "Email",
        "person.trait_telefon": "Phone",
        "person.trait_weitere": "Other identifier",
        "person.trait_iban": "IBAN",
        "person.lead": "For subject access (Art. 15) and erasure requests (Art. 17). Searches the index – scans included – in every spelling. Nothing is deleted or stored.",
        "person.required": "Required",
        "person.trial_badge": "Trial licence · {tage} days left",
        "person.trial_badge_last": "Trial licence · last day",
        "person.empty_title": "No search yet",
        "person.empty_text": "The name is enough. Every further identifier makes the matches more certain.",
        "person.running_title": "Searching",
        "person.results_title": "Result",
        "person.files_searched": "{anzahl} files searched",
        "person.no_results_title": "No matches",
        "person.no_results_text": "The person does not appear in {durchsucht} searched files. You can still save this as a report for the file.",
        "person.no_index_title": "Nothing indexed yet",
        "person.error_title": "The search failed",
        "person.more_rows": "{anzahl} more files are listed in the report.",
        "person.locked_try_title": "Try it free for 14 days",
        "person.locked_try_text": "Fill in a short form on lockara.de – the licence code appears instantly. Then paste it below.",
        "report.title": "Search for personal data",
        "report.created": "Created",
        "report.searched_for": "Searched for",
        "report.details": "Details",
        "report.folders": "Folders searched",
        "report.files": "Files searched",
        "report.index_date": "Index as of",
        "report.program": "Program",
        "report.licensee": "Licensee",
        "report.summary": "Result: {gesamt} files – {sicher} certain, {wahrscheinlich} likely, {pruefen} to check",
        "report.no_results": "No match for this person was found in the searched files.",
        "report.cancelled": "The search was cancelled. This result is incomplete.",
        "report.unreadable_title": "Files that could not be searched",
        "report.unreadable_text": "These files are in the searched folders but contain no readable text (e.g. images, protected or damaged files). They must be checked by hand.",
        "report.note_title": "Note",
        "report.note_text": "Only the files in Lockara's search index as of the stated date were searched, i.e. the files in the folders listed above. Saved emails (.eml, .msg) are included, but not mailboxes themselves, the content of email attachments, specialist applications, databases or paper files. The given identifiers are found in common spellings; typos or very different spellings may be missed. This report is an aid, not a legal assessment. Whether and which data must be disclosed or erased is decided by the controller – retention obligations apply.",
        "report.page": "Page {n}",
        "report.more_spots": "+ {n} more matches",
        "report.date_format": "%Y-%m-%d, %H:%M",
        "report.traits": "Found:",
        "report.other_name": "Also searched for",
        "report.received": "Request received on",
        "report.deadline": "Response due by",
        "report.deadline_extended": "If extended, by",
        "report.reviewer": "Reviewed by",
        "report.decisions": "Review: {bestaetigt} confirmed, {kein_bezug} not related, {zurueckgehalten} withheld, {offen} open",
        "report.decision": "Decision:",
        "report.third_party": "Contains third-party data ({arten}) – check and redact if necessary before disclosure (Art. 15(4) GDPR).",
        "report.third_email": "{n} other email address(es)",
        "report.third_telefon": "{n} phone number(s)",
        "report.third_iban": "{n} IBAN",
        "report.day_format": "%d/%m/%Y",
        "person.decision_offen": "open",
        "person.decision_bestaetigt": "belongs to request",
        "person.decision_kein_bezug": "not related",
        "person.decision_zurueckgehalten": "withheld",
    },
}
