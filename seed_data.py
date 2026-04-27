"""
Seed script: populates the database with fashion items, categories,
demo users, interactions, and trains the ML model.
Run: python seed_data.py
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fashion_recommender.settings')
django.setup()

from fashion_app.models import (
    Category, FashionItem, UserInteraction,
    UserProfile, ITEM_IMAGE_MAP, CATEGORY_IMAGE_MAP
)
from django.contrib.auth.models import User
from ml_models.recommender import train_recommender


CATEGORIES = [
    ("Tops",        "T-shirts, shirts, blouses, sweaters"),
    ("Bottoms",     "Jeans, trousers, skirts, shorts"),
    ("Dresses",     "Casual, formal, and evening dresses"),
    ("Outerwear",   "Jackets, coats, and blazers"),
    ("Footwear",    "Shoes, boots, sneakers, and sandals"),
    ("Accessories", "Bags, scarves, hats, and jewelry"),
    ("Activewear",  "Gym wear and sports clothing"),
    ("Ethnic Wear", "Traditional and ethnic clothing"),
]

# name, category, description, price, gender, season, occasion, color, brand, rating, rating_count, tags
FASHION_ITEMS = [
    # Tops
    ("Classic White Oxford Shirt",  "Tops",       "A timeless crisp white Oxford shirt perfect for formal and smart-casual looks.", 2499, "M", "all",    "work",   "white",      "Arrow",             4.5, 234, "formal,shirt,classic,white,cotton"),
    ("Floral Blouse",               "Tops",       "Lightweight floral print blouse with flutter sleeves. Great for brunch or casual outings.", 1299, "W", "spring", "casual", "multicolor", "W&B",               4.3, 189, "floral,casual,spring,feminine,blouse"),
    ("Striped Breton Top",          "Tops",       "Classic navy and white striped Breton top, a wardrobe staple.", 999, "U", "spring", "casual", "navy",       "Zara",              4.6, 312, "stripes,casual,breton,classic,navy"),
    ("Graphic Tee – City Vibes",    "Tops",       "Cool urban graphic print on premium cotton. Oversized fit.", 799, "U", "summer", "casual", "black",      "H&M",               4.2, 456, "graphic,tee,urban,casual,oversized"),
    ("Silk Cami Top",               "Tops",       "Elegant silk-feel camisole with lace trim. Perfect for layering or evening looks.", 1799, "W", "summer", "party",  "nude",       "Marks & Spencer",   4.4, 167, "silk,elegant,party,cami,feminine"),
    ("Cable Knit Sweater",          "Tops",       "Cozy cable knit sweater in warm oatmeal. A winter essential.", 2199, "U", "winter", "casual", "oatmeal",    "GAP",               4.7, 289, "knit,sweater,cozy,winter,warm"),
    ("Denim Shirt",                 "Tops",       "Classic chambray denim shirt, versatile for layering or solo wear.", 1499, "M", "all",    "casual", "denim blue", "Levi's",            4.5, 198, "denim,shirt,casual,versatile,layering"),
    ("Crop Top – Ribbed",           "Tops",       "Stretchy ribbed crop top. Pairs perfectly with high-waist bottoms.", 699, "W", "summer", "casual", "sage green", "Bershka",           4.3, 378, "crop,ribbed,summer,trendy,streetwear"),
    # Bottoms
    ("Slim Fit Chinos",             "Bottoms",    "Smart slim fit chinos in classic khaki. Office-ready and weekend-friendly.", 2299, "M", "all",    "work",   "khaki",      "Dockers",           4.6, 267, "chinos,slim,smart,office,khaki"),
    ("High Waist Skinny Jeans",     "Bottoms",    "Figure-flattering high-waist skinny jeans with stretch comfort.", 2799, "W", "all",    "casual", "dark blue",  "Levi's",            4.7, 534, "jeans,skinny,high-waist,denim,casual"),
    ("Pleated Midi Skirt",          "Bottoms",    "Elegant pleated midi skirt in dusty rose. A feminine wardrobe must-have.", 1899, "W", "spring", "casual", "dusty rose", "Mango",             4.4, 213, "skirt,midi,pleated,elegant,feminine"),
    ("Cargo Joggers",               "Bottoms",    "Relaxed cargo joggers with multiple pockets. Streetwear staple.", 1599, "U", "all",    "casual", "olive",      "Nike",              4.3, 345, "cargo,joggers,streetwear,casual,comfortable"),
    ("Wide Leg Trousers",           "Bottoms",    "Flowy wide-leg trousers in linen blend. Effortlessly chic for any occasion.", 2099, "W", "summer", "work",   "white",      "Massimo Dutti",     4.5, 178, "wide-leg,trousers,linen,chic,summer"),
    ("Denim Shorts",                "Bottoms",    "Classic distressed denim cut-offs. Summer essential.", 999, "U", "summer", "casual", "light blue", "Zara",              4.2, 289, "denim,shorts,summer,casual,distressed"),
    ("Tailored Suit Trousers",      "Bottoms",    "Sharp tailored trousers for formal occasions. Slim silhouette.", 3299, "M", "all",    "formal", "charcoal",   "Raymond",           4.6, 145, "tailored,formal,suit,trousers,smart"),
    ("Maxi Skirt – Boho Print",     "Bottoms",    "Flowy boho print maxi skirt. Perfect for the free spirit.", 1699, "W", "summer", "casual", "multicolor", "Global Desi",       4.3, 234, "boho,maxi,skirt,flowy,summer"),
    # Dresses
    ("Little Black Dress",          "Dresses",    "Timeless LBD in ponte fabric. Fits every occasion perfectly.", 3499, "W", "all",    "party",  "black",      "DKNY",              4.8, 567, "LBD,party,classic,elegant,black"),
    ("Floral Wrap Dress",           "Dresses",    "Feminine wrap dress in vibrant floral print. Great for day-to-night transitions.", 1899, "W", "spring", "casual", "floral",     "Anthropologie",     4.6, 412, "wrap,floral,feminine,casual,summer"),
    ("Shirt Dress",                 "Dresses",    "Smart shirt dress in chambray. Office-appropriate and stylish.", 2499, "W", "all",    "work",   "light blue", "Tommy Hilfiger",    4.5, 198, "shirt-dress,work,smart,casual,chambray"),
    ("Maxi Beach Dress",            "Dresses",    "Breezy maxi dress in tropical print. Your beach vacation essential.", 1799, "W", "summer", "beach",  "coral",      "Seafolly",          4.4, 267, "maxi,beach,summer,tropical,vacation"),
    ("Evening Gown",                "Dresses",    "Stunning floor-length evening gown with embellishments. For special occasions.", 8999, "W", "all",    "party",  "emerald green","Shein",            4.3, 156, "gown,evening,formal,elegant,special"),
    ("Sundress",                    "Dresses",    "Light cotton sundress with spaghetti straps. Casual summer comfort.", 1299, "W", "summer", "casual", "yellow",     "H&M",               4.5, 389, "sundress,summer,casual,cotton,light"),
    ("Spring Formal Dress",         "Dresses",    "Elegant A-line dress perfect for formal spring occasions. Knee-length with flutter sleeves.", 1799, "W", "spring", "formal", "pastel pink",  "Marks & Spencer",   4.5, 201, "formal,dress,spring,elegant,A-line"),
    ("Boho Maxi Dress",             "Dresses",    "Flowy bohemian maxi dress with embroidery. Perfect for outdoor events.", 1599, "W", "spring", "casual", "multicolor",  "Global Desi",       4.4, 178, "boho,maxi,dress,spring,flowy,embroidery"),
    ("Cocktail Dress",              "Dresses",    "Sophisticated short cocktail dress in royal blue. Office parties and events.", 2799, "W", "all",    "party",  "royal blue",   "Vero Moda",         4.6, 312, "cocktail,dress,party,formal,elegant"),
    ("Bodycon Dress",               "Dresses",    "Sleek bodycon midi dress with ruched sides. Flattering and chic.", 1499, "W", "all",    "party",  "burgundy",     "Zara",              4.3, 267, "bodycon,midi,party,chic,fitted"),
    ("Summer Slip Dress",           "Dresses",    "Minimalist slip dress in satin finish. Versatile for day or night.", 999,  "W", "summer", "casual", "white",        "H&M",               4.4, 345, "slip,dress,summer,minimal,satin"),
    ("Linen Shirt Dress",           "Dresses",    "Relaxed linen shirt dress in sage. Breezy and effortless.", 1299, "W", "spring", "casual", "sage",         "Mango",             4.5, 234, "linen,shirt-dress,spring,casual,breezy"),
    ("Printed Wrap Dress",          "Dresses",    "Geometric print wrap dress. Transition from work to evening easily.", 1799, "W", "all",    "work",   "geometric",    "Tommy Hilfiger",    4.4, 189, "wrap,print,work,dress,versatile"),
    # Outerwear
    ("Leather Biker Jacket",        "Outerwear",  "Classic faux leather biker jacket. Edgy and timeless.", 4999, "U", "fall",   "casual", "black",      "Zara",              4.7, 345, "leather,biker,jacket,edgy,cool"),
    ("Wool Overcoat",               "Outerwear",  "Sophisticated wool overcoat in camel. Luxurious winter essential.", 7999, "U", "winter", "formal", "camel",      "Marks & Spencer",   4.8, 189, "wool,overcoat,formal,luxury,winter"),
    ("Denim Jacket",                "Outerwear",  "Classic blue denim jacket. Versatile layering piece for any season.", 2499, "U", "all",    "casual", "denim blue", "Levi's",            4.6, 478, "denim,jacket,casual,classic,versatile"),
    ("Puffer Jacket",               "Outerwear",  "Warm and light puffer jacket with water-resistant finish.", 3999, "U", "winter", "casual", "red",        "The North Face",    4.7, 267, "puffer,jacket,winter,warm,outdoor"),
    ("Blazer – Double Breasted",    "Outerwear",  "Sharp double-breasted blazer for a polished look.", 5499, "U", "all",    "formal", "navy",       "Arrow",             4.5, 134, "blazer,formal,double-breasted,smart,navy"),
    ("Trench Coat",                 "Outerwear",  "Classic khaki trench coat. A timeless investment piece.", 6999, "U", "fall",   "work",   "khaki",      "Burberry-inspired", 4.8, 234, "trench,coat,classic,work,elegant"),
    # Footwear
    ("White Sneakers",              "Footwear",   "Clean minimalist white leather sneakers. Goes with everything.", 3499, "U", "all",    "casual", "white",      "Adidas",            4.8, 678, "sneakers,white,casual,minimalist,classic"),
    ("Ankle Boots",                 "Footwear",   "Sleek black ankle boots with block heel. Day-to-night versatile.", 4499, "W", "fall",   "casual", "black",      "Steve Madden",      4.6, 345, "boots,ankle,block-heel,versatile,black"),
    ("Oxford Shoes",                "Footwear",   "Classic tan Oxford brogues. Smart casual perfection.", 5499, "M", "all",    "work",   "tan",        "Clarks",            4.7, 189, "oxford,brogues,formal,smart,classic"),
    ("Strappy Sandals",             "Footwear",   "Gold strappy heeled sandals for party nights.", 2999, "W", "summer", "party",  "gold",       "Aldo",              4.4, 234, "sandals,strappy,heels,party,gold"),
    ("Running Shoes",               "Footwear",   "High-performance running shoes with cushioned sole.", 6999, "U", "all",    "sports", "blue",       "Nike",              4.9, 567, "running,sports,athletic,performance,shoes"),
    ("Loafers",                     "Footwear",   "Slip-on leather loafers in rich cognac. Smart casual staple.", 4999, "U", "all",    "work",   "cognac",     "Clarks",            4.6, 256, "loafers,smart,casual,leather,slip-on"),
    # Accessories
    ("Leather Tote Bag",            "Accessories","Spacious vegan leather tote. Work and weekend ready.", 2999, "W", "all",    "work",   "tan",        "Charles & Keith",   4.7, 389, "tote,bag,leather,work,spacious"),
    ("Silk Scarf",                  "Accessories","Luxurious printed silk scarf. Style it a hundred ways.", 1499, "W", "all",    "casual", "multicolor", "Zara",              4.5, 234, "scarf,silk,accessories,style,luxury"),
    ("Baseball Cap",                "Accessories","Embroidered cotton baseball cap. Sporty and stylish.", 799, "U", "all",    "casual", "black",      "Nike",              4.4, 456, "cap,baseball,sporty,casual,hat"),
    ("Statement Sunglasses",        "Accessories","Retro-inspired oversized sunglasses with UV protection.", 1999, "U", "summer", "casual", "tortoise",   "Quay",              4.6, 312, "sunglasses,retro,UV,summer,statement"),
    ("Minimalist Watch",            "Accessories","Elegant minimalist watch with leather strap.", 4999, "U", "all",    "work",   "silver",     "Daniel Wellington", 4.7, 456, "watch,minimalist,elegant,classic,leather"),
    # Activewear
    ("Yoga Pants – High Waist",     "Activewear", "Buttery soft high-waist yoga pants with tummy control.", 2299, "W", "all",    "sports", "black",      "Lululemon",         4.9, 789, "yoga,pants,activewear,high-waist,soft"),
    ("Sports Bra",                  "Activewear", "Medium-impact sports bra with stylish cutout back.", 1499, "W", "all",    "sports", "purple",     "Under Armour",      4.6, 456, "sports-bra,gym,activewear,workout,medium-impact"),
    ("Compression Shorts",          "Activewear", "Performance compression shorts for intense workouts.", 1299, "M", "all",    "sports", "black",      "Nike",              4.7, 345, "compression,shorts,gym,performance,sports"),
    ("Track Suit",                  "Activewear", "Matching track suit set. Comfort meets style.", 3999, "U", "all",    "sports", "grey",       "Adidas",            4.5, 267, "tracksuit,matching-set,sports,comfortable,active"),
    # Ethnic Wear
    ("Kurta – Block Print",         "Ethnic Wear","Hand block printed cotton kurta. Casual ethnic elegance.", 1299, "M", "all",    "casual", "indigo",     "Fabindia",          4.6, 345, "kurta,ethnic,block-print,cotton,casual"),
    ("Anarkali Suit",               "Ethnic Wear","Elegant embroidered Anarkali suit for festive occasions.", 4999, "W", "all",    "party",  "red",        "Biba",              4.7, 234, "anarkali,ethnic,festive,embroidered,elegant"),
    ("Saree – Banarasi Silk",       "Ethnic Wear","Gorgeous Banarasi silk saree with golden zari border.", 8999, "W", "all",    "formal", "maroon",     "Nalli",             4.8, 156, "saree,banarasi,silk,formal,traditional"),
    ("Sherwani",                    "Ethnic Wear","Royal embroidered sherwani for weddings and celebrations.", 12999, "M", "all",  "formal", "cream",      "Manyavar",          4.8, 189, "sherwani,ethnic,wedding,royal,embroidered"),
]


def seed():
    print("\n🌱 Seeding FashionAI database...\n")

    # ── Categories ──
    cat_objects = {}
    for name, desc in CATEGORIES:
        cat, created = Category.objects.get_or_create(name=name, defaults={'description': desc})
        cat_objects[name] = cat
    print(f"  ✅ {len(cat_objects)} categories ready")

    # ── Fashion Items ──
    created_count = 0
    updated_count = 0
    for row in FASHION_ITEMS:
        name, cat_name, desc, price, gender, season, occasion, color, brand, rating, rating_count, tags = row
        cat = cat_objects.get(cat_name)
        if not cat:
            continue

        # Resolve image URL at seed time
        image_url = (
            ITEM_IMAGE_MAP.get(name) or
            CATEGORY_IMAGE_MAP.get(cat_name) or
            f"https://placehold.co/400x500/1a1a1a/c9a96e?text={name[:12].replace(' ', '+')}"
        )

        item, created = FashionItem.objects.update_or_create(
            name=name,
            defaults={
                'category':     cat,
                'description':  desc,
                'price':        price,
                'gender':       gender,
                'season':       season,
                'occasion':     occasion,
                'color':        color,
                'brand':        brand,
                'rating':       rating,
                'rating_count': rating_count,
                'tags':         tags,
                'image_url':    image_url,
                'is_active':    True,
            }
        )
        if created:
            created_count += 1
        else:
            updated_count += 1

    print(f"  ✅ {created_count} items created, {updated_count} items updated")

    # ── Demo users ──
    demo_accounts = [
        ('alice', 'alice@demo.com', 'demo1234'),
        ('bob',   'bob@demo.com',   'demo1234'),
        ('carol', 'carol@demo.com', 'demo1234'),
    ]
    demo_users = []
    for uname, email, pwd in demo_accounts:
        user, created = User.objects.get_or_create(username=uname, defaults={'email': email})
        user.set_password(pwd)
        user.save()
        UserProfile.objects.get_or_create(user=user)
        demo_users.append(user)

    alice, bob, carol = demo_users

    # ── Seed interactions (simulate user behaviour) ──
    interactions = [
        # Alice — Women's fashion / activewear
        (alice, "High Waist Skinny Jeans",  'like'),
        (alice, "Floral Wrap Dress",         'like'),
        (alice, "Yoga Pants – High Waist",   'like'),
        (alice, "Leather Tote Bag",          'wishlist'),
        (alice, "Little Black Dress",        'view'),
        (alice, "Ankle Boots",               'view'),
        (alice, "Sports Bra",                'cart'),
        (alice, "Pleated Midi Skirt",        'like'),
        # Bob — Men's / formal
        (bob,   "Classic White Oxford Shirt",'like'),
        (bob,   "Slim Fit Chinos",           'like'),
        (bob,   "White Sneakers",            'like'),
        (bob,   "Leather Biker Jacket",      'view'),
        (bob,   "Oxford Shoes",              'purchase'),
        (bob,   "Tailored Suit Trousers",    'like'),
        (bob,   "Minimalist Watch",          'wishlist'),
        # Carol — Ethnic / boho
        (carol, "Anarkali Suit",             'like'),
        (carol, "Maxi Skirt – Boho Print",   'like'),
        (carol, "Silk Scarf",                'wishlist'),
        (carol, "Saree – Banarasi Silk",     'view'),
        (carol, "Kurta – Block Print",       'like'),
        (carol, "Sundress",                  'view'),
    ]

    inter_count = 0
    for user, item_name, itype in interactions:
        item = FashionItem.objects.filter(name=item_name).first()
        if item:
            UserInteraction.objects.get_or_create(
                user=user, item=item, interaction_type=itype
            )
            inter_count += 1

    print(f"  ✅ {inter_count} user interactions seeded")
    print(f"  ✅ Demo users: alice, bob, carol (password: demo1234)")

    # ── Train ML model ──
    print("\n  🤖 Training ML recommender (Content-Based + Collaborative Filtering + SVD)…")
    try:
        train_recommender()
        print("  ✅ ML model trained successfully!")
    except Exception as e:
        print(f"  ⚠️  ML training note: {e}")
        print("     (Run 'python manage.py runserver' then visit /train-model/ to train)")

    print("\n✨ Seeding complete!\n")
    print("━" * 50)
    print("📋 Demo Credentials:")
    print("   alice  / demo1234  (Women's fashion)")
    print("   bob    / demo1234  (Men's fashion)")
    print("   carol  / demo1234  (Ethnic & Boho)")
    print("━" * 50)
    print("🌐 Run: python manage.py runserver")
    print("🔗 Open: http://127.0.0.1:8000\n")


if __name__ == '__main__':
    seed()
