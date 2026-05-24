"""Main window scaffold for the otp-tool GUI."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from PySide6.QtCore import QTimer
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QMessageBox
from PySide6.QtWidgets import QProgressBar
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget

from otp_tool.core.errors import DuplicateAccountError
from otp_tool.core.errors import StorageError
from otp_tool.core.models import Account
from otp_tool.core.storage import load_accounts
from otp_tool.core.storage import save_accounts
from otp_tool.core.totp import PERIOD_SECONDS
from otp_tool.core.totp import current_code
from otp_tool.core.totp import seconds_remaining
from otp_tool.gui.add_dialog import AddAccountDialog

logger = logging.getLogger(__name__)
THIN_SPACE = "\u2009"


class ClickableCodeLabel(QLabel):
    """QLabel variant that emits a clicked signal on mouse press."""

    clicked = Signal()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self.clicked.emit()
        super().mousePressEvent(event)


@dataclass(slots=True)
class _AccountRow:
    account: Account
    code_label: ClickableCodeLabel
    countdown: QProgressBar


class MainWindow(QMainWindow):
    """Single-window shell for the otp-tool application."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("otp-tool")
        self.setMinimumSize(360, 480)

        self._accounts: list[Account] = self._load_accounts()
        self._rows: list[_AccountRow] = []

        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)

        self._placeholder_label = QLabel("No accounts yet. Click + to add one.", self)
        layout.addWidget(self._placeholder_label)

        self._rows_widget = QWidget(self)
        self._rows_layout = QVBoxLayout(self._rows_widget)
        layout.addWidget(self._rows_widget)

        self._add_button = QPushButton("Add", self)
        self._add_button.clicked.connect(self._on_add_clicked)
        layout.addWidget(self._add_button)

        self.setCentralWidget(central_widget)

        self._build_account_rows()

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

        self._on_tick()

    def _load_accounts(self) -> list[Account]:
        try:
            return load_accounts()
        except StorageError:
            logger.exception("Failed to load accounts from storage")
            return []

    def _build_account_rows(self) -> None:
        while self._rows_layout.count():
            item = self._rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self._rows.clear()

        for account in self._accounts:
            row_widget = QWidget(self)
            row_layout = QVBoxLayout(row_widget)

            name_label = QLabel(self._account_display_name(account), row_widget)
            row_layout.addWidget(name_label)

            code_row_layout = QHBoxLayout()

            code_label = ClickableCodeLabel(row_widget)
            code_label.setText(self._format_code("000000"))
            code_row_layout.addWidget(code_label)

            remove_button = QPushButton("×", row_widget)
            remove_button.setFixedWidth(28)
            remove_button.clicked.connect(
                lambda _checked=False, current_account=account: self._on_remove_clicked(
                    current_account
                )
            )
            code_row_layout.addWidget(remove_button)

            row_layout.addLayout(code_row_layout)

            countdown = QProgressBar(row_widget)
            countdown.setRange(0, PERIOD_SECONDS)
            countdown.setValue(PERIOD_SECONDS)
            row_layout.addWidget(countdown)

            row = _AccountRow(
                account=account,
                code_label=code_label,
                countdown=countdown,
            )
            code_label.clicked.connect(
                lambda current_row=row: self._copy_code(current_row)
            )

            self._rows.append(row)
            self._rows_layout.addWidget(row_widget)

        has_accounts = bool(self._rows)
        self._rows_widget.setVisible(has_accounts)
        self._placeholder_label.setVisible(not has_accounts)

    def _account_display_name(self, account: Account) -> str:
        if account.issuer:
            return f"{account.issuer} — {account.name}"
        return account.name

    def _on_tick(self) -> None:
        if not self._rows:
            return

        now = int(time.time())
        remaining = seconds_remaining(now=now)

        for row in self._rows:
            code = current_code(row.account.secret, now=now)
            row.code_label.setText(self._format_code(code))
            row.code_label.setProperty("raw_code", code)
            row.countdown.setValue(remaining)

    def _copy_code(self, row: _AccountRow) -> None:
        raw_code = str(row.code_label.property("raw_code") or "")
        if not raw_code:
            return

        QApplication.clipboard().setText(raw_code)
        self.statusBar().showMessage("Copied", 1000)

    def _format_code(self, code: str) -> str:
        return f"{code[:3]}{THIN_SPACE}{code[3:]}"

    def _on_add_clicked(self) -> None:
        dialog = AddAccountDialog(self)
        if not dialog.exec():
            return

        account = dialog.result_account
        if account is None:
            return

        try:
            self._assert_not_duplicate(account)
        except DuplicateAccountError:
            QMessageBox.warning(
                self,
                "Duplicate account",
                "An account with the same issuer and name already exists.",
            )
            return

        next_accounts = [*self._accounts, account]
        if not self._save_accounts_or_warn(next_accounts):
            return

        self._accounts = next_accounts
        self._build_account_rows()
        self._on_tick()

    def _on_remove_clicked(self, account: Account) -> None:
        label = self._account_display_name(account)
        answer = QMessageBox.question(
            self,
            "Remove account",
            f"Remove '{label}'?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        next_accounts = [existing for existing in self._accounts if existing != account]
        if len(next_accounts) == len(self._accounts):
            return

        if not self._save_accounts_or_warn(next_accounts):
            return

        self._accounts = next_accounts
        self._build_account_rows()
        self._on_tick()

    def _save_accounts_or_warn(self, accounts: list[Account]) -> bool:
        try:
            save_accounts(accounts)
        except StorageError:
            QMessageBox.critical(
                self,
                "Save failed",
                "Could not save accounts. Check `~/.config/otp-tool/`.",
            )
            return False
        return True

    def _assert_not_duplicate(self, incoming: Account) -> None:
        incoming_key = (incoming.issuer or "", incoming.name)
        for existing in self._accounts:
            existing_key = (existing.issuer or "", existing.name)
            if existing_key == incoming_key:
                msg = "Duplicate account"
                raise DuplicateAccountError(msg)
