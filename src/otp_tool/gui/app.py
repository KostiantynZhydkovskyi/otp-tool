"""Application bootstrap."""

from __future__ import annotations

import logging

from PySide6.QtWidgets import QApplication

from otp_tool.gui.main_window import MainWindow


def main() -> int:
    """Create and run the Qt application."""
    logging.basicConfig(level=logging.INFO)

    app = QApplication([])
    QApplication.setApplicationName("otp-tool")
    QApplication.setOrganizationName("otp-tool")

    window = MainWindow()
    window.show()
    return app.exec()
