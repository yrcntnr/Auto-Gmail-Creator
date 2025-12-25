import random
import os

class CaptionSpinner:
    def __init__(self, templates_file):
        self.templates = self._load_templates(templates_file)
        self.emojis = ["😀", "🔥", "🚀", "💡", "😂", "✨", "❤️", "👍"]
        self.hashtags = ["#tiktok", "#viral", "#trending", "#fyp", "#foryou", "#funny", "#video"]

    def _load_templates(self, filepath):
        if not os.path.exists(filepath):
            return ["Check this out! {hashtag}"]
        with open(filepath, 'r') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]

    def get_caption(self):
        template = random.choice(self.templates)

        # Replace placeholders
        while "{emoji}" in template:
            template = template.replace("{emoji}", random.choice(self.emojis), 1)

        while "{hashtag}" in template:
            template = template.replace("{hashtag}", random.choice(self.hashtags), 1)

        return template
