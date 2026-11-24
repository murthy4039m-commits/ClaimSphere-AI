
from datetime import datetime

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric

from sqlalchemy import (
    CHAR,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    email: Mapped[str | None] = mapped_column(String(100), unique=True)
    address: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(50))
    state: Mapped[str | None] = mapped_column(String(50))
    pincode: Mapped[str | None] = mapped_column(CHAR(6))
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    vehicles: Mapped[list["Vehicle"]] = relationship(back_populates="customer")


class Vehicle(Base):
    __tablename__ = "vehicles"

    vehicle_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.customer_id"), nullable=False
    )
    registration_number: Mapped[str] = mapped_column(
        String(15), unique=True, nullable=False
    )
    vehicle_type: Mapped[str] = mapped_column(String(30), nullable=False)
    manufacturer: Mapped[str | None] = mapped_column(String(50))
    model: Mapped[str | None] = mapped_column(String(50))
    manufacturing_year: Mapped[int | None] = mapped_column(Integer)
    fuel_type: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    customer: Mapped["Customer"] = relationship(back_populates="vehicles")



class Policy(Base):
    __tablename__ = "policies"

    policy_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.customer_id"), nullable=False)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.vehicle_id"), nullable=False)
    insurer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    policy_type: Mapped[str] = mapped_column(String(50), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    sum_insured: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    premium_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    policy_status: Mapped[str] = mapped_column(String(20), nullable=False)

    customer: Mapped["Customer"] = relationship()
    vehicle: Mapped["Vehicle"] = relationship()
    coverages: Mapped[list["PolicyCoverage"]] = relationship(back_populates="policy")
    exclusions: Mapped[list["PolicyExclusion"]] = relationship(back_populates="policy")


class PolicyCoverage(Base):
    __tablename__ = "policy_coverage"

    coverage_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.policy_id"), nullable=False)
    coverage_name: Mapped[str] = mapped_column(String(100), nullable=False)
    coverage_limit: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    deductible: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    description: Mapped[str | None] = mapped_column(Text)

    policy: Mapped["Policy"] = relationship(back_populates="coverages")


class PolicyExclusion(Base):
    __tablename__ = "policy_exclusions"

    exclusion_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.policy_id"), nullable=False)
    exclusion_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    policy: Mapped["Policy"] = relationship(back_populates="exclusions")
