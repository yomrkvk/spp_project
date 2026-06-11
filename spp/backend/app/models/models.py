from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Date, ForeignKey,
    Text, Numeric, func, Index
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
import uuid
from app.core.database import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    code = Column(String(32), unique=True, nullable=False)
    name = Column(String(256), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    spp_links = relationship("SppDepartmentLink", back_populates="department")


class SppNode(Base):
    """
    Узел дерева СПП.
    Историчность реализована через SCD Type 2: поля valid_from / valid_to.
    Актуальная запись имеет valid_to = NULL (или 9999-12-31).
    При изменении узла старая запись закрывается (valid_to = дата изменения),
    новая открывается с новым valid_from.
    """
    __tablename__ = "spp_nodes"

    id = Column(Integer, primary_key=True)
    business_key = Column(String(64), nullable=False)
    parent_business_key = Column(String(64), nullable=True)
    code = Column(String(64), nullable=False)
    name = Column(String(512), nullable=False)
    level = Column(Integer, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    valid_from = Column(Date, nullable=False)
    valid_to = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    spp_links = relationship("SppDepartmentLink", back_populates="spp_node")

    __table_args__ = (
        Index("ix_spp_nodes_bkey", "business_key"),
        Index("ix_spp_nodes_valid", "valid_from", "valid_to"),
    )


class SppDepartmentLink(Base):
    __tablename__ = "spp_department_links"

    id = Column(Integer, primary_key=True)
    spp_node_id = Column(Integer, ForeignKey("spp_nodes.id", ondelete="CASCADE"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    spp_node = relationship("SppNode", back_populates="spp_links")
    department = relationship("Department", back_populates="spp_links")


class CalculationResult(Base):
    """
    Сохранённый результат распределения.
    snapshot — полный снимок распределённого дерева в JSONB.
    """
    __tablename__ = "calculation_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(128), nullable=False)
    total_amount = Column(Numeric(18, 2), nullable=False)
    snapshot = Column(JSONB, nullable=False)
    spp_valid_date = Column(Date, nullable=False)
    status = Column(String(32), nullable=False, default="saved")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_calc_session", "session_id"),
        Index("ix_calc_created", "created_at"),
    )
