"""
Fashion Recommendation Engine using Machine Learning
Implements:
1. Content-Based Filtering (TF-IDF + Cosine Similarity)
2. Collaborative Filtering (SVD Matrix Factorization)
3. Hybrid Recommendation System
4. KMeans Clustering for user segmentation
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')


class ContentBasedRecommender:
    """
    Content-Based Filtering using TF-IDF and Cosine Similarity.
    Recommends items similar to what the user has liked/viewed.
    """

    def __init__(self):
        self.tfidf = TfidfVectorizer(stop_words='english', max_features=500)
        self.cosine_sim = None
        self.items_df = None
        self.item_indices = None

    def fit(self, items_data):
        """
        Train the content-based model.
        items_data: list of dicts with item features
        """
        self.items_df = pd.DataFrame(items_data)
        if self.items_df.empty:
            return self

        # Build feature string for each item
        self.items_df['features'] = (
            self.items_df['name'].fillna('') + ' ' +
            self.items_df['category'].fillna('') + ' ' +
            self.items_df['description'].fillna('') + ' ' +
            self.items_df['gender'].fillna('') + ' ' +
            self.items_df['season'].fillna('') + ' ' +
            self.items_df['occasion'].fillna('') + ' ' +
            self.items_df['color'].fillna('') + ' ' +
            self.items_df['tags'].fillna('')
        )

        # Compute TF-IDF matrix
        tfidf_matrix = self.tfidf.fit_transform(self.items_df['features'])

        # Compute cosine similarity matrix
        self.cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

        # Map item ids to matrix indices
        self.item_indices = pd.Series(
            self.items_df.index,
            index=self.items_df['id']
        )
        return self

    def get_similar_items(self, item_id, top_n=10):
        """Get top_n items similar to item_id."""
        if self.cosine_sim is None or item_id not in self.item_indices:
            return []

        idx = self.item_indices[item_id]
        sim_scores = list(enumerate(self.cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:top_n + 1]  # Exclude itself

        item_indices = [i[0] for i in sim_scores]
        scores = [i[1] for i in sim_scores]

        result = []
        for i, score in zip(item_indices, scores):
            row = self.items_df.iloc[i]
            result.append({'id': row['id'], 'score': float(score)})
        return result

    def get_recommendations_for_user(self, liked_item_ids, top_n=12):
        """Get recommendations based on user's liked items."""
        if not liked_item_ids or self.cosine_sim is None:
            return []

        scores = {}
        for item_id in liked_item_ids:
            similar = self.get_similar_items(item_id, top_n=20)
            for rec in similar:
                rid = rec['id']
                if rid not in liked_item_ids:
                    scores[rid] = scores.get(rid, 0) + rec['score']

        sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [{'id': item_id, 'score': score} for item_id, score in sorted_items[:top_n]]


