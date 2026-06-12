import hashlib
import json
from pathlib import Path

from app.models import PublicUser, StoredUser, UserCreate


class AuthService:
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_path.exists():
            self.storage_path.write_text(
                json.dumps({"users": []}, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )

    def _load_users(self) -> list[StoredUser]:
        raw_data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        return [StoredUser.model_validate(item) for item in raw_data.get("users", [])]

    def _save_users(self, users: list[StoredUser]) -> None:
        payload = {"users": [user.model_dump(mode="json") for user in users]}
        self.storage_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def get_user(self, username: str) -> StoredUser | None:
        normalized_username = username.strip().lower()
        for user in self._load_users():
            if user.username.lower() == normalized_username:
                return user
        return None

    def register_user(self, payload: UserCreate) -> StoredUser:
        if self.get_user(payload.username):
            raise ValueError("Користувач із таким username уже існує.")

        users = self._load_users()
        new_user = StoredUser(
            username=payload.username,
            password_hash=self.hash_password(payload.password),
            role=payload.role,
            student_profile=payload.student_profile,
        )
        users.append(new_user)
        self._save_users(users)
        return new_user

    def authenticate_user(self, username: str, password: str) -> StoredUser | None:
        user = self.get_user(username)
        if user is None:
            return None
        if user.password_hash != self.hash_password(password):
            return None
        return user

    def list_users(self) -> list[PublicUser]:
        users = self._load_users()
        return [
            PublicUser(
                username=user.username,
                role=user.role,
                student_profile=user.student_profile,
            )
            for user in users
        ]
