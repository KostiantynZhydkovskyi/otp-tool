"""Dialog for collecting account input from the user."""

from __future__ import annotations

from PySide6.QtWidgets import QDialog
from PySide6.QtWidgets import QDialogButtonBox
from PySide6.QtWidgets import QFormLayout
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QMessageBox

from otp_tool.core.errors import OtpToolError
from otp_tool.core.models import Account


class AddAccountDialog(QDialog):
    """Collect and validate account input."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setWindowTitle("Add account")
        self.result_account: Account | None = None

        layout = QFormLayout(self)

        self._name_input = QLineEdit(self)
        layout.addRow("Name", self._name_input)

        self._secret_input = QLineEdit(self)
        self._secret_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Secret", self._secret_input)

        self._issuer_input = QLineEdit(self)
        layout.addRow("Issuer", self._issuer_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _on_accept(self) -> None:
        try:
            self.result_account = Account.from_user_input(
                name=self._name_input.text(),
                secret=self._secret_input.text(),
                issuer=self._issuer_input.text() or None,
            )
        except OtpToolError as exc:
            QMessageBox.warning(self, "Invalid account", str(exc))
            return

        self.accept()
