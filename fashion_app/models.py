from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# Curated Unsplash image URLs per item name
ITEM_IMAGE_MAP = {
    "Classic White Oxford Shirt":   "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400&h=500&fit=crop",
    "Floral Blouse":                "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=400&h=500&fit=crop",
    "Striped Breton Top":           "https://images.unsplash.com/photo-1562157873-818bc0726f68?w=400&h=500&fit=crop",
    "Graphic Tee – City Vibes":     "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=400&h=500&fit=crop",
    "Silk Cami Top":                "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=400&h=500&fit=crop",
    "Cable Knit Sweater":           "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=400&h=500&fit=crop",
    "Denim Shirt":                  "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=400&h=500&fit=crop",
    "Crop Top – Ribbed":            "https://images.unsplash.com/photo-1548549557-dbe9946621da?w=400&h=500&fit=crop",
    "Slim Fit Chinos":              "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=400&h=500&fit=crop",
    "High Waist Skinny Jeans":      "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=400&h=500&fit=crop",
    "Pleated Midi Skirt":           "https://images.unsplash.com/photo-1583496661160-fb5886a773c5?w=400&h=500&fit=crop",
    "Cargo Joggers":                "https://images.unsplash.com/photo-1552902865-b72c031ac5ea?w=400&h=500&fit=crop",
    "Wide Leg Trousers":            "https://images.unsplash.com/photo-1594938298603-c8148c4b4a3c?w=400&h=500&fit=crop",
    "Denim Shorts":                 "https://images.unsplash.com/photo-1591195853828-11db59a44f43?w=400&h=500&fit=crop",
    "Tailored Suit Trousers":       "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=400&h=500&fit=crop",
    "Maxi Skirt – Boho Print":      "https://images.unsplash.com/photo-1577900232427-18219b9166a0?w=400&h=500&fit=crop",
    "Little Black Dress":           "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400&h=500&fit=crop",
    "Floral Wrap Dress":            "https://images.unsplash.com/photo-1612336307429-8a898d10e223?w=400&h=500&fit=crop",
    "Shirt Dress":                  "https://images.unsplash.com/photo-1585487000160-6ebcfceb0d03?w=400&h=500&fit=crop",
    "Maxi Beach Dress":             "https://images.unsplash.com/photo-1502716119720-b23a93e5fe0b?w=400&h=500&fit=crop",
    "Evening Gown":                 "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=400&h=500&fit=crop",
    "Sundress":                     "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=400&h=500&fit=crop",
    "Spring Formal Dress":          "https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?w=400&h=500&fit=crop",
    "Boho Maxi Dress":              "https://images.unsplash.com/photo-1529374255404-311a2a4f1fd9?w=400&h=500&fit=crop",
    "Cocktail Dress":               "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=400&h=500&fit=crop",
    "Bodycon Dress":                "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400&h=500&fit=crop",
    "Summer Slip Dress":            "https://images.unsplash.com/photo-1502716119720-b23a93e5fe0b?w=400&h=500&fit=crop",
    "Linen Shirt Dress":            "https://images.unsplash.com/photo-1585487000160-6ebcfceb0d03?w=400&h=500&fit=crop",
    "Printed Wrap Dress":           "https://images.unsplash.com/photo-1612336307429-8a898d10e223?w=400&h=500&fit=crop",
    "Leather Biker Jacket":         "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400&h=500&fit=crop",
    "Wool Overcoat":                "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=400&h=500&fit=crop",
    "Denim Jacket":                 "https://images.unsplash.com/photo-1548126032-079a0fb0099d?w=400&h=500&fit=crop",
    "Puffer Jacket":                "https://images.unsplash.com/photo-1544923246-77307dd654cb?w=400&h=500&fit=crop",
    "Blazer – Double Breasted":     "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&h=500&fit=crop",
    "Trench Coat":                  "https://images.unsplash.com/photo-1520975916090-f41a29d7e4ba?w=400&h=500&fit=crop",
    "White Sneakers":               "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=500&fit=crop",
    "Ankle Boots":                  "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=400&h=500&fit=crop",
    "Oxford Shoes":                 "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=400&h=500&fit=crop",
    "Strappy Sandals":              "https://images.unsplash.com/photo-1561861422-a549073e547a?w=400&h=500&fit=crop",
    "Running Shoes":                "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=500&fit=crop",
    "Loafers":                      "https://images.unsplash.com/photo-1614252234519-89698e7f5b8e?w=400&h=500&fit=crop",
    "Leather Tote Bag":             "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=400&h=500&fit=crop",
    "Silk Scarf":                   "https://images.unsplash.com/photo-1601924994987-69e26d50dc26?w=400&h=500&fit=crop",
    "Baseball Cap":                 "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=400&h=500&fit=crop",
    "Statement Sunglasses":         "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=400&h=500&fit=crop",
    "Minimalist Watch":             "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=500&fit=crop",
    "Yoga Pants – High Waist":      "https://images.unsplash.com/photo-1506629082955-511b1aa562c8?w=400&h=500&fit=crop",
    "Sports Bra":                   "https://images.unsplash.com/photo-1571945192236-3b5a5c2a0a3f?w=400&h=500&fit=crop",
    "Compression Shorts":           "https://images.unsplash.com/photo-1539185441755-769473a23570?w=400&h=500&fit=crop",
    "Track Suit":                   "https://images.unsplash.com/photo-1483721310020-03333e577078?w=400&h=500&fit=crop",
    "Kurta – Block Print":          "https://images.unsplash.com/photo-1583391733956-3750e0ff4e8b?w=400&h=500&fit=crop",
    "Anarkali Suit":                "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400&h=500&fit=crop",
    "Saree – Banarasi Silk":        "https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?w=400&h=500&fit=crop",
    "Sherwani":                     "https://images.unsplash.com/photo-1610449248607-0bc7c7fc46b2?w=400&h=500&fit=crop",
}

