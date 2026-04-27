from django.contrib import admin
from .models import FashionItem, Category, UserProfile, UserInteraction, Recommendation, Cart, Wishlist


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(FashionItem)
class FashionItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'gender', 'season', 'occasion', 'rating', 'is_active']
    list_filter = ['category', 'gender', 'season', 'occasion', 'is_active']
    search_fields = ['name', 'brand', 'tags']
    list_editable = ['price', 'is_active']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'gender', 'age', 'style_preference']


@admin.register(UserInteraction)
class UserInteractionAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'interaction_type', 'timestamp']
    list_filter = ['interaction_type']


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'score', 'algorithm', 'created_at']


admin.site.register(Cart)
admin.site.register(Wishlist)
