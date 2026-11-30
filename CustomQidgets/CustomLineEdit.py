from PySide6.QtWidgets import QLineEdit
from PySide6.QtGui import QIntValidator

class CustomLineEdit(QLineEdit): 
    """Customized Line edit object with clear button and optional link to enter function. If move_away_fc is None, will link move_away to enter_fc."""
    
    def __init__(self, placeholder_text='', text_changed_fc=None, enter_fc=None, move_away_fc=None, input_rejected_fc=None, intOnly=False): 
        """Quick inputMask ref: '999999' for <= 6 digits of number, 'AAA' for <= 3 letters, 'aa' for <= 2 letters or numbers """
        super().__init__()
        self.setDragEnabled(True)
        self.setClearButtonEnabled(True)
        self.setPlaceholderText(placeholder_text)
        if intOnly: 
            self.setValidator(QIntValidator())
        if text_changed_fc: 
            self.textChanged.connect(text_changed_fc)
        if enter_fc: 
            if not move_away_fc: 
                self.editingFinished.connect(enter_fc)
            else: 
                self.returnPressed.connect(enter_fc)
        if move_away_fc: 
            self.editingFinished.connect(move_away_fc)
        if input_rejected_fc: 
            self.inputRejected.connect(input_rejected_fc)

    def getText(self): 
        return self.displayText()
    
    def setTextChangedFc(self, text_changed_fc): 
        self.textChanged.connect(text_changed_fc)

    def setEnterFc(self, enter_fc): 
        self.returnPressed.connect(enter_fc)

    def setMoveAwayFc(self, move_away_fc): 
        self.editingFinished.connect(move_away_fc)

    def setInputRejectedFc(self, input_rejected_fc): 
        self.inputRejected.connect(input_rejected_fc)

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