import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

class MockModel:
    pass

sys.modules['sqlmodel'] = MagicMock()
sys.modules['sqlalchemy'] = MagicMock()
sys.modules['fastapi'] = MagicMock()

print("Mock env created successfully")
