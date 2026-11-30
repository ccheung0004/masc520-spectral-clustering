import numpy as np


def normalize_data(X):
    return X / 16.0


def center_data(X):
    mean = np.mean(X, axis=0)
    return X - mean


def preprocess_data(X):
    X_normalized = normalize_data(X)
    return X_normalized
