from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout
from Basics.Graphics import *

# Code from https://www.pythonguis.com/tutorials/pyside6-dialogs/
class SecondCheckBox(QDialog):
    def __init__(self, info='', parent=None, ok_func=None, cancel_func=None, full_info=False):
        """Simple custom secondcheck box. Will pop a second check window saying 'Are you sure about '+info+'?' 
        
        If full_info is set True, will print only info. Will call ok_func() when selecting ok and cancel_func() when selecting cancel."""
        super().__init__(parent)

        setMyStyle(self)

        QBtn = (
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel #type:ignore
        )

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.parseOk)
        self.buttonBox.rejected.connect(self.parseCancel)

        layout = QVBoxLayout()
        if full_info: 
            message = QLabel(info)
        else: 
            message = QLabel(getLangVar('are_you_sure_about')+info+'?')

        layout.addWidget(message)
        layout.addWidget(self.buttonBox)
        self.setLayout(layout)
        self.ok_func = ok_func
        self.cancel_func = cancel_func
        self.exec()

    def parseOk(self): 
        if self.ok_func: 
            self.ok_func() 
        self.accept()

    def parseCancel(self): 
        if self.cancel_func: 
            self.cancel_func() 
        self.reject()