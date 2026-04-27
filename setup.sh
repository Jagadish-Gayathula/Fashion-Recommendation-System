#!/bin/bash
# ============================================================
# FashionAI – Django ML Fashion Recommender Setup Script
# ============================================================

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║         FashionAI ML Setup Script          ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Check Python
python3 --version || { echo "❌ Python 3 is required!"; exit 1; }

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations fashion_app
python manage.py migrate

# Create superuser
echo ""
echo "👤 Creating admin superuser..."
python manage.py createsuperuser --username admin --email admin@fashionai.com --noinput 2>/dev/null || true
python -c "
import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'fashion_recommender.settings'
django.setup()
from django.contrib.auth.models import User
u = User.objects.filter(username='admin').first()
if u:
    u.set_password('admin123')
    u.is_superuser = True
    u.is_staff = True
    u.save()
    print('  ✅ Admin: admin / admin123')
"

# Seed data
echo ""
echo "🌱 Seeding fashion data and training ML model..."
python seed_data.py

# Collect static
echo ""
echo "📂 Collecting static files..."
python manage.py collectstatic --noinput 2>/dev/null || true

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║            Setup Complete! 🎉              ║"
echo "╚════════════════════════════════════════════╝"
echo ""
echo "🚀 Start the server:"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "🌐 Then open: http://127.0.0.1:8000"
echo ""
echo "📋 Demo Accounts:"
echo "   alice / demo1234  (Women's fashion)"
echo "   bob / demo1234    (Men's fashion)"
echo "   carol / demo1234  (Ethnic & Boho)"
echo "   admin / admin123  (Admin panel)"
echo ""
echo "🔗 Admin panel: http://127.0.0.1:8000/admin"
echo ""