class CollaborativeFilteringRecommender:
    """
    Collaborative Filtering using SVD (Singular Value Decomposition).
    Finds patterns in user-item interactions.
    """

    def __init__(self, n_components=20):
        self.n_components = n_components
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        self.user_factors = None
        self.item_factors = None
        self.user_ids = []
        self.item_ids = []
        self.user_item_matrix = None

    def fit(self, interactions_data):
        """
        Train collaborative filtering model.
        interactions_data: list of dicts {user_id, item_id, rating}
        """
        if not interactions_data or len(interactions_data) < 5:
            return self

        df = pd.DataFrame(interactions_data)

        # Weight different interaction types
        weight_map = {
            'purchase': 5.0,
            'like': 3.0,
            'wishlist': 2.5,
            'cart': 2.0,
            'view': 1.0,
            'dislike': -1.0,
        }
        if 'interaction_type' in df.columns:
            df['weight'] = df['interaction_type'].map(weight_map).fillna(1.0)
        else:
            df['weight'] = df.get('rating', 1.0)

        # Create user-item matrix
        self.user_ids = sorted(df['user_id'].unique().tolist())
        self.item_ids = sorted(df['item_id'].unique().tolist())

        user_map = {uid: i for i, uid in enumerate(self.user_ids)}
        item_map = {iid: i for i, iid in enumerate(self.item_ids)}

        n_users = len(self.user_ids)
        n_items = len(self.item_ids)

        matrix = np.zeros((n_users, n_items))
        for _, row in df.iterrows():
            u_idx = user_map.get(row['user_id'])
            i_idx = item_map.get(row['item_id'])
            if u_idx is not None and i_idx is not None:
                matrix[u_idx][i_idx] = max(matrix[u_idx][i_idx], row['weight'])

        self.user_item_matrix = matrix

        # Apply SVD
        n_comp = min(self.n_components, min(n_users, n_items) - 1)
        if n_comp > 0:
            self.svd = TruncatedSVD(n_components=n_comp, random_state=42)
            self.user_factors = self.svd.fit_transform(matrix)
            self.item_factors = self.svd.components_.T
        return self

    def get_recommendations(self, user_id, top_n=12, exclude_ids=None):
        """Get top-N item recommendations for a user."""
        if self.user_factors is None or user_id not in self.user_ids:
            return []

        exclude_ids = exclude_ids or []
        u_idx = self.user_ids.index(user_id)
        user_vec = self.user_factors[u_idx]

        # Predict scores for all items
        scores = np.dot(self.item_factors, user_vec)

        # Rank items
        item_scores = list(zip(self.item_ids, scores))
        item_scores = [(iid, float(s)) for iid, s in item_scores if iid not in exclude_ids]
        item_scores.sort(key=lambda x: x[1], reverse=True)

        return [{'id': iid, 'score': score} for iid, score in item_scores[:top_n]]


class KMeansUserSegmenter:
    """
    KMeans Clustering for user segmentation.
    Groups users by behavior and style preferences.
    """

    def __init__(self, n_clusters=5):
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.scaler = MinMaxScaler()
        self.is_fitted = False

    def fit(self, user_features):
        """
        Cluster users based on features.
        user_features: list of dicts with numeric features
        """
        if not user_features or len(user_features) < self.n_clusters:
            return self

        df = pd.DataFrame(user_features)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            return self

        X = df[numeric_cols].fillna(0)
        X_scaled = self.scaler.fit_transform(X)
        self.kmeans.fit(X_scaled)
        self.is_fitted = True
        return self

    def predict_cluster(self, user_feature_dict):
        """Predict cluster for a new user."""
        if not self.is_fitted:
            return 0
        df = pd.DataFrame([user_feature_dict])
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        X = df[numeric_cols].fillna(0)
        X_scaled = self.scaler.transform(X)
        return int(self.kmeans.predict(X_scaled)[0])


