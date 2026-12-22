"""Historique détaillé avec accès au comparateur."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from ui.common import make_table, append_row


class HistoryPage(QWidget):
    result_selected = Signal(int)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        actions = QHBoxLayout()
        self.export_button = QPushButton("Exporter JSON")
        self.clear_button = QPushButton("Effacer les résultats")
        actions.addWidget(self.export_button)
        actions.addWidget(self.clear_button)
        layout.addLayout(actions)
        self.table = make_table([
            "Campagne", "N°", "Modèle A", "Modèle B", "Question",
            "Note A", "Note B", "A tok/s", "B tok/s", "Durées A/B",
        ])
        self.table.setColumnWidth(2, 230)
        self.table.setColumnWidth(3, 230)
        self.table.setColumnWidth(4, 350)
        self.table.itemDoubleClicked.connect(
            lambda item: self.result_selected.emit(item.row())
        )
        layout.addWidget(self.table, 1)
        layout.addWidget(QLabel("Double-cliquez sur une ligne pour comparer les réponses."))

    def update_results(self, results):
        self.table.setRowCount(0)
        for result in results:
            model_a = result["a"]
            model_b = result["b"]
            answer_a = result["answers"][model_a]
            answer_b = result["answers"][model_b]
            append_row(self.table, [
                result["campaign"], result["number"], model_a, model_b,
                result["question"],
                result["assessments"][model_a]["score"],
                result["assessments"][model_b]["score"],
                answer_a["speed"], answer_b["speed"],
                f"{answer_a['seconds']} / {answer_b['seconds']}",
            ])
