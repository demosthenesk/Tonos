"""Εκκίνηση της εφαρμογής."""
import argparse
import signal
import sys

from tonos import APP_ID, APP_NAME, VERSION


def main(argv=None):
    p = argparse.ArgumentParser(prog=APP_ID, description=f"{APP_NAME} {VERSION}: acoustic frequencies 0.1-22000 Hz")
    p.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    p.add_argument("--null-audio", action="store_true", help="use a silent virtual output (for testing)")
    p.add_argument("--self-test", action="store_true",
                   help="open the window, play for a moment on the silent virtual output and exit")
    p.add_argument("--report", metavar="FOLDER", help="with --self-test: also write a report, pictures and a WAV here")
    args = p.parse_args(sys.argv[1:] if argv is None else argv)

    from tonos.qt import QApplication, QTimer, before_app
    from tonos import i18n
    from tonos.controller import Controller, Settings, can_save, old_settings, portable_dir
    from tonos.ui.main_window import MainWindow
    from tonos.ui.pages import Welcome, not_saved_text, offer_import, tell
    from tonos.ui.style import load_fonts, stylesheet

    if sys.platform == "win32":
        # Δικό του εικονίδιο στη γραμμή εργασιών και όχι της Python.
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    before_app()
    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(VERSION)
    app.setDesktopFileName(APP_ID)
    app.setStyle("Fusion")
    load_fonts()

    settings = Settings()
    old = None if args.self_test else old_settings()
    if old and can_save(settings.path.parent):
        i18n.set_language(old.get("language") or i18n.system_language())
        app.setStyleSheet(stylesheet(old.get("theme", "dark")))
        if not offer_import(settings, old):
            return 0
    ctl = Controller(settings, null_audio=args.null_audio or args.self_test)
    app.aboutToQuit.connect(ctl.shutdown)
    win = MainWindow(ctl)
    win.show()

    # Ο Qt βρόχος δεν αφήνει την Python να δει το Ctrl+C· ένας αραιός χρονιστής αρκεί.
    # Το exit κλείνει και όποιο μήνυμα είναι ανοιχτό, χωρίς να ρωτήσει. Το aboutToQuit σβήνει ομαλά τον ήχο.
    signal.signal(signal.SIGINT, lambda *_: app.exit(0))
    signal.signal(signal.SIGTERM, lambda *_: app.exit(0))
    keepalive = QTimer()
    keepalive.timeout.connect(lambda: None)
    keepalive.start(500)

    if args.self_test:
        result = {}

        def check():
            result["ok"] = ctl.state == "playing" and ctl.synth.played > 0 and ctl.synth.level > 0
            if args.report:
                from tonos.check import run
                try:
                    result["ok"] = run(win, ctl, args.report) and result["ok"]
                except Exception:
                    result["ok"] = False
                    import traceback
                    traceback.print_exc()
            win.close()
        ctl.play()
        QTimer.singleShot(2500, check)
        app.exec()
        print("self-test:", "ok" if result.get("ok") else "FAILED")
        return 0 if result.get("ok") else 1

    def first_messages():
        """Μέσα από τον βρόχο της Qt: αν το πρόγραμμα κλείσει όσο φαίνεται ένα μήνυμα, τερματίζει κανονικά."""
        if portable_dir() and not can_save(settings.path.parent):
            tell(win, not_saved_text())
        if win.isVisible() and not ctl.settings.get("welcome_done"):
            if Welcome(win).exec():
                ctl.settings.set("welcome_done", True)
        if not win.isVisible():
            app.quit()
    QTimer.singleShot(0, first_messages)
    return app.exec()
