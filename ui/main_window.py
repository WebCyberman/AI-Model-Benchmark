"""Fenêtre principale et coordination des pages de l'application."""
import json
from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QLabel,
    QPushButton, QStackedWidget, QFileDialog, QMessageBox,
)
from config import (
    DATABASE_PATH,
    APP_WINDOW_TITLE,
    APP_SHORT_NAME,
    APP_VERSION_LABEL,
)
from database import ResultRepository
from ollama_client import OllamaClient
from benchmark_worker import BenchmarkWorker
from ui.dashboard_page import DashboardPage
from ui.laboratory_page import LaboratoryPage
from ui.comparison_page import ComparisonPage
from ui.history_page import HistoryPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_WINDOW_TITLE)
        self.resize(1350, 850)
        self.repository = ResultRepository(DATABASE_PATH)
        self.results = self.repository.load_results()
        self.campaign = max(
            (result["campaign"] for result in self.results), default=0
        )
        self.worker = None
        self.setup_interface()
        self.refresh_views()
        self.load_models()

    def setup_interface(self):
        central = QWidget()
        self.setCentralWidget(central)
        horizontal = QHBoxLayout(central)
        sidebar = QFrame()
        sidebar.setFixedWidth(200)

        navigation = QVBoxLayout(sidebar)

        logo = QLabel(APP_SHORT_NAME)
        logo.setObjectName("heading")
        navigation.addWidget(logo)

        self.pages = QStackedWidget()
        self.dashboard = DashboardPage()
        self.laboratory = LaboratoryPage()
        self.comparison = ComparisonPage()
        self.history = HistoryPage()
        self.nav_buttons = []

        page_titles = (
            "Tableau de bord", "Laboratoire de tests", "Comparateur", "Historique",
        )
        page_widgets = (
            self.dashboard, self.laboratory, self.comparison, self.history,
        )
        for index, (title, page) in enumerate(zip(page_titles, page_widgets)):
            self.pages.addWidget(page)

            button = QPushButton(title)
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, i=index: self.pages.setCurrentIndex(i)
            )

            navigation.addWidget(button)
            self.nav_buttons.append(button)

        navigation.addStretch()

        version_label = QLabel(APP_VERSION_LABEL)
        version_label.setObjectName("version")
        navigation.addWidget(version_label)

        horizontal.addWidget(sidebar)
        horizontal.addWidget(self.pages, 1)

        self.connect_signals()
        self.update_navigation(0)

    def connect_signals(self):
        self.pages.currentChanged.connect(self.update_navigation)

        self.laboratory.refresh_button.clicked.connect(self.load_models)
        self.laboratory.start_button.clicked.connect(self.start_test)
        self.laboratory.stop_button.clicked.connect(self.stop_test)

        self.history.export_button.clicked.connect(self.export_results)
        self.history.clear_button.clicked.connect(self.clear_results)
        self.history.result_selected.connect(self.show_selected_result)

        self.dashboard.result_selected.connect(self.show_selected_result)

    def update_navigation(self, active_index):
        for index, button in enumerate(self.nav_buttons):
            button.setChecked(index == active_index)
        if active_index == self.pages.indexOf(self.comparison):
            if self.results and self.comparison.current_index < 0:
                self.comparison.select_result(len(self.results) - 1)

    def load_models(self):
        if self.worker and self.worker.isRunning():
            return
        try:
            client = OllamaClient(self.laboratory.server.text().strip())
            names = client.list_models()
            self.laboratory.set_models(names)
            self.laboratory.status.setText(f"{len(names)} modèles disponibles")
        except Exception as error:
            self.laboratory.status.setText(f"Ollama inaccessible : {error}")

    def start_test(self):
        if self.worker and self.worker.isRunning():
            return
        model_a = self.laboratory.model_a.currentText()
        model_b = self.laboratory.model_b.currentText()
        questions = [
            question.strip()
            for question in self.laboratory.questions.toPlainText().splitlines()
            if question.strip()
        ]
        if not model_a or not model_b or model_a == model_b or not questions:
            QMessageBox.warning(
                self, "Configuration",
                "Choisissez deux modèles distincts et au moins une question.",
            )
            return

        self.campaign += 1
        self.worker = BenchmarkWorker(
            self.laboratory.server.text().strip(), model_a, model_b,
            questions, self.laboratory.timeout.value(), self.campaign,
        )
        self.worker.progress.connect(self.update_progress)
        self.worker.result_ready.connect(self.add_result)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.finish_test)
        self.laboratory.start_button.setEnabled(False)
        self.laboratory.stop_button.setEnabled(True)
        self.laboratory.progress.setValue(0)
        self.worker.start()

    def stop_test(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel_requested = True
            self.laboratory.stop_button.setEnabled(False)

    def update_progress(self, percent, message):
        self.laboratory.progress.setValue(percent)
        self.laboratory.status.setText(message)

    def add_result(self, result):
        self.repository.save_result(result)
        self.results.append(result)
        self.refresh_views()

    def refresh_views(self):
        self.dashboard.update_statistics(self.results)
        self.history.update_results(self.results)
        self.comparison.set_results(self.results)

    def show_selected_result(self, row):
        if not 0 <= row < len(self.results):
            return
        self.comparison.select_result(row)
        self.pages.setCurrentWidget(self.comparison)

    def show_error(self, message):
        self.laboratory.status.setText("Erreur : " + message)
        QMessageBox.warning(self, "Erreur Ollama", message)

    def finish_test(self):
        self.laboratory.start_button.setEnabled(True)
        self.laboratory.stop_button.setEnabled(False)

    def export_results(self):
        if not self.results:
            QMessageBox.information(self, "Export", "Aucun résultat à exporter.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Exporter", "benchmark_v3.json", "JSON (*.json)"
        )
        if not path:
            return
        try:
            payload = {
                "exported_at": datetime.now().isoformat(),
                "results": self.results,
            }
            Path(path).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            self.laboratory.status.setText("Export : " + path)
        except OSError as error:
            QMessageBox.warning(self, "Export", str(error))

    def clear_results(self):
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "Test en cours", "Attendez la fin du test.")
            return
        confirmation = QMessageBox.question(
            self, "Confirmation",
            "Effacer définitivement tout l'historique SQLite ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return
        self.repository.clear()
        self.results.clear()
        self.campaign = 0
        self.refresh_views()
        self.laboratory.status.setText("Historique effacé")

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(
                self, "Test actif", "Arrêtez le test avant de quitter."
            )
            event.ignore()
            return
        self.repository.close()
        event.accept()
