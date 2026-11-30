from PySide6.QtWidgets import (
    QMenu
)
from PySide6.QtGui import QAction
from PySide6.QtCore import QPoint
from Basics.Graphics import *

class RCMenu(QMenu):
    def __init__(self, actFcPairs = {}, splitBefore = [], judgeFc = {}):
        """RCMenu that auto-registers all actions in actFcPairs to their functions as actFcPairs[actFcPairs.keys()[i]] (expecting {translated_str:fc})
        Will inject split line before strings specified in splitBefore
        If any judgeFc is specified (e.g. {'act1':isAct1Avaliable}), will connect them and the action will be disabled when judgeFc returns False, vise versa
        Those having no judgeFc will always be on.
        """
        super().__init__()
        setMyStyle(self)
        # actFcPairs = {} # debug use
        self.ks = actFcPairs.keys()
        self.judgeFc = judgeFc
        spl = []
        for itm in splitBefore: spl.append(getLangVar(itm))
        for k in self.ks: 
            if k in spl: self.addSeparator()
            self.addAction(QAction(k, self))
            try: judgeFc[k]
            except: self.judgeFc.update({k:rtnTrue})
        for act in self.actions(): 
            txt = act.text()
            if not txt or txt == '': continue
            if actFcPairs[txt] is not None:
                act.triggered.connect(actFcPairs[txt])

    # ========== 菜单禁用/亮起逻辑 ==========
    def update_action_states(self):
        for act in self.actions(): 
            txt = act.text()
            if txt == '': continue
            act.setEnabled(self.judgeFc[txt]())

    # ========== 外部调用：弹出菜单 ==========
    def popup_at(self, x, y): # type:ignore
        """在指定位置弹出菜单"""
        self.popup(QPoint(int(x),int(y)))
        self.update_action_states()
