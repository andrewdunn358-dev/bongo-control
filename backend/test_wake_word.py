"""
Wake word matching tests. Run: python backend/test_wake_word.py

Covers the accept/reject decision only. How well Vosk hears the phrase
needs the real model and mic, so that part is checked on the Pi.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.voice_control_service import is_clear_command, wake_confidence  # noqa: E402


def heard(*words):
    return {"result": [{"word": w, "conf": c} for w, c in words]}


HEY_BONGO = "hey bongo"
assert wake_confidence(heard(("hey", 0.95), ("bongo", 0.9)), HEY_BONGO) == 0.9
# One weak word makes the whole phrase weak
assert wake_confidence(heard(("hey", 1.0), ("bongo", 0.4)), HEY_BONGO) == 0.4
# Found inside other speech, and the best of two attempts counts
assert wake_confidence(heard(("[unk]", 1.0), ("hey", 0.3), ("bongo", 0.3), ("hey", 0.9), ("bongo", 1.0)), HEY_BONGO) == 0.9
# Near misses and silence are not the wake phrase
for words in ([("they", 1.0), ("bongo", 1.0)], [("the", 1.0), ("bongo", 1.0)], [("hey", 1.0), ("[unk]", 1.0)], [("bongo", 1.0)], []):
    assert wake_confidence(heard(*words), HEY_BONGO) is None
assert wake_confidence({"text": ""}, HEY_BONGO) is None
assert wake_confidence(heard(("computer", 0.85)), "computer") == 0.85
# Relay commands: background speech must not pass as a command
assert is_clear_command(heard(("lights", 0.95), ("off", 1.0)))
assert not is_clear_command(heard(("lights", 0.95), ("off", 0.5)))
assert not is_clear_command(heard(("[unk]", 1.0), ("lights", 1.0), ("off", 1.0)))
assert not is_clear_command({"text": "lights off"})
print("wake word: all passed")
