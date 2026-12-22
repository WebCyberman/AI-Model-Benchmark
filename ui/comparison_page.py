"""Comparateur autonome : campagne, question et navigation entre résultats."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QSplitter, QFrame, QPlainTextEdit,
)


class ComparisonPage(QWidget):
    def __init__(self):
        super().__init__()
        self.results = []
        self.current_index = -1
        self._updating_controls = False

        layout = QVBoxLayout(self)
        controls = QHBoxLayout()
        controls.addWidget(QLabel("Campagne :"))
        self.campaign_selector = QComboBox()
        controls.addWidget(self.campaign_selector, 1)
        controls.addWidget(QLabel("Question :"))
        self.question_selector = QComboBox()
        controls.addWidget(self.question_selector, 3)
        self.previous_button = QPushButton("Précédent")
        self.next_button = QPushButton("Suivant")
        controls.addWidget(self.previous_button)
        controls.addWidget(self.next_button)
        layout.addLayout(controls)

        self.question_label = QLabel("Aucun résultat disponible.")
        self.question_label.setWordWrap(True)
        layout.addWidget(self.question_label)

        splitter = QSplitter()
        self.panels = []
        for _ in range(2):
            frame = QFrame()
            frame.setObjectName("card")
            column = QVBoxLayout(frame)
            name = QLabel("Modèle")
            name.setObjectName("heading")
            info = QLabel("")
            info.setWordWrap(True)
            answer_text = QPlainTextEdit()
            answer_text.setReadOnly(True)
            column.addWidget(name)
            column.addWidget(info)
            column.addWidget(answer_text, 1)
            splitter.addWidget(frame)
            self.panels.append((name, info, answer_text))
        layout.addWidget(splitter, 1)

        self.campaign_selector.currentIndexChanged.connect(self.on_campaign_changed)
        self.question_selector.currentIndexChanged.connect(self.on_question_changed)
        self.previous_button.clicked.connect(self.previous_result)
        self.next_button.clicked.connect(self.next_result)
        self.update_navigation_buttons()

    def set_results(self, results):
        """Met à jour les données sans perdre la sélection en cours."""
        self.results = results
        previous_index = self.current_index
        self._updating_controls = True
        self.campaign_selector.clear()
        campaign_numbers = sorted({result["campaign"] for result in results})
        for number in campaign_numbers:
            self.campaign_selector.addItem(f"Campagne {number}", number)
        self._updating_controls = False

        if not results:
            self.current_index = -1
            self.question_selector.clear()
            self.question_label.setText("Aucun résultat disponible.")
            for name, info, text in self.panels:
                name.setText("Modèle")
                info.clear()
                text.clear()
            self.update_navigation_buttons()
            return

        index = previous_index if 0 <= previous_index < len(results) else len(results) - 1
        self.select_result(index)

    def select_result(self, index):
        """Affiche une réponse et synchronise les deux sélecteurs."""
        if not 0 <= index < len(self.results):
            return
        self.current_index = index
        result = self.results[index]
        self._updating_controls = True

        campaign_index = self.campaign_selector.findData(result["campaign"])
        self.campaign_selector.setCurrentIndex(campaign_index)
        self.populate_questions(result["campaign"])
        question_index = self.question_selector.findData(index)
        self.question_selector.setCurrentIndex(question_index)

        self._updating_controls = False
        self.show_result(result)
        self.update_navigation_buttons()

    def populate_questions(self, campaign):
        self.question_selector.clear()
        for index, result in enumerate(self.results):
            if result["campaign"] == campaign:
                title = f"{result['number']}. {result['question']}"
                self.question_selector.addItem(title, index)

    def on_campaign_changed(self, index):
        if self._updating_controls or index < 0:
            return
        campaign = self.campaign_selector.itemData(index)
        first_index = next(
            (i for i, result in enumerate(self.results)
             if result["campaign"] == campaign),
            None,
        )
        if first_index is not None:
            self.select_result(first_index)

    def on_question_changed(self, index):
        if self._updating_controls or index < 0:
            return
        result_index = self.question_selector.itemData(index)
        if result_index is not None:
            self.select_result(result_index)

    def previous_result(self):
        self.select_result(self.current_index - 1)

    def next_result(self):
        self.select_result(self.current_index + 1)

    def update_navigation_buttons(self):
        self.previous_button.setEnabled(self.current_index > 0)
        self.next_button.setEnabled(
            0 <= self.current_index < len(self.results) - 1
        )

    def show_result(self, result):
        self.question_label.setText(
            f"Campagne {result['campaign']} · Question {result['number']} : "
            f"{result['question']}"
        )
        for model, panel in zip((result["a"], result["b"]), self.panels):
            name, info, text = panel
            answer = result["answers"][model]
            assessment = result["assessments"][model]
            name.setText(model)
            info.setText(
                f"Note {assessment['score']}/10 | {answer['speed']} tok/s | "
                f"Total {answer['seconds']} s | "
                f"Chargement {answer.get('load', 0)} s"
            )
            text.setPlainText(
                answer["text"] + "\n\n--- Avis du juge ---\n"
                + assessment.get("comment", "")
            )
