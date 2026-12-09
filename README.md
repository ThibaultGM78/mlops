# Purchase Predict — Pipeline d'entraînement MLOps

[![Powered by Kedro](https://img.shields.io/badge/powered_by-kedro-ffc900?logo=kedro)](https://kedro.org)

Pipeline **Kedro** qui entraîne, optimise et enregistre automatiquement un modèle de prédiction d'intention d'achat dans un registre **MLflow**.
Chaque push déclenche les tests, le réentraînement du modèle et sa mise à disposition pour l'API, sans intervention manuelle.

> Projet réalisé en équipe dans le cadre du cours de MLOps (ING3 IA, CY Tech, 2025–2026).
> L'API qui sert le modèle se trouve dans le dépôt **[mlops-api](https://github.com/ThibaultGM78/mlops-api)**.

---

## Le projet

**Cas d'usage :** prédire si un utilisateur va acheter pendant sa session sur un site e-commerce, afin de lui proposer une offre ciblée au bon moment.

- **Données :** ~50 Go d'événements de navigation (vues, ajouts au panier, achats), stockés sur Google Cloud Storage
- **Modèle :** LightGBM, optimisé par recherche bayésienne sur le F1-score
- **Défi principal :** fort déséquilibre entre les classes (beaucoup de vues, peu d'achats)

## Architecture du pipeline

```mermaid
flowchart LR
    A[Google Cloud Storage] --> B[loading]
    B --> C[processing]
    C --> D[training]
    D --> E[deployment]
    E --> F[MLflow Model Registry<br/>alias staging / production]
    F --> G[API mlops-api]
```

| Pipeline | Rôle |
|---|---|
| `loading` | Télécharge et assemble les fichiers CSV (générés par Spark) depuis un bucket GCS |
| `processing` | Encode les variables catégorielles (`category`, `sub_category`, `brand`), sépare les jeux d'entraînement et de test, sauvegarde les encodeurs |
| `training` | Optimise les hyperparamètres de LightGBM avec Hyperopt (TPE) en validation croisée, puis journalise le meilleur modèle, ses paramètres et son F1-score dans MLflow |
| `deployment` | Enregistre le modèle dans le registre MLflow et lui attribue l'alias de l'environnement (`staging` ou `production`) |

L'API charge le modèle par son alias : une nouvelle version enregistrée par ce pipeline est donc servie automatiquement.

## Stack technique

| Domaine | Outils |
|---|---|
| Orchestration | Kedro 1.3 (Data Catalog, pipelines modulaires) |
| Machine learning | LightGBM, scikit-learn, Hyperopt |
| Suivi des expériences | MLflow (tracking + Model Registry) |
| Cloud | Google Cloud Storage, Google Cloud Build |
| Qualité | pytest, pre-commit, Ruff |
| Environnement | Python, uv |

## CI/CD

Chaque push déclenche **Cloud Build** (`cloudbuild.yaml`) en deux étapes :

1. **CI** : installation de l'environnement et exécution des tests (`pytest`) ;
2. **CD** : si les tests passent, exécution complète du pipeline (`kedro run`). Le nom de la branche détermine l'environnement : un push sur `staging` produit un modèle `staging`.

Les tests couvrent le chargement des données, les transformations et l'exécution des pipelines d'entraînement et de déploiement.

## Lancer le projet en local

Prérequis : Python 3.10+, [uv](https://github.com/astral-sh/uv), un accès au bucket GCS et un serveur MLflow.

```bash
# Variables d'environnement
export MLFLOW_SERVER=http://<serveur-mlflow>
export ENV=staging

# Installation
uv sync

# Lancer tout le pipeline
uv run kedro run

# Ou un seul pipeline
uv run kedro run --pipeline training

# Visualiser le pipeline
uv run kedro viz

# Lancer les tests
uv run pytest
```

Les paramètres (ratio de test, nombre d'itérations d'optimisation, nom du registre MLflow…) se trouvent dans `conf/base/parameters.yml`.

## Structure du dépôt

```
├── conf/base/                       # Data Catalog et paramètres
├── src/purchase_predict/pipelines/
│   ├── loading/                     # Chargement depuis GCS
│   ├── processing/                  # Encodage et découpage train/test
│   ├── training/                    # Optimisation et entraînement LightGBM
│   └── deployment/                  # Enregistrement dans le registre MLflow
├── tests/                           # Tests unitaires et tests de pipelines
└── cloudbuild.yaml                  # Pipeline CI/CD Google Cloud Build
```

## Équipe

Herman Sessou · Nour Ben Miled · Edner Goma · Thibault Garcia-Megevand
