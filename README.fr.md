# AI Model Benchmark

**Langue / Language :** **Français** | [English](README.md)

**Version actuelle : 3.1.2**  
Application de bureau développée en **Python et PySide6** pour comparer des modèles de langage exécutés avec **Ollama**.

AI Model Benchmark est un environnement graphique local de tests. Il soumet les mêmes questions à deux modèles sélectionnés, enregistre leurs performances de génération, puis demande à chaque modèle d'évaluer la réponse de l'autre. Les résultats sont organisés en campagnes, enregistrés dans SQLite et exportables au format JSON.

> **Important :** les notes attribuées par les IA sont subjectives. Elles ne garantissent pas l'exactitude factuelle. Une réponse incorrecte peut recevoir une note élevée.

## Fonctionnalités de la v3.1.2

### Tableau de bord

- Nombre de modèles testés et de réponses évaluées.
- Note moyenne globale attribuée par les IA juges et vitesse moyenne de génération.
- Classement des modèles avec note moyenne, tokens par seconde, nombre d'évaluations et temps moyen de chargement.
- Panneaux de classement et d'analyse redimensionnables.
- Graphiques sélectionnables pour la **vitesse de génération**, le **temps de chargement** et la **note moyenne des juges IA**.
- Accès direct aux six derniers résultats de questions par double-clic sur une ligne.

### Laboratoire de tests

- Adresse du serveur Ollama configurable (par défaut : `http://localhost:11434`).
- Détection automatique des modèles disponibles via l'API Ollama.
- Sélection de deux modèles distincts (A et B).
- Questions modifiables, à raison d'**une question par ligne**.
- Délai d'attente configurable et suivi de progression.
- Exécution séquentielle des modèles dans un thread Qt (`QThread`) pour préserver la réactivité de l'interface.
- Demande d'arrêt prise en compte après la requête en cours.

### Évaluation croisée

Pour chaque question :

1. Le modèle A génère une réponse.
2. Le modèle B génère une réponse.
3. Le modèle B évalue la réponse de A.
4. Le modèle A évalue la réponse de B.
5. Les réponses, notes, commentaires et mesures de performance sont enregistrés.

Le juge reçoit une consigne lui demandant de produire un score JSON de 0 à 10 et un bref commentaire. Si la note ne peut pas être interprétée, elle est enregistrée comme indisponible plutôt que remplacée par une valeur inventée.

### Comparateur de réponses

- Réponses des deux modèles et commentaires des juges côte à côte.
- Notes, vitesse de génération, temps total de réponse et temps de chargement.
- Sélecteurs de campagne et de question.
- Navigation **Précédent** et **Suivant**.
- Sélection automatique du dernier résultat lors de la première ouverture du comparateur.
- Navigation directe depuis les tableaux de l'historique et du tableau de bord.

### Historique persistant

- Résultats conservés dans `benchmark_v3.sqlite3` entre les sessions.
- Identifiants de campagne et de question.
- Colonnes redimensionnables et défilement horizontal.
- Export JSON des résultats enregistrés.
- Confirmation avant l'effacement définitif de l'historique SQLite.

## Prérequis

- Windows et Python **3.11** (environnement de développement utilisé pour ce projet).
- **PySide6** (voir `requirements.txt`).
- Un serveur Ollama en fonctionnement, avec au moins deux modèles capables de générer du texte.
- Suffisamment de RAM et de mémoire GPU pour les modèles sélectionnés.

Les opérations HTTP, JSON et SQLite utilisent la bibliothèque standard de Python. Les graphiques actuels sont dessinés avec Qt, sans dépendance graphique supplémentaire.

## Installation

Ouvrez le dossier du projet dans PyCharm ou dans un terminal.

Créez un environnement virtuel si nécessaire :

```powershell
py -3.11 -m venv .venv
```

Activez-le dans PowerShell :

```powershell
.\.venv\Scripts\Activate.ps1
```

Installez les dépendances :

```powershell
python -m pip install -r requirements.txt
```

Vérifiez les modèles installés dans Ollama :

```powershell
ollama list
```

Lancez l'application depuis le dossier contenant `main.py` :

```powershell
python main.py
```

Dans PyCharm, sélectionnez l'environnement virtuel comme interpréteur du projet et exécutez `main.py`.

## Lancer un benchmark

1. Ouvrez le **Laboratoire de tests**.
2. Vérifiez l'adresse du serveur et actualisez la liste des modèles si nécessaire.
3. Choisissez deux modèles différents.
4. Saisissez une question par ligne.
5. Cliquez sur **Démarrer** et attendez la fin des évaluations croisées.
6. Consultez le **Tableau de bord**, l'**Historique** et le **Comparateur**.
7. Utilisez **Exporter JSON** pour conserver une copie portable des résultats.

Chaque lancement reçoit un nouveau numéro de campagne. Les campagnes existantes sont conservées jusqu'à leur effacement explicite.

## Comprendre les mesures

