import json
import os

class IntentClassifier:
    def __init__(self):
        self.intents = []
        path = os.path.join(os.path.dirname(__file__), 'intents.json')
        if os.path.exists(path):
            with open(path, 'r') as f:
                self.intents = json.load(f)

    def classify(self, text: str) -> str:
        text_lower = text.lower()
        for item in self.intents:
            for p in item['patterns']:
                if p.lower() in text_lower:
                    return item['tag']
        return "UNKNOWN"
