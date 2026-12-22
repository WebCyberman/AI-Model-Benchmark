"""Tableau de bord interactif : classement, mesures et dernières campagnes."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QHeaderView,
    QComboBox, QSplitter, QSizePolicy,
)
from ui.common import make_table, append_row
from ui.speed_chart import SpeedChart


class DashboardPage(QWidget):
    result_selected = Signal(int)

    def __init__(self):
        super().__init__()
        self.recent_indices = []
        self.model_statistics = {}

        layout = QVBoxLayout(self)
        heading = QLabel("Tableau de bord")
        heading.setObjectName("heading")
        layout.addWidget(heading)

        cards = QHBoxLayout()
        self.metrics = []
        for title in (
            "Modèles testés", "Réponses évaluées", "Note moyenne IA", "Vitesse moyenne"
        ):
            frame = QFrame()
            frame.setObjectName("card")
            column = QVBoxLayout(frame)
            column.addWidget(QLabel(title))
            value = QLabel("—")
            value.setObjectName("big")
            column.addWidget(value)
            cards.addWidget(frame)
            self.metrics.append(value)
        layout.addLayout(cards)

        # Panneaux réglables : aucune hauteur arbitraire imposée au classement.
        self.upper_splitter = QSplitter()
        ranking_frame = QFrame()
        ranking_frame.setObjectName("card")
        ranking_layout = QVBoxLayout(ranking_frame)
        ranking_layout.addWidget(QLabel("Classement des modèles (notes IA)"))
        self.ranking = make_table([
            "Modèle", "Note /10", "tok/s", "Notes", "Chargement (s)"
        ])
        self.ranking.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.ranking.setColumnWidth(1, 95)
        self.ranking.setColumnWidth(2, 85)
        self.ranking.setColumnWidth(3, 85)
        self.ranking.setColumnWidth(4, 125)
        ranking_layout.addWidget(self.ranking)
        self.upper_splitter.addWidget(ranking_frame)

        analysis_frame = QFrame()
        analysis_frame.setObjectName("card")
        analysis_layout = QVBoxLayout(analysis_frame)
        selector_row = QHBoxLayout()
        selector_row.addWidget(QLabel("Analyse graphique"))
        self.measure_selector = QComboBox()
        self.measure_selector.addItem("Vitesse de génération", "speed")
        self.measure_selector.addItem("Temps de chargement", "load")
        self.measure_selector.addItem("Notes moyennes IA", "score")
        selector_row.addWidget(self.measure_selector, 1)
        analysis_layout.addLayout(selector_row)
        self.measure_description = QLabel("")
        self.measure_description.setWordWrap(True)
        analysis_layout.addWidget(self.measure_description)
        self.chart = SpeedChart()
        analysis_layout.addWidget(self.chart, 1)
        self.upper_splitter.addWidget(analysis_frame)
        self.upper_splitter.setChildrenCollapsible(False)
        self.upper_splitter.setSizes([620, 420])
        layout.addWidget(self.upper_splitter, 3)
        self.measure_selector.currentIndexChanged.connect(self.update_chart)

        recent_frame = QFrame()
        recent_frame.setObjectName("card")
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.addWidget(QLabel("Derniers résultats : double-cliquez pour comparer"))
        self.recent = make_table([
            "Campagne", "Question", "Modèle A", "Modèle B", "Note A", "Note B"
        ])
        self.recent.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.recent.setColumnWidth(2, 180)
        self.recent.setColumnWidth(3, 180)
        self.recent.itemDoubleClicked.connect(self.open_recent)
        recent_layout.addWidget(self.recent)
        layout.addWidget(recent_frame, 2)
        layout.addWidget(QLabel(
            "Les notes IA sont subjectives. La vérification objective n'est pas encore intégrée."
        ))

    def open_recent(self, item):
        row = item.row()
        if 0 <= row < len(self.recent_indices):
            self.result_selected.emit(self.recent_indices[row])

    def update_chart(self, _index=None):
        metric = self.measure_selector.currentData()
        labels = {
            "speed": ("tokens/seconde, plus élevé = plus rapide", ""),
            "load": ("secondes de chargement, plus faible = plus rapide", " s"),
            "score": ("note moyenne attribuée par le modèle adversaire, sur 10", "/10"),
        }
        description, suffix = labels.get(metric, labels["speed"])
        self.measure_description.setText(description)
        values = []
        for model, group in self.model_statistics.items():
            measurements = group[metric]
            if measurements:
                values.append((model, sum(measurements) / len(measurements)))
        self.chart.set_values(values, suffix)

    def update_statistics(self, results):
        groups = {}
        for result in results:
            for model, answer in result["answers"].items():
                group = groups.setdefault(model, {
                    "score": [], "speed": [], "load": [],
                })
                group["speed"].append(answer.get("speed", 0))
                group["load"].append(answer.get("load", 0))
                score = result["assessments"].get(model, {}).get("score")
                if score is not None:
                    group["score"].append(score)
        self.model_statistics = groups

        scores = [value for group in groups.values() for value in group["score"]]
        speeds = [value for group in groups.values() for value in group["speed"]]
        values = (
            str(len(groups)),
            str(len(scores)),
            f"{sum(scores) / len(scores):.2f}/10" if scores else "—",
            f"{sum(speeds) / len(speeds):.1f} tok/s" if speeds else "—",
        )
        for label, value in zip(self.metrics, values):
            label.setText(value)

        self.ranking.setRowCount(0)

        def mean_score(group):
            return sum(group["score"]) / len(group["score"]) if group["score"] else -1

        for model, group in sorted(
            groups.items(), key=lambda item: -mean_score(item[1])
        ):
            mean_speed = sum(group["speed"]) / len(group["speed"])
            mean_load = sum(group["load"]) / len(group["load"])
            append_row(self.ranking, [
                model,
                f"{mean_score(group):.2f}" if group["score"] else "N/D",
                f"{mean_speed:.2f}",
                len(group["score"]),
                f"{mean_load:.2f}",
            ])
        self.update_chart()

        self.recent.setRowCount(0)
        self.recent_indices = list(reversed(
            range(max(0, len(results) - 6), len(results))
        ))
        for index in self.recent_indices:
            result = results[index]
            append_row(self.recent, [
                result["campaign"], result["question"],
                result["a"], result["b"],
                result["assessments"][result["a"]]["score"],
                result["assessments"][result["b"]]["score"],
            ])
