# scripts/create_table.py

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.models import Base
from app.db import engine

Base.metadata.create_all(bind=engine)

print("✅ Tables created!")