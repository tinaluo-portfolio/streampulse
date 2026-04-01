from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class YouTubeVideo(BaseModel):
    """A YouTube video's metadata and statistics, flattened from the API response."""

    # --- Identity ---
    video_id: str                   # YouTube's unique video ID, e.g. "dQw4w9WgXcQ"
    channel_id: str                 # The channel that uploaded it
    channel_title: str              # Human-readable channel name

    # --- Content ---
    title: str                      # Video title
    description: str = ""           # Video description (can be very long, sometimes empty)
    category_id: str = ""           # YouTube's numeric category ID (as string)
    tags: list[str] = Field(default_factory=list)  # Creator-set tags (often empty)

    # --- Metrics (all optional — YouTube can hide these) ---
    view_count: int | None = None
    like_count: int | None = None
    comment_count: int | None = None

    # --- Timestamps ---
    published_at: datetime          # When the video was published (UTC)
    ingested_at: datetime = Field(default_factory=datetime.utcnow)

    # --- Provenance ---
    platform: str = "youtube"

    # YouTube returns counts as strings ("1400000000") to avoid JSON precision loss.
    # These validators convert them to ints, and return None if the field is missing.
    @field_validator("view_count", "like_count", "comment_count", mode="before")
    @classmethod
    def parse_count(cls, v: str | int | None) -> int | None:
        if v is None:
            return None
        return int(v)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
