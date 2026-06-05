"""
ML-модель для демонстрации MLOps-пайплайна.
Классификация ирисов (Iris dataset).
"""
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def create_model():
    """Создаёт пайплайн с масштабированием и классификатором."""
    return Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=42
        ))
    ])


def get_model_info():
    """Метаданные модели."""
    return {
        "framework": "scikit-learn",
        "model_type": "RandomForestClassifier",
        "input_features": 4,
        "output_classes": 3,
    }