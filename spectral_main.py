
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from config import (
    PCA_COMPONENTS,
    METRICS_DIR,
    FIGURES_DIR
)

from src.data_loader import load_data
from src.preprocessing import preprocess_data
from src.dimensionality_reduction import apply_pca
from src.spectral_analysis import analyze_graph


def main():

    METRICS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    X, y = load_data()
    X = preprocess_data(X)

    dimensions = PCA_COMPONENTS + [X.shape[1]]

    results = []
    spectra = {}

    for k in dimensions:

        print(
            f"\nAnalyzing graph with k = {k}",
            flush=True
        )

        if k == X.shape[1]:

            X_reduced = X

        else:

            X_reduced, _ = apply_pca(X, k)

        metrics, eigenvalues = analyze_graph(
            X_reduced, y
        )

        results.append(metrics)
        spectra[k] = eigenvalues

        print(
            f"Connected components: "
            f"{metrics['Connected Components']}"
        )

        print(
            f"Eigengap: "
            f"{metrics['Eigengap']:.6f}"
        )

        print(
            f"Edge purity: "
            f"{metrics['Edge Purity']:.4f}"
        )

    df = pd.DataFrame(results)

    df.to_csv(
        METRICS_DIR / "spectral_analysis.csv",
        index=False
    )

    pd.DataFrame(spectra).rename_axis(
        "Eigenvalue Index"
    ).set_axis(
        range(1, 21), axis=0
    ).to_csv(
        METRICS_DIR / "laplacian_eigenvalues.csv"
    )

    print("\n--- Spectral Analysis Results ---\n")

    print(df.to_string(index=False))

    # ------------------------------------
    # Figure 1: Laplacian eigenvalues
    # ------------------------------------

    plt.figure(figsize=(10, 6))

    for k in [10, 20, 30, 64]:

        if k in spectra:

            plt.plot(
                range(1, 21),
                spectra[k],
                marker="o",
                label=f"k = {k}"
            )

    plt.axvline(
        10.5,
        linestyle="--",
        color="black",
        label="10-cluster eigengap"
    )

    plt.xlabel("Eigenvalue Index")
    plt.ylabel("Eigenvalue")
    plt.title("Graph Laplacian Eigenvalue Spectrum")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "laplacian_spectrum.png",
        dpi=300
    )

    # ------------------------------------
    # Figure 2: Graph properties
    # ------------------------------------

    fig, axes = plt.subplots(
        2, 2,
        figsize=(13, 9)
    )

    properties = [
        "Eigengap",
        "Edge Purity",
        "Connected Components",
        "Average Degree"
    ]

    for ax, metric in zip(
        axes.flatten(),
        properties
    ):

        ax.plot(
            df["Dimensions"],
            df[metric],
            marker="o"
        )

        ax.set_xlabel("Number of Dimensions")
        ax.set_ylabel(metric)
        ax.set_title(f"{metric} vs. Dimensions")
        ax.grid(alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "graph_properties.png",
        dpi=300
    )

    # ------------------------------------
    # Figure 3: Compare graph properties
    # with actual clustering performance
    # ------------------------------------

    summary = pd.read_csv(
        METRICS_DIR / "summary_results.csv"
    )

    spectral_results = summary[
        summary["Algorithm"] == "Spectral"
    ]

    comparison = pd.merge(
        df,
        spectral_results,
        on="Dimensions"
    )

    comparison.to_csv(
        METRICS_DIR / "spectral_comparison.csv",
        index=False
    )

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5)
    )

    for ax, metric in zip(
        axes,
        ["Eigengap", "Edge Purity"]
    ):

        ax.scatter(
            comparison[metric],
            comparison["ARI_mean"],
            s=60
        )

        for _, row in comparison.iterrows():

            ax.annotate(
                f"k={int(row['Dimensions'])}",
                (row[metric], row["ARI_mean"]),
                xytext=(5, 5),
                textcoords="offset points"
            )

        ax.set_xlabel(metric)
        ax.set_ylabel("Mean ARI")
        ax.set_title(f"ARI vs. {metric}")
        ax.grid(alpha=0.3)

        correlation = comparison[metric].corr(
            comparison["ARI_mean"]
        )

        print(
            f"\nCorrelation between {metric} "
            f"and ARI: {correlation:.4f}"
        )

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "spectral_correlation.png",
        dpi=300
    )

    print("\nSpectral analysis completed!")

    plt.show()


if __name__ == "__main__":
    main()
