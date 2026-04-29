from dataclasses import dataclass


@dataclass
class UserProfile:
    favorite_genre: str
    favorite_mood: str
    target_energy: float  # 0.0 to 1.0
    likes_acoustic: bool

    def validate(self):
        """Validate profile fields. Raises ValueError on bad input."""
        if not (0.0 <= self.target_energy <= 1.0):
            raise ValueError(f"target_energy must be between 0.0 and 1.0, got {self.target_energy}")
        if not self.favorite_genre or not isinstance(self.favorite_genre, str):
            raise ValueError("favorite_genre must be a non-empty string")
        if not self.favorite_mood or not isinstance(self.favorite_mood, str):
            raise ValueError("favorite_mood must be a non-empty string")
