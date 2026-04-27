from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json


def _ajax_login_required(view_func):
    """Decorator: returns JSON 401 for AJAX requests instead of redirect."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'login_required', 'message': 'Please login to continue'}, status=401)
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper

from .models import (
    FashionItem, Category, UserProfile, UserInteraction,
    Recommendation, Cart, Wishlist
)
from ml_models.recommender import get_recommender, train_recommender


# ─── Auth Views ───────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm = request.POST.get('confirm_password', '')

        if password != confirm:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
        elif len(password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f"Welcome to FashionAI, {username}!")
            return redirect('setup_profile')
    return render(request, 'fashion_app/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'home'))
        messages.error(request, "Invalid username or password.")
    return render(request, 'fashion_app/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def setup_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.gender = request.POST.get('gender', '')
        profile.age = request.POST.get('age') or None
        profile.style_preference = request.POST.get('style_preference', '')
        profile.preferred_colors = request.POST.get('preferred_colors', '')
        budget_min = request.POST.get('budget_min', 0)
        budget_max = request.POST.get('budget_max', 10000)
        profile.budget_min = float(budget_min) if budget_min else 0
        profile.budget_max = float(budget_max) if budget_max else 10000
        profile.preferred_occasions = request.POST.get('preferred_occasions', '')
        profile.save()
        messages.success(request, "Profile set up! Let's find your perfect style.")
        return redirect('home')
    return render(request, 'fashion_app/setup_profile.html', {'profile': profile})


# ─── Main Views ───────────────────────────────────────────────────────────────

def home(request):
    categories = Category.objects.all()
    popular_items = FashionItem.objects.filter(is_active=True).order_by('-rating', '-rating_count')[:8]
    new_arrivals = FashionItem.objects.filter(is_active=True).order_by('-created_at')[:8]

    recommendations = []
    if request.user.is_authenticated:
        recs = Recommendation.objects.filter(
            user=request.user
        ).select_related('item', 'item__category').order_by('-score')[:12]
        recommendations = [r.item for r in recs]

        if not recommendations:
            # Generate recommendations on the fly
            _generate_recommendations(request.user)
            recs = Recommendation.objects.filter(
                user=request.user
            ).select_related('item').order_by('-score')[:12]
            recommendations = [r.item for r in recs]

    context = {
        'categories': categories,
        'popular_items': popular_items,
        'new_arrivals': new_arrivals,
        'recommendations': recommendations,
    }
    return render(request, 'fashion_app/home.html', context)


def catalog(request):
    items = FashionItem.objects.filter(is_active=True).select_related('category')
    categories = Category.objects.all()

    # Read filter params
    category_id = request.GET.get('category', '').strip()
    gender      = request.GET.get('gender', '').strip()
    season      = request.GET.get('season', '').strip()
    occasion    = request.GET.get('occasion', '').strip()
    price_min   = request.GET.get('price_min', '').strip()
    price_max   = request.GET.get('price_max', '').strip()
    sort_by     = request.GET.get('sort', 'popular').strip()
    search      = request.GET.get('q', '').strip()

    # Category filter
    if category_id:
        items = items.filter(category_id=category_id)

    # Gender: also include Unisex items when filtering by M or W
    if gender:
        if gender in ('M', 'W'):
            items = items.filter(Q(gender=gender) | Q(gender='U'))
        else:
            items = items.filter(gender=gender)

    # Season: items tagged "all" always match any season filter
    if season:
        items = items.filter(Q(season=season) | Q(season='all'))

    # Occasion: relaxed match — selected occasion OR items that suit multiple occasions
    if occasion:
        # "formal" also includes "work" (smart); "party" also includes "casual"
        occasion_map = {
            'formal': ['formal', 'work', 'party'],
            'work':   ['work', 'formal', 'casual'],
            'party':  ['party', 'formal', 'casual'],
            'casual': ['casual', 'beach', 'sports'],
            'sports': ['sports', 'casual'],
            'beach':  ['beach', 'casual'],
        }
        occ_list = occasion_map.get(occasion, [occasion])
        items = items.filter(occasion__in=occ_list)

    # Price range
    if price_min:
        try:
            items = items.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            items = items.filter(price__lte=float(price_max))
        except ValueError:
            pass

    # Search: match name, description, tags, brand, AND category name
    if search:
        items = items.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(tags__icontains=search) |
            Q(brand__icontains=search) |
            Q(color__icontains=search) |
            Q(category__name__icontains=search)
        )

    if sort_by == 'popular':
        items = items.order_by('-rating_count', '-rating')
    elif sort_by == 'newest':
        items = items.order_by('-created_at')
    elif sort_by == 'price_asc':
        items = items.order_by('price')
    elif sort_by == 'price_desc':
        items = items.order_by('-price')
    elif sort_by == 'rating':
        items = items.order_by('-rating', '-rating_count')
    else:
        items = items.order_by('-rating_count', '-rating')

    # Wishlist IDs for highlighting
    wishlist_ids = []
    if request.user.is_authenticated:
        wishlist_ids = list(Wishlist.objects.filter(
            user=request.user).values_list('item_id', flat=True))

    context = {
        'items': items[:100],
        'categories': categories,
        'wishlist_ids': wishlist_ids,
        'filters': {
            'category': category_id,
            'gender': gender,
            'season': season,
            'occasion': occasion,
            'price_min': price_min,
            'price_max': price_max,
            'sort': sort_by,
            'q': search,
        }
    }
    return render(request, 'fashion_app/catalog.html', context)


def item_detail(request, item_id):
    item = get_object_or_404(FashionItem, id=item_id, is_active=True)

    # Log view interaction
    if request.user.is_authenticated:
        UserInteraction.objects.get_or_create(
            user=request.user, item=item, interaction_type='view'
        )

    # Similar items via ML
    similar_items = []
    recommender = get_recommender()
    if recommender.is_fitted:
        similar_recs = recommender.get_similar_items(item_id, top_n=6)
        similar_ids = [r['id'] for r in similar_recs]
        similar_items = list(FashionItem.objects.filter(id__in=similar_ids, is_active=True))
    else:
        similar_items = list(FashionItem.objects.filter(
            category=item.category, is_active=True
        ).exclude(id=item_id)[:6])

    in_wishlist = False
    in_cart = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, item=item).exists()
        in_cart = Cart.objects.filter(user=request.user, item=item).exists()

    context = {
        'item': item,
        'similar_items': similar_items,
        'in_wishlist': in_wishlist,
        'in_cart': in_cart,
    }
    return render(request, 'fashion_app/item_detail.html', context)


@login_required
def recommendations_view(request):
    _generate_recommendations(request.user)
    recs = Recommendation.objects.filter(
        user=request.user
    ).select_related('item', 'item__category').order_by('-score')[:24]

    # ML Insights
    interactions = UserInteraction.objects.filter(user=request.user)
    liked_count = interactions.filter(interaction_type__in=['like', 'purchase']).count()
    viewed_count = interactions.filter(interaction_type='view').count()
    categories_explored = interactions.values('item__category__name').distinct().count()

    context = {
        'recommendations': recs,
        'liked_count': liked_count,
        'viewed_count': viewed_count,
        'categories_explored': categories_explored,
        'algorithm': 'Hybrid ML (Content-Based + Collaborative Filtering + SVD)',
    }
    return render(request, 'fashion_app/recommendations.html', context)


# ─── Interaction APIs ─────────────────────────────────────────────────────────

@csrf_exempt
@_ajax_login_required
def toggle_like(request, item_id):
    if request.method not in ('POST', 'GET'):
        return JsonResponse({'error': 'method_not_allowed'}, status=405)
    item = get_object_or_404(FashionItem, id=item_id)
    interaction, created = UserInteraction.objects.get_or_create(
        user=request.user, item=item, interaction_type='like'
    )
    if not created:
        interaction.delete()
        liked = False
    else:
        liked = True
    _generate_recommendations(request.user)
    return JsonResponse({'liked': liked, 'item_id': item_id})


@csrf_exempt
@_ajax_login_required
def toggle_wishlist(request, item_id):
    if request.method not in ('POST', 'GET'):
        return JsonResponse({'error': 'method_not_allowed'}, status=405)
    item = get_object_or_404(FashionItem, id=item_id)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, item=item)
    if not created:
        wishlist_item.delete()
        in_wishlist = False
        UserInteraction.objects.filter(
            user=request.user, item=item, interaction_type='wishlist'
        ).delete()
    else:
        in_wishlist = True
        UserInteraction.objects.get_or_create(
            user=request.user, item=item, interaction_type='wishlist'
        )
    return JsonResponse({'in_wishlist': in_wishlist, 'item_id': item_id})


@csrf_exempt
@_ajax_login_required
def add_to_cart(request, item_id):
    if request.method not in ('POST', 'GET'):
        return JsonResponse({'error': 'method_not_allowed'}, status=405)
    item = get_object_or_404(FashionItem, id=item_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, item=item)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    UserInteraction.objects.get_or_create(
        user=request.user, item=item, interaction_type='cart'
    )
    cart_count = Cart.objects.filter(user=request.user).count()
    return JsonResponse({'success': True, 'cart_count': cart_count})


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('item')
    total = sum(ci.get_total() for ci in cart_items)
    return render(request, 'fashion_app/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('item')
    return render(request, 'fashion_app/wishlist.html', {'wishlist_items': wishlist_items})


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    interactions = UserInteraction.objects.filter(user=request.user).select_related('item')

    if request.method == 'POST':
        profile.gender = request.POST.get('gender', '')
        profile.age = request.POST.get('age') or None
        profile.style_preference = request.POST.get('style_preference', '')
        profile.preferred_colors = request.POST.get('preferred_colors', '')
        profile.budget_min = float(request.POST.get('budget_min', 0) or 0)
        profile.budget_max = float(request.POST.get('budget_max', 10000) or 10000)
        profile.save()
        messages.success(request, "Profile updated!")
        _generate_recommendations(request.user)
        return redirect('profile')

    context = {
        'profile': profile,
        'interactions': interactions[:20],
        'liked_items': interactions.filter(interaction_type='like').count(),
        'viewed_items': interactions.filter(interaction_type='view').count(),
        'purchased_items': interactions.filter(interaction_type='purchase').count(),
    }
    return render(request, 'fashion_app/profile.html', context)


# ─── ML Training API ─────────────────────────────────────────────────────────

@login_required
def train_model_view(request):
    """Trigger ML model training (admin only in production)."""
    try:
        train_recommender()
        messages.success(request, "ML model trained successfully!")
    except Exception as e:
        messages.error(request, f"Training failed: {str(e)}")
    return redirect('recommendations')


# ─── Helper Functions ─────────────────────────────────────────────────────────

def _generate_recommendations(user):
    """Generate and save recommendations for a user."""
    try:
        recommender = get_recommender()

        if not recommender.is_fitted:
            train_recommender()

        # Get user's interactions
        interactions = UserInteraction.objects.filter(user=user)
        liked_ids = list(interactions.filter(
            interaction_type__in=['like', 'purchase', 'wishlist']
        ).values_list('item_id', flat=True))
        exclude_ids = list(interactions.filter(
            interaction_type='purchase'
        ).values_list('item_id', flat=True))

        recs = recommender.get_recommendations(
            user_id=user.id,
            liked_item_ids=liked_ids,
            top_n=24,
            exclude_ids=exclude_ids,
        )

        if not recs:
            # Fallback to popular items
            pop = recommender.get_popular_items(top_n=24)
            recs = pop

        # Save recommendations
        Recommendation.objects.filter(user=user).delete()
        for rec in recs:
            item = FashionItem.objects.filter(id=rec['id'], is_active=True).first()
            if item:
                Recommendation.objects.create(
                    user=user,
                    item=item,
                    score=rec['score'],
                    algorithm=rec.get('algorithm', 'hybrid'),
                )
    except Exception as e:
        print(f"[ML] Recommendation generation failed: {e}")
