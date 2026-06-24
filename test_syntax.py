import sys
from unittest.mock import MagicMock
sys.modules['fastapi'] = MagicMock()
sys.modules['fastapi.security'] = MagicMock()
sys.modules['sqlmodel'] = MagicMock()
sys.modules['sqlalchemy'] = MagicMock()
sys.modules['langchain_core'] = MagicMock()
sys.modules['langchain_core.messages'] = MagicMock()
sys.modules['langchain_core.prompts'] = MagicMock()

import py_compile
py_compile.compile("backend/routers/aiagent/generic.py")
print("Compiled generic.py")
