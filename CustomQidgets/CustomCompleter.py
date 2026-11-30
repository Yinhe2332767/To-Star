from PySide6.QtWidgets import QCompleter
from PySide6.QtCore import QStringListModel, Qt

class CustomCompleter(QCompleter):

    def __init__(self, parent, caseSensitive=Qt.CaseInsensitive, filterMode=Qt.MatchContains, candidates=[]): #type: ignore
        self.completer_model = QStringListModel() 
        super().__init__(self.completer_model, parent)
        self.setCaseSensitivity(caseSensitive)# type: ignore
        self.setFilterMode(filterMode)# type: ignore
        self.completer_model.setStringList(candidates)
        popup = self.popup()
        popup.setStyleSheet("""
            QListView {
                background-color: #2B2B2B;
                color: #D8D8D8;
                border: 1px solid #4A4A4A;
                outline: none;
                padding: 4px;
            }
            QListView::item {
                color: #D8D8D8;
                padding: 5px 8px;
                background: transparent;
            }
            QListView::item:hover, QListView::item:selected {
                background-color: #4A4A4A;
                color: #FFFFFF;
                text-decoration: underline;
            }
            QScrollBar:vertical, QScrollBar:horizontal {
                background: #1F1F1F;
                width: 10px;
                height: 10px;
            }
            QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
                background: #B8B8B8;
                border-radius: 4px;
            }
        """)

    def updateCandidates(self, newCands): 
        self.completer_model.setStringList(newCands)