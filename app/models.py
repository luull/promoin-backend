from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)   # internal ID
    product_id = Column(String, unique=True, index=True) # UUID external

    brand = Column(String)
    name = Column(Text)
    description = Column(Text)
    image_url = Column(Text)
    category = Column(String)

    original_price = Column(Integer)
    selling_price = Column(Integer)

    is_active = Column(Boolean)
    has_options = Column(Boolean)
    fields_format = Column(Text)
    display_order = Column(Integer)


class ProductOption(Base):
    __tablename__ = "product_options"

    id = Column(String, primary_key=True)
    product_id = Column(String, ForeignKey("products.product_id"))

    name = Column(Text)
    input_type = Column(String)
    is_required = Column(Boolean)
    display_order = Column(Integer)
    max_selections = Column(Integer)

    created_at = Column(Text)


class OptionValue(Base):
    __tablename__ = "option_values"

    id = Column(String, primary_key=True)

    # 🔥 relasi ke option
    option_id = Column(String, ForeignKey("product_options.id"))

    value = Column(Text)
    price_modifier = Column(Integer)
    display_order = Column(Integer)

    created_at = Column(Text)