"""Exécution séquentielle des modèles dans un thread Qt."""
import json
import re
from PySide6.QtCore import QThread, Signal
from ollama_client import OllamaClient


def judge_answer(client, evaluator, question, answer, timeout):
    prompt = (
        "Évalue la réponse à la question de 0 à 10 pour sa justesse et "
        "le respect de la consigne. Réponds uniquement en JSON : "
        '{"score":7,"commentaire":"avis court"}.\n'
        f"Question : {question}\nRéponse : {answer}"
    )
    raw = client.generate(evaluator, prompt, timeout)["text"]
    try:
        match = re.search(r"\{.*?\}", raw, re.S)
        payload = json.loads(match.group()) if match else {}
        score = float(payload["score"])
        if not 0 <= score <= 10:
            raise ValueError("Note hors limites")
        return {"score": score, "comment": str(payload.get("commentaire", ""))}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {"score": None, "comment": "Note non interprétable : " + raw[:200]}


class BenchmarkWorker(QThread):
    progress = Signal(int, str)
    result_ready = Signal(dict)
    failed = Signal(str)

    def __init__(self, url, model_a, model_b, questions, timeout, campaign):
        super().__init__()
        self.client = OllamaClient(url)
        self.model_a = model_a
        self.model_b = model_b
        self.questions = questions
        self.timeout = timeout
        self.campaign = campaign
        self.cancel_requested = False

    def run(self):
        try:
            total = len(self.questions) * 4
            completed = 0
            for number, question in enumerate(self.questions, 1):
                if self.cancel_requested:
                    break
                answers = {}
                assessments = {}
                for model in (self.model_a, self.model_b):
                    if self.cancel_requested:
                        break
                    self.progress.emit(completed * 100 // total, f"Réponse : {model}")
                    answers[model] = self.client.generate(model, question, self.timeout)
                    completed += 1
                if self.cancel_requested:
                    break
                for candidate, evaluator in (
                    (self.model_a, self.model_b),
                    (self.model_b, self.model_a),
                ):
                    if self.cancel_requested:
                        break
                    self.progress.emit(completed * 100 // total, f"Jugement : {evaluator}")
                    assessments[candidate] = judge_answer(
                        self.client, evaluator, question,
                        answers[candidate]["text"], self.timeout,
                    )
                    completed += 1
                if self.cancel_requested:
                    break
                self.result_ready.emit({
                    "campaign": self.campaign,
                    "number": number,
                    "question": question,
                    "a": self.model_a,
                    "b": self.model_b,
                    "answers": answers,
                    "assessments": assessments,
                })
            self.progress.emit(completed * 100 // total,
                               "Arrêté" if self.cancel_requested else "Terminé")
        except Exception as error:
            self.failed.emit(str(error))
