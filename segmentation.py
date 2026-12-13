"""Requirement 3: group campaigns by performance using KMeans clustering."""
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def segment_campaigns(summary, k=3):
    s = summary.copy()
    k = min(k, len(s))
    X = StandardScaler().fit_transform(s[["roas", "ctr", "cpa", "cvr"]])
    s["cluster"] = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)
    order = s.groupby("cluster")["roas"].mean().sort_values(ascending=False).index   # best ROAS first
    names = ["High performers", "Average", "Low performers"][:k]
    s["segment"] = s["cluster"].map({c: n for c, n in zip(order, names)})
    return s.drop(columns="cluster")
