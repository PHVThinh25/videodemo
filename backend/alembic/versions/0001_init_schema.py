from alembic import op
import sqlalchemy as sa

# Revision identifiers, used by Alembic.
revision = "0001_init_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ===== users =====
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String, nullable=False),
        sa.Column("email", sa.String, nullable=False),
        sa.Column("hashed_password", sa.String, nullable=False),
        sa.Column("full_name", sa.String, nullable=True),
        sa.Column("is_active", sa.Boolean, server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("username", name="uq_users_username"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_username", "users", ["username"])
    op.create_index("ix_users_email", "users", ["email"])

    # ===== roles / user_roles =====
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("permissions", sa.JSON, nullable=True),
        sa.UniqueConstraint("name", name="uq_roles_name"),
    )
    op.create_index("ix_roles_name", "roles", ["name"])

    op.create_table(
        "user_roles",
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", sa.Integer, sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.UniqueConstraint("user_id", "role_id", name="uq_user_role"),
    )

    # ===== channels (điểm đến đăng bài cho đa nền tảng) =====
    op.create_table(
        "channels",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("platform", sa.String(20), nullable=False),
        sa.Column("external_id", sa.String(120), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("username", sa.String(255), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("access_token", sa.Text, nullable=True),
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean, server_default=sa.text("true"), nullable=False),
        sa.Column("owner_user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("metadata", sa.JSON, nullable=True),
        sa.Column("source_ref_table", sa.String(50), nullable=True),
        sa.Column("source_ref_id", sa.Integer, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("platform", "external_id", name="uq_channels_platform_external"),
    )
    op.create_index("ix_channels_platform", "channels", ["platform"])
    op.create_index("ix_channels_external_id", "channels", ["external_id"])
    op.create_index("ix_channels_active", "channels", ["is_active"])
    op.create_index("ix_channels_name", "channels", ["name"])

    # ===== media_assets =====
    op.create_table(
        "media_assets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("type", sa.String(20), nullable=False),              # "image" | "video" | ...
        sa.Column("path", sa.String(500), nullable=False),
        sa.Column("mime_type", sa.String(100), nullable=True),
        sa.Column("size", sa.Integer, nullable=True),
        sa.Column("metadata", sa.JSON, nullable=True),
        sa.Column("uploaded_by_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_media_assets_type", "media_assets", ["type"])

    # ===== videos =====
    op.create_table(
        "videos",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String, nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("original_url", sa.String, nullable=True),
        sa.Column("source_platform", sa.String, nullable=True),
        sa.Column("source_video_id", sa.String, nullable=True),
        sa.Column("file_path", sa.String, nullable=True),
        sa.Column("file_size", sa.Integer, nullable=True),
        sa.Column("duration", sa.Float, nullable=True),
        sa.Column("resolution", sa.String, nullable=True),
        sa.Column("format", sa.String, server_default="mp4", nullable=False),
        sa.Column("thumbnail_path", sa.String, nullable=True),
        sa.Column("video_metadata", sa.JSON, nullable=True),
        sa.Column("status", sa.String, server_default="processing", nullable=False),
        sa.Column("uploaded_by_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_videos_status", "videos", ["status"])

    # ===== templates =====
    op.create_table(
        "templates",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("type", sa.String, nullable=False),      # caption | hashtag | watermark | thumbnail
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("template_metadata", sa.JSON, nullable=True),
        sa.Column("created_by_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("is_active", sa.Boolean, server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_templates_type", "templates", ["type"])

    # ===== posts (Channel-only) =====
    op.create_table(
        "posts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("video_id", sa.Integer, sa.ForeignKey("videos.id"), nullable=True),

        sa.Column("caption", sa.Text, nullable=True),
        sa.Column("hashtags", sa.Text, nullable=True),

        # Channel-only: không có posted_time/scheduled_time ở Post;
        # chỉ có default_scheduled_time để gợi ý cho targets
        sa.Column("default_scheduled_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(20), server_default="draft", nullable=False),  # draft | scheduled | posted | failed | cancelled
        sa.Column("metadata", sa.JSON, nullable=True),  # map Post.post_metadata

        sa.Column("created_by_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),

        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_posts_status", "posts", ["status"])
    op.create_index("ix_posts_default_scheduled_time", "posts", ["default_scheduled_time"])

    # ===== post_targets (đa nền tảng, mỗi target là 1 channel) =====
    op.create_table(
        "post_targets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("post_id", sa.Integer, sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("channel_id", sa.Integer, sa.ForeignKey("channels.id"), nullable=False),
        sa.Column("platform", sa.String(20), nullable=False),  # thừa so với channel nhưng tiện lọc nhanh & audit
        sa.Column("scheduled_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("posted_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(20), server_default="scheduled", nullable=False),
        sa.Column("platform_post_id", sa.String(100), nullable=True),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("engagement_data", sa.JSON, nullable=True),
        sa.UniqueConstraint("post_id", "channel_id", name="uq_post_channel"),
    )
    op.create_index("ix_post_targets_status", "post_targets", ["status"])
    op.create_index("ix_post_targets_platform", "post_targets", ["platform"])

    # ===== post_media (nhiều media cho 1 post) =====
    op.create_table(
        "post_media",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("post_id", sa.Integer, sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("media_asset_id", sa.Integer, sa.ForeignKey("media_assets.id"), nullable=False),
        sa.Column("type", sa.String(10), nullable=False),  # image | video
        sa.Column("sort_order", sa.Integer, server_default="0", nullable=False),
    )

    # ===== schedules (Channel-only) =====
    op.create_table(
        "schedules",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False),

        sa.Column("channel_id", sa.Integer, sa.ForeignKey("channels.id"), nullable=False),
        sa.Column("interval_hours", sa.Integer, server_default="2", nullable=False),

        sa.Column("start_time", sa.String(5), nullable=False),   # "HH:MM"
        sa.Column("end_time", sa.String(5), nullable=False),     # "HH:MM"
        sa.Column("days_of_week", sa.String(20), nullable=False),# "1,2,3,4,5,6,7"

        sa.Column("auto_select_videos", sa.Boolean, server_default=sa.text("true"), nullable=False),

        sa.Column("template_caption_id", sa.Integer, sa.ForeignKey("templates.id"), nullable=True),
        sa.Column("template_hashtag_id", sa.Integer, sa.ForeignKey("templates.id"), nullable=True),

        sa.Column("is_active", sa.Boolean, server_default=sa.text("true"), nullable=False),
        sa.Column("created_by_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),

        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_schedules_name", "schedules", ["name"])

    # ===== activity_logs (analytics/audit) =====
    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String, nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("activity_metadata", sa.JSON, nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("user_agent", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_activity_logs_created_at", "activity_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_activity_logs_created_at", table_name="activity_logs")
    op.drop_table("activity_logs")

    op.drop_index("ix_schedules_name", table_name="schedules")
    op.drop_table("schedules")

    op.drop_table("post_media")

    op.drop_index("ix_post_targets_platform", table_name="post_targets")
    op.drop_index("ix_post_targets_status", table_name="post_targets")
    op.drop_table("post_targets")

    op.drop_index("ix_posts_default_scheduled_time", table_name="posts")
    op.drop_index("ix_posts_status", table_name="posts")
    op.drop_table("posts")

    op.drop_index("ix_templates_type", table_name="templates")
    op.drop_table("templates")

    op.drop_index("ix_videos_status", table_name="videos")
    op.drop_table("videos")

    op.drop_index("ix_media_assets_type", table_name="media_assets")
    op.drop_table("media_assets")

    op.drop_index("ix_channels_name", table_name="channels")
    op.drop_index("ix_channels_active", table_name="channels")
    op.drop_index("ix_channels_external_id", table_name="channels")
    op.drop_index("ix_channels_platform", table_name="channels")
    op.drop_table("channels")

    op.drop_table("user_roles")
    op.drop_index("ix_roles_name", table_name="roles")
    op.drop_table("roles")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
