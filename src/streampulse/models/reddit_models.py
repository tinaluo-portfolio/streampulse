from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


class RedditPost(BaseModel):
    """A single Reddit post (submission), normalised from PRAW's Submission object."""

    # --- Identity ---
    post_id: str                    # Reddit's base-36 ID, e.g. "abc123"
    subreddit: str                  # Subreddit name without r/, e.g. "Minecraft"
    author: str | None = None       # Username, or None if account was deleted

    # --- Content ---
    title: str                      # Post title (always present)
    body: str = ""                  # Self-text body (empty for link posts)
    url: str = ""                   # Link URL (or permalink for text posts)
    flair: str | None = None        # Optional tag, e.g. "News", "Discussion"
    is_text_post: bool = True       # True = selftext post, False = link post

    # --- Metrics ---
    score: int                      # Upvotes minus downvotes
    upvote_ratio: float             # Fraction upvoted, e.g. 0.94
    num_comments: int

    # --- Flags ---
    over_18: bool = False           # NSFW flag — useful for filtering

    # --- Timestamps ---
    created_utc: datetime           # When the post was submitted (UTC)
    ingested_at: datetime = Field(default_factory=datetime.utcnow)

    # --- Provenance ---
    platform: str = "reddit"

    @field_validator("created_utc", mode="before")
    @classmethod
    def parse_unix_timestamp(cls, v: float | datetime) -> datetime:
        """PRAW gives created_utc as a Unix float. Convert to a UTC datetime."""
        if isinstance(v, datetime):
            return v
        return datetime.fromtimestamp(v, tz=timezone.utc)

    @field_validator("body", mode="before")
    @classmethod
    def normalise_deleted_body(cls, v: str | None) -> str:
        """Reddit marks removed/deleted post bodies with these sentinel strings."""
        if v in (None, "[deleted]", "[removed]"):
            return ""
        return v

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
