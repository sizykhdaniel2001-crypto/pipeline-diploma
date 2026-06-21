import numpy as np


class BrokenModel:
    def predict(self, X):
        return np.zeros(len(X), dtype=int)

    def predict_proba(self, X):
        proba = np.zeros((len(X), 3))
        proba[:, 0] = 1.0
        return proba

    def score(self, X, y):
        return 0.33


def create_model():
    return BrokenModel()


def get_model_info():
    return {"framework": "scikit-learn", "version": "broken-demo"}