class HybridRecommender:
    """
    Hybrid Recommendation System combining:
    - Content-Based Filtering
    - Collaborative Filtering
    - Popularity-Based Fallback
    - User Preference Filtering
    """

    def __init__(self, cb_weight=0.4, cf_weight=0.4, pop_weight=0.2):
        self.cb_weight = cb_weight
        self.cf_weight = cf_weight
        self.pop_weight = pop_weight
        self.content_recommender = ContentBasedRecommender()
        self.cf_recommender = CollaborativeFilteringRecommender()
        self.segmenter = KMeansUserSegmenter()
        self.popular_items = []
        self.is_fitted = False

    def fit(self, items_data, interactions_data):
        """Train all sub-models."""
        print("[ML] Training Content-Based Recommender...")
        self.content_recommender.fit(items_data)

        print("[ML] Training Collaborative Filtering...")
        self.cf_recommender.fit(interactions_data)

        print("[ML] Computing Popular Items...")
        self._compute_popularity(items_data, interactions_data)

        self.is_fitted = True
        print("[ML] Hybrid Recommender trained successfully!")
        return self

    def _compute_popularity(self, items_data, interactions_data):
        """Compute item popularity scores."""
        pop_scores = {}
        for inter in interactions_data:
            iid = inter['item_id']
            weight_map = {'purchase': 5, 'like': 3, 'wishlist': 2.5, 'cart': 2, 'view': 1}
            w = weight_map.get(inter.get('interaction_type', 'view'), 1)
            pop_scores[iid] = pop_scores.get(iid, 0) + w

        # Normalize by rating
        for item in items_data:
            iid = item['id']
            rating_boost = item.get('rating', 0) * item.get('rating_count', 0) * 0.01
            pop_scores[iid] = pop_scores.get(iid, 0) + rating_boost

        sorted_items = sorted(pop_scores.items(), key=lambda x: x[1], reverse=True)
        self.popular_items = [{'id': iid, 'score': float(s)} for iid, s in sorted_items]

    def get_recommendations(self, user_id, liked_item_ids=None, top_n=12,
                             gender_filter=None, budget_max=None, exclude_ids=None):
        """
        Get hybrid recommendations for a user.
        """
        liked_item_ids = liked_item_ids or []
        exclude_ids = set(exclude_ids or [])

        scores = {}

        # 1. Content-Based scores
        if liked_item_ids:
            cb_recs = self.content_recommender.get_recommendations_for_user(
                liked_item_ids, top_n=top_n * 2
            )
            for rec in cb_recs:
                rid = rec['id']
                if rid not in exclude_ids:
                    scores[rid] = scores.get(rid, 0) + self.cb_weight * rec['score']

        # 2. Collaborative Filtering scores
        cf_recs = self.cf_recommender.get_recommendations(
            user_id, top_n=top_n * 2, exclude_ids=list(exclude_ids)
        )
        max_cf = max([r['score'] for r in cf_recs], default=1) or 1
        for rec in cf_recs:
            rid = rec['id']
            if rid not in exclude_ids:
                normalized = rec['score'] / max_cf
                scores[rid] = scores.get(rid, 0) + self.cf_weight * normalized

        # 3. Popularity fallback
        max_pop = max([r['score'] for r in self.popular_items[:20]], default=1) or 1
        for rec in self.popular_items[:top_n * 2]:
            rid = rec['id']
            if rid not in exclude_ids:
                normalized = rec['score'] / max_pop
                scores[rid] = scores.get(rid, 0) + self.pop_weight * normalized

        # Sort by score
        sorted_recs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [{'id': iid, 'score': float(s), 'algorithm': 'hybrid'}
                for iid, s in sorted_recs[:top_n]]

    def get_similar_items(self, item_id, top_n=8):
        """Get items similar to a given item."""
        return self.content_recommender.get_similar_items(item_id, top_n=top_n)

    def get_popular_items(self, top_n=12):
        """Get most popular items."""
        return self.popular_items[:top_n]


# Global recommender instance
_recommender_instance = None


def get_recommender():
    global _recommender_instance
    if _recommender_instance is None:
        _recommender_instance = HybridRecommender()
    return _recommender_instance


def train_recommender():
    """Train the recommender from database."""
    from fashion_app.models import FashionItem, UserInteraction

    items = FashionItem.objects.filter(is_active=True).select_related('category')
    items_data = []
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.name,
            'category': item.category.name,
            'description': item.description,
            'gender': item.get_gender_display(),
            'season': item.season,
            'occasion': item.occasion,
            'color': item.color,
            'tags': item.tags,
            'rating': item.rating,
            'rating_count': item.rating_count,
            'price': float(item.price),
        })

    interactions = UserInteraction.objects.all().select_related('user', 'item')
    interactions_data = []
    for inter in interactions:
        interactions_data.append({
            'user_id': inter.user_id,
            'item_id': inter.item_id,
            'interaction_type': inter.interaction_type,
            'rating': inter.rating or 1,
        })

    recommender = get_recommender()
    recommender.fit(items_data, interactions_data)
    return recommender
