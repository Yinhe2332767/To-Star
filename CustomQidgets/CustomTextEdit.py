from PySide6.QtWidgets import QTextEdit

class CustomTextEdit(QTextEdit): 
    def __init__(self, placeholder_text='', text_changed_fc=None, minHeight=0): 
        super().__init__()
        self.setPlaceholderText(placeholder_text)
        self.textChangeFc = text_changed_fc
        self.textChanged.connect(self.textchanged_fc_wrapper)
        if minHeight > 0:
            self.setMinimumHeight(minHeight)
        self.undoable = True

    def getText(self): 
        return self.toPlainText()
    
    def textchanged_fc_wrapper(self): 
        if not self.textChangeFc: return
        self.textChangeFc(self.getText()) #type:ignore

    def setTextChangedFc(self, text_changed_fc): 
        self.textChangeFc = text_changed_fc

    def undo(self): 
        """Overridding undo pipeline. Use forceUndo instead"""
        return 

    def redo(self): 
        """Overridding redo pipeline. Use forceRedo instead"""
        return 
    
    def forceUndo(self): 
        super().undo() 

    def forceRedo(self): 
        super().redo()