| Mesure | Signification |
| --- | --- |
| Note IA /10 | Note subjective attribuée par le modèle adversaire. |
| Tokens/s | Nombre de tokens générés divisé par la durée de génération renvoyée par Ollama. |
| Temps total de réponse (s) | Temps écoulé mesuré par l'application pendant la requête de génération. |
| Temps de chargement (s) | Durée de chargement du modèle indiquée par Ollama. |
| Moyenne par modèle | Moyenne des observations enregistrées pour ce modèle, toutes campagnes confondues. |

Les performances peuvent varier selon que les modèles sont déjà chargés ou non, la mémoire disponible et les conditions d'exécution. Des comparaisons pertinentes nécessitent des questions identiques et plusieurs essais.

## Structure du projet

```text
AI_Model_Benchmark/
├── main.py                 # Démarrage de Qt et chargement du thème
├── config.py               # Paramètres, chemin de la base et version
├── ollama_client.py        # API HTTP Ollama et métriques de génération
├── benchmark_worker.py     # Tests séquentiels et évaluation croisée
├── database.py             # Accès aux résultats SQLite
├── requirements.txt        # Dépendances Python
├── README.md               # Documentation anglaise
├── README.fr.md            # Documentation française
├── benchmark_v3.sqlite3    # Historique local créé à l'exécution (non publié)
└── ui/
    ├── __init__.py
    ├── common.py           # Utilitaires communs des tableaux
    ├── main_window.py      # Navigation et coordination de l'application
    ├── dashboard_page.py   # Indicateurs, classement et analyses
    ├── speed_chart.py      # Graphique Qt réutilisable
    ├── laboratory_page.py  # Configuration des tests et progression
    ├── comparison_page.py  # Comparaison des réponses et navigation
    ├── history_page.py     # Historique détaillé
    └── theme.qss           # Thème visuel
```

### Flux des données

```text
Laboratoire de tests
    |
    v
BenchmarkWorker (QThread)
    |
    v
OllamaClient -> API Ollama
    |
    v
Réponses + mesures de performance + évaluations croisées
    |
    v
ResultRepository -> benchmark_v3.sqlite3
    |
    v
Tableau de bord / Historique / Comparateur / Export JSON
```

Les appels réseau et les évaluations des juges s'exécutent dans le thread de travail. Les composants graphiques reçoivent les résultats au moyen des signaux Qt.

## Informations de version centralisées

Les métadonnées de l'application sont définies dans `config.py`, par exemple :

```python
APP_NAME = "AI Model Benchmark"
APP_VERSION = "3.1.2"
APP_BACKEND = "Ollama"
```

Le titre de la fenêtre et l'étiquette de version sont construits à partir de ces paramètres. Lors d'une nouvelle livraison, mettez à jour `APP_VERSION` et l'historique des versions ci-dessous. **Les fichiers Markdown ne se mettent pas automatiquement à jour** lorsque la version Python change.

## Sécurité des données et sauvegardes

- Fermez l'application avant de copier ou déplacer la base SQLite.
- Sauvegardez `benchmark_v3.sqlite3` avant les mises à jour ou les opérations destructives.
- Conservez la base à l'emplacement défini dans `config.py` (actuellement à côté de `main.py`).
- Un dossier local `old/` peut contenir d'anciennes versions du code, mais ne remplace pas une sauvegarde de la base.
- L'export JSON est disponible ; l'interface actuelle ne propose pas d'import JSON.
- **Effacer les résultats** supprime les enregistrements SQLite après confirmation, et pas seulement les lignes affichées.
- Ne publiez pas les bases locales, identifiants, réponses privées des modèles ou autres données personnelles dans un dépôt public.

## Limites connues

- Les notes croisées peuvent être biaisées ou incohérentes.
- Les réponses mathématiques et factuelles ne sont pas encore contrôlées à l'aide de références indépendantes.
- Le code Python généré n'est pas exécuté automatiquement dans un environnement de test sécurisé et isolé.
- La surveillance directe du GPU et de la VRAM n'est pas implémentée.
- Les répétitions automatiques à froid/à chaud et les analyses statistiques avancées ne sont pas encore disponibles.
- Les graphiques montrent des moyennes sans intervalles de confiance.
- Chaque ligne non vide est traitée comme une question distincte ; les questions multilignes nécessitent un autre format de saisie.

## Historique des versions

| Version | Principales évolutions |
| --- | --- |
| 3.0 | Première application graphique avec historique SQLite. |
| 3.0.1 | Restructuration modulaire du projet Python. |
| 3.1 | Classement du tableau de bord, graphique de vitesse et résultats récents. |
| 3.1.1 | Comparateur autonome avec sélection de campagne/question et navigation précédent/suivant. |
| **3.1.2** | Panneaux redimensionnables, graphiques sélectionnables vitesse/chargement/note et métadonnées de version centralisées. |

## Feuille de route (non implémentée)

- Vérification objective des calculs et du respect des consignes.
- Tests isolés et sécurisés du code généré.
- Répétitions automatiques et mesures de stabilité.
- Filtres par modèle, campagne et catégorie de test.
- Graphiques d'évolution historique, statistiques et génération de rapports.
- Surveillance facultative de la mémoire GPU et des ressources système.

## État du projet

**Projet expérimental en cours de développement.** Les fonctionnalités décrites ci-dessus correspondent à la version 3.1.2. Les éléments de la feuille de route ne sont pas encore disponibles.
