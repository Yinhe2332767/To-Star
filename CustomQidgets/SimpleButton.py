from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import QSize
from Basics.MathHelper import *

class SimpleButton(QPushButton): 
    """Makes a simple button that executes a function when hit"""
    def __init__(self, text=None, fc=None, size=[20,20], color="#2ECC71", hover_color="#27ae60", press_color="#388f62", disabled_color="#555555"): 
        """fc called with fc()"""
        super().__init__(text)
        if size: self.setIconSize(QSize(size[0],size[1]))
        if fc: 
            self.func = fc
        else: 
            self.func = rtnTrue
        self.clicked.connect(self.func)
        self.funcStor = None
        self.colors = [color, hover_color, press_color, disabled_color]
        self.setColors(color, hover_color, press_color)

    def setColors(self, base, hover, press): 
        # The whole app uses the same calm grayscale button treatment.
        base, hover, press = "#3C3C3C", "#4A4A4A", "#2F2F2F"
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {base};
                color: #D8D8D8;
            }}
            QPushButton:hover {{
                background-color: {hover};
                color: #F0F0F0;
            }}
            QPushButton:pressed {{
                background-color: {press};
                color: #D8D8D8;
            }}""")
    
    def changeFc(self, newFunc): 
        self.func = newFunc
        self.clicked.connect(self.func)

    def enable(self): 
        if self.funcStor: self.func = self.funcStor
        self.setColors(self.colors[0],self.colors[1],self.colors[2])

    def disable(self): 
        self.funcStor = self.func
        self.func = rtnTrue
        self.setColors(self.colors[3],self.colors[3],self.colors[3])
