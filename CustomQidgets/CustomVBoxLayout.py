from PySide6.QtWidgets import QVBoxLayout

class CustomVBoxLayout(QVBoxLayout): 
    def __init__(self, parent):
        super().__init__(parent)
        