CATEGORY_IMAGE_MAP = {
    "Tops":        "https://images.unsplash.com/photo-1562157873-818bc0726f68?w=400&h=500&fit=crop",
    "Bottoms":     "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=400&h=500&fit=crop",
    "Dresses":     "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400&h=500&fit=crop",
    "Outerwear":   "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400&h=500&fit=crop",
    "Footwear":    "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=500&fit=crop",
    "Accessories": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=400&h=500&fit=crop",
    "Activewear":  "https://images.unsplash.com/photo-1506629082955-511b1aa562c8?w=400&h=500&fit=crop",
    "Ethnic Wear": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400&h=500&fit=crop",
}


class FashionItem(models.Model):
    GENDER_CHOICES = [
        ('M', 'Men'),
        ('W', 'Women'),
        ('U', 'Unisex'),
        ('K', 'Kids'),
    ]
    SEASON_CHOICES = [
        ('spring', 'Spring'),
        ('summer', 'Summer'),
        ('fall',   'Fall'),
        ('winter', 'Winter'),
        ('all',    'All Seasons'),
    ]
    OCCASION_CHOICES = [
        ('casual',  'Casual'),
        ('formal',  'Formal'),
        ('sports',  'Sports'),
        ('party',   'Party'),
        ('work',    'Work'),
        ('beach',   'Beach'),
    ]

    name         = models.CharField(max_length=200)
    category     = models.ForeignKey(Category, on_delete=models.CASCADE)
    description  = models.TextField()
    price        = models.DecimalField(max_digits=10, decimal_places=2)
    image        = models.ImageField(upload_to='fashion_items/', blank=True, null=True)
    image_url    = models.URLField(max_length=500, blank=True)
    gender       = models.CharField(max_length=1, choices=GENDER_CHOICES, default='U')
    season       = models.CharField(max_length=10, choices=SEASON_CHOICES, default='all')
    occasion     = models.CharField(max_length=10, choices=OCCASION_CHOICES, default='casual')
    color        = models.CharField(max_length=50, default='mixed')
    brand        = models.CharField(max_length=100, blank=True)
    rating       = models.FloatField(default=0.0)
    rating_count = models.IntegerField(default=0)
    tags         = models.CharField(max_length=500, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    is_active    = models.BooleanField(default=True)
    stock        = models.IntegerField(default=100)

    def __str__(self):
        return self.name

    def get_tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def get_image_url(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        if self.name in ITEM_IMAGE_MAP:
            return ITEM_IMAGE_MAP[self.name]
        try:
            cat_name = self.category.name
            if cat_name in CATEGORY_IMAGE_MAP:
                return CATEGORY_IMAGE_MAP[cat_name]
        except Exception:
            pass
        safe = self.name[:14].replace(' ', '+')
        return f"https://placehold.co/400x500/1a1a1a/c9a96e?text={safe}"

    def get_star_range(self):
        """Return list of booleans for 5 stars (True = filled)."""
        r = round(self.rating)
        return [i <= r for i in range(1, 6)]


class UserProfile(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    STYLE_CHOICES = [
        ('casual',     'Casual'),
        ('formal',     'Formal'),
        ('sporty',     'Sporty'),
        ('bohemian',   'Bohemian'),
        ('minimalist', 'Minimalist'),
        ('trendy',     'Trendy'),
        ('classic',    'Classic'),
    ]

    user               = models.OneToOneField(User, on_delete=models.CASCADE)
    gender             = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    age                = models.IntegerField(null=True, blank=True)
    style_preference   = models.CharField(max_length=20, choices=STYLE_CHOICES, blank=True)
    preferred_colors   = models.CharField(max_length=200, blank=True)
    budget_min         = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    budget_max         = models.DecimalField(max_digits=10, decimal_places=2, default=10000)
    preferred_occasions = models.CharField(max_length=200, blank=True)
    avatar             = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at         = models.DateTimeField(auto_now_add=True)
    updated_at         = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


class UserInteraction(models.Model):
    INTERACTION_TYPES = [
        ('view',     'Viewed'),
        ('like',     'Liked'),
        ('purchase', 'Purchased'),
        ('cart',     'Added to Cart'),
        ('wishlist', 'Added to Wishlist'),
        ('dislike',  'Disliked'),
    ]

    user             = models.ForeignKey(User, on_delete=models.CASCADE)
    item             = models.ForeignKey(FashionItem, on_delete=models.CASCADE)
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    rating           = models.IntegerField(null=True, blank=True)
    timestamp        = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} {self.interaction_type} {self.item.name}"


class Recommendation(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE)
    item      = models.ForeignKey(FashionItem, on_delete=models.CASCADE)
    score     = models.FloatField(default=0.0)
    algorithm = models.CharField(max_length=50, default='hybrid')
    created_at = models.DateTimeField(auto_now_add=True)
    is_shown  = models.BooleanField(default=False)

    class Meta:
        ordering = ['-score']

    def __str__(self):
        return f"Rec for {self.user.username}: {self.item.name} ({self.score:.2f})"


class Cart(models.Model):
    user     = models.ForeignKey(User, on_delete=models.CASCADE)
    item     = models.ForeignKey(FashionItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'item')

    def get_total(self):
        return self.item.price * self.quantity


class Wishlist(models.Model):
    user     = models.ForeignKey(User, on_delete=models.CASCADE)
    item     = models.ForeignKey(FashionItem, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'item')
