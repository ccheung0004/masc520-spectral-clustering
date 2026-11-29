
import numpy as np

from scipy.sparse.csgraph import (
    laplacian,
    connected_components
)

from scipy.sparse.linalg import eigsh
from sklearn.neighbors import kneighbors_graph

from config import (
    SPECTRAL_N_NEIGHBORS,
    N_CLUSTERS,
    RANDOM_STATE
)


def construct_adjacency_matrix(
    X,
    n_neighbors=SPECTRAL_N_NEIGHBORS
):
    """
    Construct a symmetric nearest-neighbor graph.
    """

    W = kneighbors_graph(
        X,
        n_neighbors=n_neighbors,
        mode="connectivity",
        include_self=True
    )

    # Match sklearn's nearest-neighbor affinity
    W = (W + W.T) / 2.0

    return W.tocsr()


def construct_laplacian(W):
    """
    Construct the normalized graph Laplacian.
    """

    L = laplacian(W, normed=True)

    return L.tocsr()


def compute_eigenvalues(L, n_eigenvalues=20):
    """
    Compute the smallest Laplacian eigenvalues.
    """

    rng = np.random.default_rng(RANDOM_STATE)

    eigenvalues = eigsh(
        L,
        k=n_eigenvalues,
        which="SM",
        return_eigenvectors=False,
        v0=rng.standard_normal(L.shape[0]),
        tol=1e-7
    )

    eigenvalues = np.sort(eigenvalues)

    # Remove small numerical errors around zero
    eigenvalues[np.abs(eigenvalues) < 1e-10] = 0

    return eigenvalues


def compute_eigengap(
    eigenvalues,
    n_clusters=N_CLUSTERS
):
    """
    Calculate the eigengap after the Kth eigenvalue.
    """

    return (
        eigenvalues[n_clusters]
        - eigenvalues[n_clusters - 1]
    )


def count_connected_components(W):
    """
    Count the connected components in the graph.
    """

    n_components, labels = connected_components(
        W,
        directed=False
    )

    return n_components


def compute_edge_purity(W, y):
    """
    Compute the weighted proportion of edges
    connecting observations of the same digit.

    True labels are used only for evaluation.
    """

    W = W.tocoo()

    # Exclude self-loops
    mask = W.row != W.col

    rows = W.row[mask]
    cols = W.col[mask]
    weights = W.data[mask]

    same_class = y[rows] == y[cols]

    purity = (
        weights[same_class].sum()
        / weights.sum()
    )

    return purity


def analyze_graph(X, y):
    """
    Perform spectral analysis on the
    nearest-neighbor graph.
    """

    W = construct_adjacency_matrix(X)

    L = construct_laplacian(W)

    eigenvalues = compute_eigenvalues(L)

    eigengap = compute_eigengap(eigenvalues)

    components = count_connected_components(W)

    edge_purity = compute_edge_purity(W, y)

    # Exclude self-loops from degree calculations
    degrees = (
        np.asarray(W.sum(axis=1)).ravel()
        - W.diagonal()
    )

    results = {
        "Dimensions": X.shape[1],
        "Connected Components": components,
        "Eigengap": eigengap,
        "Edge Purity": edge_purity,
        "Average Degree": degrees.mean(),
        "Degree Std": degrees.std(),
        "Lambda 10": eigenvalues[9],
        "Lambda 11": eigenvalues[10]
    }

    return results, eigenvalues
