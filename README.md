# FashionAI – ML-Powered Fashion Recommendation System

A full-stack **Django + Machine Learning** project that recommends fashion items using multiple ML algorithms.

---

## 🤖 Machine Learning Algorithms Used

| Algorithm | Weight | Description |
|-----------|--------|-------------|
| **Content-Based Filtering** | 40% | TF-IDF vectorization + Cosine Similarity on item features |
| **Collaborative Filtering** | 40% | SVD (Singular Value Decomposition) on user-item matrix |
| **Popularity-Based** | 20% | Weighted interaction scoring (purchases, likes, views) |
| **KMeans Clustering** | — | User segmentation by style preferences |
| **Nearest Neighbors** | — | Similar item discovery |

### How It Works
1. **Content-Based**: Each item is converted into a TF-IDF feature vector using name, category, tags, color, occasion, and season. Cosine similarity identifies items most similar to what the user has liked.
2. **Collaborative Filtering**: User-item interactions are stored in a matrix. SVD decomposes it to find latent style factors and predict what each user would enjoy.
3. **Hybrid Fusion**: Scores from all algorithms are weighted and combined to produce the final ranked recommendations.
4. **Real-time Updates**: Every like, wishlist, or cart action triggers recommendation regeneration.

---

## 🛠️ Tech Stack

- **Backend**: Django 4.2
- **ML**: Scikit-Learn (TF-IDF, SVD, KMeans, Cosine Similarity, NearestNeighbors)
- **Data**: NumPy, Pandas
- **Database**: SQLite (easily swappable to PostgreSQL)
- **Frontend**: Pure HTML/CSS/JS with Django templates
- **Image Handling**: Pillow

---

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
cd fashion_recommender
chmod +x setup.sh
./setup.sh
python manage.py runserver
```

### Option 2: Manual Setup
```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py makemigrations fashion_app
python manage.py migrate

# 4. Create admin
python manage.py createsuperuser

# 5. Seed data + train ML model
python seed_data.py

# 6. Start server
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

---

## 📋 Demo Accounts

| Username | Password | Style Profile |
|----------|----------|---------------|
| `alice` | `demo1234` | Women's fashion — casual & sporty |
| `bob` | `demo1234` | Men's fashion — formal & classic |
| `carol` | `demo1234` | Ethnic & Boho style |
| `admin` | `admin123` | Admin panel access |

---

## 🗂️ Project Structure

```
fashion_recommender/
├── fashion_recommender/        # Django project config
│   ├── settings.py
│   └── urls.py
├── fashion_app/                # Main Django app
│   ├── models.py               # FashionItem, UserProfile, Interaction, etc.
│   ├── views.py                # All views + recommendation logic
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│       └── fashion_app/
│           ├── base.html
│           ├── home.html
│           ├── catalog.html
│           ├── item_detail.html
│           ├── recommendations.html
│           ├── profile.html
│           ├── cart.html
│           └── wishlist.html
├── ml_models/
│   └── recommender.py          # ALL ML algorithms
├── seed_data.py                # Database seeder + ML trainer
├── manage.py
├── requirements.txt
├── setup.sh
└── README.md
```

---

## 🔗 Key URLs

| URL | Description |
|-----|-------------|
| `/` | Home — trending & AI picks |
| `/catalog/` | Browse all items with filters |
| `/item/<id>/` | Item detail + similar items (ML) |
| `/recommendations/` | Your personalized AI feed |
| `/profile/` | User profile & style preferences |
| `/cart/` | Shopping cart |
| `/wishlist/` | Saved items |
| `/train-model/` | Trigger ML retraining |
| `/admin/` | Django admin panel |

---

## 🧠 ML Model Details

### ContentBasedRecommender
- Builds a `TfidfVectorizer` feature matrix from item text features
- Computes pairwise `cosine_similarity` matrix
- Returns top-N most similar items for a given item or set of liked items

### CollaborativeFilteringRecommender
- Creates a user × item interaction matrix with weighted scores:
  - Purchase: 5.0, Like: 3.0, Wishlist: 2.5, Cart: 2.0, View: 1.0, Dislike: -1.0
- Applies `TruncatedSVD` to discover latent factors
- Predicts scores for unrated items using dot product of user/item factors

### HybridRecommender
- Combines CB (40%) + CF (40%) + Popularity (20%)
- Falls back gracefully if not enough data
- Retrains on every significant user interaction

### KMeansUserSegmenter
- Clusters users into style personas (default: 5 clusters)
- Uses `MinMaxScaler` + `KMeans`
- Enables group-level recommendation strategies

---

## 📦 Models

- **FashionItem** — Product with category, gender, season, occasion, color, tags, rating
- **UserProfile** — Style preferences, budget range, preferred occasions
- **UserInteraction** — Tracks views, likes, purchases, wishlist, cart actions
- **Recommendation** — Cached ML recommendations with scores and algorithm label
- **Cart** — Shopping cart items
- **Wishlist** — Saved/favourited items

---

## 💡 Extending the Project

- **Add real product images**: Set `image_url` fields in the admin or upload via `image` field
- **Connect PostgreSQL**: Update `DATABASES` in `settings.py`
- **Add more ML**: Try `LightFM`, `Surprise` library, or neural embeddings
- **Deploy**: Use `gunicorn` + `nginx` + whitenoise for static files

---

## 📝 License

MIT License – Free to use for educational and commercial purposes.
