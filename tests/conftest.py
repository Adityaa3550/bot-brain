import os
import sys

# Tests always use the offline chatbot, even if a real key is set on this computer.
os.environ["GEMINI_API_KEY"] = ""
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
