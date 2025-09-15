"""no-op; keep chain continuity"""

# Alembic identifiers
revision = "52486a11f048"
down_revision = "74d65ea7726b"  # CHUỖI PHẢI TRÙNG với file trước đó của bạn
branch_labels = None
depends_on = None

def upgrade():
    # nothing to do
    pass

def downgrade():
    # nothing to do
    pass
