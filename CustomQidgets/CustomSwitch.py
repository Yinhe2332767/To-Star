from PySide6.QtWidgets import QCheckBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QColor

# ====================== 超级好点击版开关 ======================
class CustomSwitch(QCheckBox):
    def __init__(self, toggledFc=None):
        super().__init__()
        self.setCheckable(True)
        self.setFixedSize(50, 24)
        self.setMouseTracking(True)
        if toggledFc:
            self.toggled.connect(toggledFc)
        self.undoable = True

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing) #type:ignore
        if self.isChecked():
            painter.setBrush(QColor("#6F6F6F"))
        else:
            painter.setBrush(QColor("#3C3C3C"))
        painter.setPen(Qt.NoPen) #type:ignore
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)
        painter.setBrush(QColor("#D8D8D8") if self.isChecked() else QColor("#8A8A8A"))
        if self.isChecked():
            painter.drawEllipse(26, 2, 20, 20)
        else:
            painter.drawEllipse(2, 2, 20, 20)
        painter.end()

    def setToggleFc(self,toggleFc): 
        self.toggled.connect(toggleFc)

    def undo(self): 
        if self.undoable: self.toggle()

    def redo(self): 
        self.undo()

    def enableUndo(self): 
        self.undoable = True

    def disableUndo(self): 
        self.undoable = False

    def clearUndo(self): 
        self.undoable = False