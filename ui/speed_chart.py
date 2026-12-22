"""Graphique à barres Qt pour les mesures du laboratoire."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QBrush
from PySide6.QtWidgets import QWidget, QSizePolicy


class SpeedChart(QWidget):
    """Affiche les valeurs réelles; la hauteur est contrôlée par le parent."""

    def __init__(self):
        super().__init__()
        self.values = []
        self.suffix = ""
        self.setMinimumHeight(160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_values(self, values, suffix=""):
        self.values = values
        self.suffix = suffix
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor("#eaf1ff"))
        if not self.values:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Aucune mesure")
            painter.end()
            return

        width = self.width()
        height = self.height()
        count = len(self.values)
        slot = max(1.0, (width - 20) / count)
        max_value = max(1.0, max(value for _, value in self.values) * 1.12)
        colors = ("#39baf2", "#a875ed", "#ec73b4", "#45d4b1")
        available_height = max(1, height - 66)

        for index, (model, value) in enumerate(self.values):
            x = 10 + index * slot + 10
            bar_width = max(4, slot - 20)
            bar_height = available_height * max(0, value) / max_value
            y = height - 35 - bar_height
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(colors[index % len(colors)])))
            painter.drawRoundedRect(
                int(x), int(y), int(bar_width), int(bar_height), 5, 5
            )
            painter.setPen(QColor("#eaf1ff"))
            painter.drawText(
                int(x), int(y - 22), int(bar_width), 20,
                Qt.AlignmentFlag.AlignCenter, f"{value:.1f}{self.suffix}"
            )
            label = model.split("/")[-1].split(":")[0][:17]
            painter.drawText(
                int(x), height - 28, int(bar_width), 22,
                Qt.AlignmentFlag.AlignCenter, label
            )
        painter.end()
