import os
import subprocess
import sys

# Ensure Django environment is configured
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edupredict.settings")

# Prepare static files and database migrations
subprocess.run([sys.executable, "manage.py", "collectstatic", "--noinput"], check=False)
subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], check=False)

# Hugging Face Spaces listens on port 7860
port = int(os.environ.get("PORT", 7860))

# Launch Gunicorn server
subprocess.run([
    sys.executable, "-m", "gunicorn",
    "edupredict.wsgi:application",
    "--bind", f"0.0.0.0:{port}",
    "--workers", "1",
    "--threads", "4",
    "--timeout", "120"
])
