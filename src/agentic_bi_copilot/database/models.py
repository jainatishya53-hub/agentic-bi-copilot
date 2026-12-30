from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Region:
    region_id: int
    name: str


@dataclass
class Customer:
    customer_id: int
    region_id: int
    name: str
    segment: str
    created_at: date


@dataclass
class Product:
    product_id: int
    name: str
    category: str
    unit_price: Decimal


@dataclass
class Order:
    order_id: int
    customer_id: int
    order_date: date
    status: str


@dataclass
class OrderItem:
    order_item_id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal


@dataclass
class MonthlyTarget:
    target_id: int
    region_id: int
    month: date
    revenue_target: Decimal
