"""
Тесты ML-модели для CI/CD.
Проверяет форму входа/выхода и минимальную точность.
"""
import pickle
import numpy as np
import pytest
from pathlib import Path
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from model import create_model

MODEL_PATH = Path("models/model.pkl")


@pytest.fixture(scope="module")
def model():
    """Создаёт и обучает модель (или загружает готовую)."""
    if MODEL_PATH.exists():
        with open(MODEL_PATH, "rb") as f:
            return pickle.load(f)
    
    # Если модели нет — обучаем
    iris = load_iris()
    X_train, _, y_train, _ = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=42
    )
    model = create_model()
    model.fit(X_train, y_train)
    return model


def test_input_output_shape(model):
    """Проверяем размерность входа и выхода."""
    X = np.random.randn(5, 4)
    pred = model.predict(X)
    assert len(pred) == 5, "Размер выхода не совпадает"
    assert all(p in [0, 1, 2] for p in pred), "Неверные классы"


def test_accuracy_threshold(model):
    """Модель должна иметь точность > 75%."""
    iris = load_iris()
    X_test, y_test = iris.data, iris.target
    score = model.score(X_test, y_test)
    assert score > 0.75, f"Точность {score:.2f} ниже порога 0.75"


def test_inference_speed(model):
    """Инференс должен быть быстрым."""
    import time
    X = np.random.randn(100, 4)
    start = time.time()
    model.predict(X)
    elapsed = time.time() - start
    assert elapsed < 1.0, f"Слишком медленно: {elapsed:.2f}с"