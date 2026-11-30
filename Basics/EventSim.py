"""Fake QEvent to buffer event info"""
from PySide6.QtCore import QPoint, QPointF
from PySide6.QtGui import QKeyEvent, QMouseEvent

class EventSim(): 
    def __init__(self, pos, btn, mod) -> None:
        self.posi = pos
        self.btn = btn
        self.mod = mod

    def position(self): 
        return QPointF(self.posi.x(), self.posi.y())
    
    def pos(self): 
        return QPoint(int(self.posi.x()), int(self.posi.y()))

    def button(self): 
        return self.btn
    
    def modifiers(self): 
        return self.mod

class dummyKeyEvent(QKeyEvent): 
    def __init__(self) -> None:
        pass

class dummyMouseEvent(QMouseEvent): 
    def __init__(self) -> None: 
        pass