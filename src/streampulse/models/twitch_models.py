from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class TwitchStream(BaseModel):
    """A single live stream snapshot from the Twitch Helix API."""

    # --- Identity ---
    stream_id: str                  # Twitch's unique ID for this stream session
    user_id: str                    # Twitch's unique ID for the broadcaster
    user_name: str                  # Display name, e.g. "shroud"

    # --- Content ---
    game_id: str                    # Twitch's internal ID for the game/category
    game_name: str                  # Human-readable game name, e.g. "Fortnite"
    title: str                      # Stream title set by the broadcaster
    language: str                   # ISO 639-1 code, e.g. "en", "ko"
    tags: list[str] = Field(default_factory=list)  # Optional broadcaster-set tags

    # --- Metrics ---
    viewer_count: int               # Live viewer count at time of snapshot

    # --- Timestamps ---
    started_at: datetime            # When the stream went live (UTC, from Twitch)
    ingested_at: datetime = Field(default_factory=datetime.utcnow)  # When we collected it

    # --- Provenance ---
    platform: str = "twitch"        # Lets us union rows from different platforms later

    @property
    def stream_age_minutes(self) -> float:
        """How long the stream has been live at ingestion time."""
        return (self.ingested_at - self.started_at).total_seconds() / 60

    class Config:
        # Allow datetime objects from Twitch's ISO 8601 strings to be parsed automatically
        json_encoders = {datetime: lambda v: v.isoformat()}
