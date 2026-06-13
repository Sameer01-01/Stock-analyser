"""Initial schema

Revision ID: 001_initial_schema
Revises: None
Create Date: 2026-06-14 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgcrypto for gen_random_uuid() if needed, though we can generate UUIDs in Python
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    # 1. users
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=True),
        sa.Column('is_premium', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

    # 2. stocks
    op.create_table(
        'stocks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('symbol', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=True),
        sa.Column('sector', sa.String(length=100), nullable=True),
        sa.Column('industry', sa.String(length=100), nullable=True),
        sa.Column('exchange', sa.String(length=20), server_default='NSE', nullable=True),
        sa.Column('isin', sa.String(length=20), nullable=True),
        sa.Column('market_cap', sa.BigInteger(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol')
    )

    # 3. prices
    op.create_table(
        'prices',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('open', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('high', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('low', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('close', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('adj_close', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('volume', sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stock_id', 'date', name='uix_stock_date_prices')
    )

    # 4. technical_indicators
    op.create_table(
        'technical_indicators',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('rsi_14', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('macd', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('macd_signal', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('macd_hist', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('ma_20', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('ma_50', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('ma_100', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('ma_200', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('bb_upper', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('bb_lower', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('bb_middle', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('atr_14', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('volume_sma_30', sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stock_id', 'date', name='uix_stock_date_technicals')
    )

    # 5. fundamentals
    op.create_table(
        'fundamentals',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('report_date', sa.Date(), nullable=False),
        sa.Column('pe_ratio', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('pb_ratio', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('ev_ebitda', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('dividend_yield', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('roe', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('roce', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('net_profit_margin', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('eps', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('revenue_growth', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('profit_growth', sa.Numeric(precision=8, scale=4), nullable=True),
        sa.Column('debt_to_equity', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stock_id', 'report_date', name='uix_stock_report_date_fundamentals')
    )

    # 6. institutional_holdings
    op.create_table(
        'institutional_holdings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('quarter_date', sa.Date(), nullable=False),
        sa.Column('promoter_pct', sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column('fii_pct', sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column('dii_pct', sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column('mutual_fund_pct', sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column('retail_pct', sa.Numeric(precision=6, scale=2), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stock_id', 'quarter_date', name='uix_stock_quarter_date_holdings')
    )

    # 7. news
    op.create_table(
        'news',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=True),
        sa.Column('headline', sa.Text(), nullable=False),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('source', sa.String(length=100), nullable=True),
        sa.Column('url', sa.Text(), nullable=True),
        sa.Column('published_at', sa.DateTime(), nullable=True),
        sa.Column('sentiment', sa.String(length=20), nullable=True),
        sa.Column('sentiment_score', sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # 8. predictions
    op.create_table(
        'predictions',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('predicted_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('prediction_date', sa.Date(), nullable=True),
        sa.Column('recommendation', sa.String(length=10), nullable=False),
        sa.Column('confidence', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('xgb_score', sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column('lstm_direction', sa.String(length=10), nullable=True),
        sa.Column('sentiment_score', sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column('shap_values', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('model_version', sa.String(length=50), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # 9. watchlists
    op.create_table(
        'watchlists',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('added_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'stock_id', name='uix_user_stock_watchlist')
    )

    # 10. signals
    op.create_table(
        'signals',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('stock_id', sa.Integer(), nullable=False),
        sa.Column('signal_date', sa.Date(), nullable=False),
        sa.Column('signal_type', sa.String(length=20), nullable=False),
        sa.Column('signal_value', sa.Numeric(precision=12, scale=4), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_bullish', sa.Boolean(), server_default='true', nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['stock_id'], ['stocks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('signals')
    op.drop_table('watchlists')
    op.drop_table('predictions')
    op.drop_table('news')
    op.drop_table('institutional_holdings')
    op.drop_table('fundamentals')
    op.drop_table('technical_indicators')
    op.drop_table('prices')
    op.drop_table('stocks')
    op.drop_table('users')
    op.execute('DROP EXTENSION IF EXISTS "pgcrypto"')
