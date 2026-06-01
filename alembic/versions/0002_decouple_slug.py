from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_tenants_slug", table_name="tenants")
    op.drop_constraint("tenants_slug_key", "tenants", type_="unique")
    op.drop_column("tenants", "slug")

    op.alter_column("deployments", "subdomain", new_column_name="slug")

    op.add_column(
        "deployments",
        sa.Column(
            "env_vars",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default="{}",
        ),
    )
    op.add_column(
        "deployments",
        sa.Column("error_message", sa.Text(), nullable=True),
    )
    op.execute(
        "UPDATE deployments SET status = 'RUNNING' WHERE status = 'running'"
    )
    op.execute(
        "UPDATE deployments SET status = 'STOPPED' WHERE status = 'stopped'"
    )
    op.execute(
        "UPDATE deployments SET status = 'FAILED' WHERE status = 'failed'"
    )
    op.execute(
        "UPDATE deployments SET status = 'PENDING' WHERE status NOT IN "
        "('PENDING','QUEUED','PULLING','DEPLOYING','RUNNING','FAILED',"
        "'STOP_REQUESTED','STOPPED','RESTART_REQUESTED')"
    )


def downgrade() -> None:
    op.drop_column("deployments", "error_message")
    op.drop_column("deployments", "env_vars")
    op.alter_column("deployments", "slug", new_column_name="subdomain")

    op.add_column(
        "tenants",
        sa.Column("slug", sa.String(63), nullable=True),
    )
    op.execute("UPDATE tenants SET slug = split_part(email, '@', 1)")
    op.alter_column("tenants", "slug", nullable=False)
    op.create_unique_constraint("tenants_slug_key", "tenants", ["slug"])
    op.create_index("ix_tenants_slug", "tenants", ["slug"])
