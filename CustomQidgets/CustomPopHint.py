from PySide6.QtWidgets import QLabel

class PopHint(QLabel): 
    def __init__(self, text='', scene=None): 
        super().__init__()

        