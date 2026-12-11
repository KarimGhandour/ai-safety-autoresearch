"""Independent local multi-view embeddings, clustering, and 2D projection engine.

Avoids proprietary embedding dependencies by combining character/word TF-IDF with
LSA (TruncatedSVD), Ward hierarchical clustering, and 2D cosine-preserving projections
across distinct scientific views (research question, methodology, measurement,
failure mechanism, and full scientific text).
"""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.manifold import TSNE
from sklearn.preprocessing import normalize


def compute_view_projection(
    texts: list[str],
    n_components: int = 32,
    n_clusters: int = 8,
    random_state: int = 42,
) -> dict[str, Any]:
    """Compute embeddings, 2D coordinates, Ward clusters, and top cluster keywords."""
    n = len(texts)
    if n == 0:
        return {"coords": [], "clusters": [], "cluster_terms": {}, "dim": 0}
    if n < 4:
        coords = [[float(i), 0.0] for i in range(n)]
        return {"coords": coords, "clusters": [0] * n, "cluster_terms": {0: ["small_corpus"]}, "dim": n}

    safe_texts = [t if (t and t.strip()) else "unspecified scientific record" for t in texts]
    vectorizer = TfidfVectorizer(
        max_features=4000,
        ngram_range=(1, 2),
        stop_words="english",
        min_df=1,
        sublinear_tf=True,
    )
    tfidf = vectorizer.fit_transform(safe_texts)
    vocab = np.array(vectorizer.get_feature_names_out())

    max_dim = max(2, min(n_components, tfidf.shape[0] - 1, tfidf.shape[1] - 1))
    svd = TruncatedSVD(n_components=max_dim, random_state=random_state)
    emb = normalize(svd.fit_transform(tfidf))

    if n >= 8:
        perplexity = max(3, min(20, (n - 1) // 3))
        tsne = TSNE(
            n_components=2,
            metric="cosine",
            perplexity=perplexity,
            init="pca",
            learning_rate="auto",
            random_state=random_state,
        )
        coords_arr = tsne.fit_transform(emb)
    else:
        coords_arr = emb[:, :2]

    # Normalize coordinates cleanly to [-10, 10]
    for d in range(2):
        col = coords_arr[:, d]
        span = float(np.ptp(col))
        if span > 1e-9:
            coords_arr[:, d] = 18.0 * (col - col.min()) / span - 9.0

    k = max(2, min(n_clusters, n - 1))
    ward = AgglomerativeClustering(n_clusters=k, linkage="ward")
    labels = ward.fit_predict(emb)

    # Extract interpretable top TF-IDF terms per cluster
    cluster_terms: dict[int, list[str]] = {}
    tfidf_dense = tfidf.toarray()
    for cid in range(k):
        idx = np.where(labels == cid)[0]
        if len(idx) == 0:
            cluster_terms[cid] = []
            continue
        mean_vec = tfidf_dense[idx].mean(axis=0)
        top_idx = np.argsort(mean_vec)[::-1][:5]
        cluster_terms[cid] = [str(vocab[i]) for i in top_idx if mean_vec[i] > 0]

    return {
        "coords": [[round(float(x), 4), round(float(y), 4)] for x, y in coords_arr],
        "clusters": [int(c) for c in labels],
        "cluster_terms": cluster_terms,
        "dim": int(max_dim),
        "embeddings": emb,
    }


def lexical_and_svd_screen(
    corpus_texts: list[str],
    query_texts: dict[str, str],
    top_k_per_query: int = 30,
) -> dict[str, list[tuple[int, float]]]:
    """Screen a large metadata corpus (e.g. 9,274 NeurIPS titles/topics) quickly on CPU."""
    if not corpus_texts:
        return {q: [] for q in query_texts}
    vectorizer = TfidfVectorizer(
        max_features=12000,
        ngram_range=(1, 2),
        stop_words="english",
        sublinear_tf=True,
    )
    corpus_mat = vectorizer.fit_transform(corpus_texts)
    out: dict[str, list[tuple[int, float]]] = {}
    for qname, qtext in query_texts.items():
        qvec = vectorizer.transform([qtext])
        scores = (corpus_mat @ qvec.T).toarray().ravel()
        top_idx = np.argsort(scores)[::-1][:top_k_per_query]
        out[qname] = [(int(i), round(float(scores[i]), 5)) for i in top_idx if scores[i] > 0.02]
    return out
