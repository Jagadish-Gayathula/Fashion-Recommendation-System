from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('setup-profile/', views.setup_profile, name='setup_profile'),
    path('catalog/', views.catalog, name='catalog'),
    path('item/<int:item_id>/', views.item_detail, name='item_detail'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
    path('profile/', views.profile_view, name='profile'),
    path('cart/', views.cart_view, name='cart'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    # APIs
    path('api/like/<int:item_id>/', views.toggle_like, name='toggle_like'),
    path('api/wishlist/<int:item_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('api/cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('train-model/', views.train_model_view, name='train_model'),
]
