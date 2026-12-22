"""Configuration et suivi des tests Ollama."""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QPushButton, QProgressBar)
from config import OLLAMA_URL, DEFAULT_TIMEOUT, DEFAULT_QUESTIONS


class LaboratoryPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Laboratoire de tests"))
        connection = QHBoxLayout()
        self.server = QLineEdit(OLLAMA_URL)
        self.refresh_button = QPushButton("Actualiser")
        connection.addWidget(QLabel("Ollama"))
        connection.addWidget(self.server, 1)
        connection.addWidget(self.refresh_button)
        layout.addLayout(connection)
        selectors = QHBoxLayout()
        self.model_a = QComboBox()
        self.model_b = QComboBox()
        self.timeout = QSpinBox()
        self.timeout.setRange(30, 3600)
        self.timeout.setValue(DEFAULT_TIMEOUT)
        for label, widget in (("Modèle A", self.model_a),
                              ("Modèle B", self.model_b),
                              ("Timeout (s)", self.timeout)):
            selectors.addWidget(QLabel(label))
            selectors.addWidget(widget, 1)
        layout.addLayout(selectors)
        layout.addWidget(QLabel("Une question par ligne"))
        self.questions = QPlainTextEdit()
        self.questions.setPlainText(DEFAULT_QUESTIONS)
        layout.addWidget(self.questions, 1)
        actions = QHBoxLayout()
        self.start_button = QPushButton("Démarrer")
        self.stop_button = QPushButton("Arrêter après la requête")
        self.stop_button.setEnabled(False)
        actions.addWidget(self.start_button)
        actions.addWidget(self.stop_button)
        layout.addLayout(actions)
        self.progress = QProgressBar()
        self.status = QLabel("Prêt")
        layout.addWidget(self.progress)
        layout.addWidget(self.status)

    def set_models(self, names):
        previous_a = self.model_a.currentText()
        previous_b = self.model_b.currentText()
        self.model_a.clear()
        self.model_b.clear()
        self.model_a.addItems(names)
        self.model_b.addItems(names)
        if previous_a in names:
            self.model_a.setCurrentText(previous_a)
        if previous_b in names:
            self.model_b.setCurrentText(previous_b)
        elif len(names) > 1:
            self.model_b.setCurrentIndex(1)
