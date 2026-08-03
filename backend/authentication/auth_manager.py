import json
import hashlib
from pathlib import Path


class AuthManager:

    def __init__(self):

        self.config = (
            Path(__file__).resolve().parents[2]
            / "config"
            / "admin.json"
        )

    def login(self, username, password):

        if not self.config.exists():
            return False

        with open(self.config, "r") as f:
            data = json.load(f)
            users = data['users']

        hashed = hashlib.sha256(password.encode()).hexdigest()

        return hashed == users[username]


auth_manager = AuthManager()