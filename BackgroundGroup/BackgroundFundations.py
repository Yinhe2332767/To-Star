"""Generic storage parameter housing for Background. Inherites BackgroundGraphics to make life easier"""
from Basics.MathHelper import *
from SupportiveComps.SecondCheck import *
from BackgroundGroup.BackgroundGraphics import *
from CustomQidgets.CustomHintLabel import HintLabel

class BackgroundFundations(BackgroundGraphics): 
    def __init__(self, lang, atls, title): 
        super().__init__(title)
        self.title2Star = {}
        self.lang = lang
        self.atls = atls
        self.lastMouse = QPointF(0,0)
        self.lastLastMouse = QPointF(0,0)
        self.noty = HintLabel(self.view)

    def eventPosInView(self, event):
        """Window/Background coords -> QGraphicsView viewport coords."""
        return self.view.viewport().mapFrom(self, event.position().toPoint())

    def updateLastMouse(self, event): 
        self.lastLastMouse = QPoint(int(self.lastMouse.x()), int(self.lastMouse.y()))
        self.lastMouse = self.eventPosInView(event)

    def lastMouseScene(self) -> QPointF: 
        return self.svs(self.lastMouse)

    def svs(self, pt): 
        """self.view.mapToScene(pt)"""
        return self.view.mapToScene(pt)