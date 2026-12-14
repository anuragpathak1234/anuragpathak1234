"""Interpretable digit classification with optional horizontal alignment."""
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

K = 5
SEED = 42


def load_split():
    """Keep row IDs so the split can be checked independently of the pixels."""
    digits = load_digits()
    pictures = digits.images.astype(np.int32)
    labels = digits.target
    train, test = train_test_split(
        np.arange(len(labels)), test_size=0.2, random_state=SEED, stratify=labels
    )
    return pictures, labels, train, test


def shift(pictures, dx):
    """Move ink by one column, filling the empty edge with zeros. Never wrap."""
    if dx not in (-1, 0, 1):
        raise ValueError("dx must be -1, 0 or 1")
    if dx == 0:
        return pictures.copy()
    moved = np.zeros_like(pictures)
    if dx == 1:
        moved[..., 1:] = pictures[..., :-1]
    else:
        moved[..., :-1] = pictures[..., 1:]
    return moved


def squared_distances(queries, training):
    """All pairwise squared Euclidean distances, without a 3-D temporary."""
    a = queries.reshape(len(queries), 64).astype(np.int32)
    b = training.reshape(len(training), 64).astype(np.int32)
    return (a * a).sum(axis=1)[:, None] + (b * b).sum(axis=1) - 2 * (a @ b.T)


def classify(queries, training, labels, *, align=False, k=K):
    """Return predictions, indices of neighbors and their squared distances.

    Each training image may vote once. On equal distances, keep training order.
    On equal vote counts, pick the smallest tied label.
    """
    if not 1 <= k <= len(training) or len(labels) != len(training):
        raise ValueError("Use one label per training image and a valid k")
    distances = squared_distances(queries, training)
    if align:
        for dx in (-1, 1):
            candidate = squared_distances(shift(queries, dx), training)
            distances = np.minimum(distances, candidate)
    neighbors = np.argsort(distances, axis=1, kind="stable")[:, :k]
    votes = labels[neighbors]
    predictions = np.array([np.bincount(row, minlength=10).argmax() for row in votes])
    return predictions, neighbors, np.take_along_axis(distances, neighbors, axis=1)
