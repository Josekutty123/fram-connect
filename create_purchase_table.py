import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'openmarket.settings')
django.setup()

from django.db import connection
from market.models import Purchase

with connection.schema_editor() as schema_editor:
    schema_editor.create_model(Purchase)
print("Purchase table created successfully")
