from sqlalchemy import Column, DateTime, Integer, JSON, String, UniqueConstraint, func

from app.core.database import Base


class MarketDataCache(Base):
    __tablename__ = "market_data_cache"
    __table_args__ = (
        UniqueConstraint(
            "symbol",
            "market",
            "data_source",
            "interval",
            "start_date",
            "end_date",
            name="uq_market_data_cache_key",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(16), nullable=False, index=True)
    market = Column(String(32), nullable=False, default="cn_equity")
    data_source = Column(String(32), nullable=False, default="akshare")
    interval = Column(String(16), nullable=False, default="1d")
    start_date = Column(String(10), nullable=False)
    end_date = Column(String(10), nullable=False)
    payload = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
