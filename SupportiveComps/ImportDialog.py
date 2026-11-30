"""Import mode chooser: manual clipboard queue (default) or auto spiral."""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from Basics.Graphics import setMyStyle, myStyleSheet
from Basics.Language import getLangVar
from CustomQidgets.SimpleButton import SimpleButton


class ImportDialog(QDialog):
    def __init__(self, package_count, parent=None):
        super().__init__(parent)
        self.setWindowTitle(getLangVar('import_title'))
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setModal(True)
        self.setFixedWidth(390)
        setMyStyle(self)
        self.mode = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title = QLabel(getLangVar('import_title'))
        font = QFont(title.font())
        font.setBold(True)
        font.setPointSize(13)
        title.setFont(font)
        layout.addWidget(title)

        info = QLabel(getLangVar('import_count').format(n=package_count))
        info.setWordWrap(True)
        layout.addWidget(info)

        style = myStyleSheet()
        self.manual_btn = SimpleButton(
            getLangVar('import_manual'), self._choose_manual, None,
            style.get('BTN_OK_BG'), style.get('BTN_OK_HOVER_BG'), style.get('BTN_OK_PRESSED')
        )
        self.auto_btn = SimpleButton(
            getLangVar('import_auto'), self._choose_auto, None,
            "#3498DB", "#2980B9", "#1F618D"
        )
        self.cancel_btn = SimpleButton(
            getLangVar('cancel'), self.reject, None,
            style.get('BTN_CANCEL_BG'), style.get('BTN_CANCEL_HOVER_BG'), style.get('BTN_CANCEL_PRESSED')
        )
        self.manual_btn.setDefault(True)
        layout.addWidget(self.manual_btn)
        layout.addWidget(self.auto_btn)
        layout.addWidget(self.cancel_btn)

    def _choose_manual(self):
        self.mode = 'manual'
        self.accept()

    def _choose_auto(self):
        self.mode = 'auto'
        self.accept()
