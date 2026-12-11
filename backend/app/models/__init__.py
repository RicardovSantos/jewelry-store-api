# Importa todos os modelos para que o Alembic os detecte via Base.metadata
from app.models.category import Category
from app.models.collection import Collection
from app.models.product import Product, ProductImage, product_categories, product_collections
from app.models.user import User
from app.models.address import Address
from app.models.coupon import Coupon
from app.models.order import Order, OrderItem, Payment, NewsletterSubscriber

__all__ = [
    "Category", "Collection", "Product", "ProductImage",
    "product_categories", "product_collections",
    "User", "Address", "Coupon",
    "Order", "OrderItem", "Payment", "NewsletterSubscriber",
]
