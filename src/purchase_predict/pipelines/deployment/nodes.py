import os
import mlflow
from mlflow.tracking import MlflowClient


def push_to_model_registry(registry_name: str, model_uri: str) -> str:
    """
    Pushes a model's version to the specified registry, creating the registry if needed.
    """
    tracking_uri = os.getenv("MLFLOW_SERVER")
    if not tracking_uri:
        raise ValueError("MLFLOW_SERVER environment variable is not set")

    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()

    # 1. Vérifier si le modèle enregistré existe, sinon le créer
    try:
        client.get_registered_model(registry_name)
    except Exception:
        print(f"Le modèle enregistré '{registry_name}' n'existe pas. Création en cours...")
        client.create_registered_model(registry_name)

    # 2. Gestion robuste de l'URI (comme vu précédemment)
    if "/" not in model_uri:
        run_id = model_uri
        full_model_uri = f"runs:/{run_id}/model"
    else:
        run_id = model_uri.split("/")[1]
        full_model_uri = model_uri

    # 3. Créer la version du modèle
    result = client.create_model_version(name=registry_name, source=full_model_uri, run_id=run_id)

    return result.version


def stage_model(registry_name: str, version: str) -> None:
    """
    Assigns an alias (e.g., 'staging') to a model version in the registry.
    """
    env = os.getenv("ENV")
    # Si ENV n'est pas défini, on ne peut pas mettre d'alias
    if not env:
        print("Variable d'environnement ENV non définie, saut du tagging d'alias.")
        return

    client = MlflowClient()

    # On utilise l'alias correspondant à l'environnement (ex: 'staging')
    client.set_registered_model_alias(name=registry_name, alias=env, version=version)
