#!/usr/bin/env bash
echo "Preparing EduPredict static assets for Vercel..."
if python3 -c "import django" 2>/dev/null; then
    python3 manage.py collectstatic --noinput --clear
fi
echo "Static build ready."
