"""Veritabanı tabloları (şema). Sahibi: İdil (WBS-2.2).

users ─< favorites >─ recipes ─< recipe_ingredients >─ ingredients
"""
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class Ingredient(Base):
    """Kanonik malzeme adları. is_common=True olanlar seçim ekranındaki ~50 etikettir."""
    __tablename__ = "ingredients"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    is_common: Mapped[bool] = mapped_column(Boolean, default=False)


class Recipe(Base):
    __tablename__ = "recipes"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    instructions: Mapped[str] = mapped_column(Text, default="")
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source: Mapped[str] = mapped_column(String(50), default="manual")  # themealdb / kaggle / manual
    source_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan", lazy="selectin"
    )
    translation: Mapped["RecipeTranslation | None"] = relationship(cascade="all, delete-orphan", lazy="joined")

    @property
    def display_title(self) -> str:
        return self.translation.title if self.translation else self.title


class RecipeTranslation(Base):
    """Tarifin Türkçesi. Ayrı tablo: canlı veritabanında create_all ile kendiliğinden oluşur, ALTER gerekmez."""
    __tablename__ = "recipe_translations"
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    instructions: Mapped[str] = mapped_column(Text)
    measures: Mapped[list[str]] = mapped_column(JSON)  # recipe.ingredients ile aynı sırada


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    __table_args__ = (UniqueConstraint("recipe_id", "ingredient_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"))
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"))
    measure: Mapped[str] = mapped_column(String(100), default="")
    # Veri setindeki asıl yazım ("egg yolks"); eşleştirme ingredient.name ("egg") üzerinden yapılır.
    label: Mapped[str] = mapped_column(String(100), default="")
    recipe: Mapped[Recipe] = relationship(back_populates="ingredients")
    ingredient: Mapped[Ingredient] = relationship(lazy="joined")


class Favorite(Base):
    """Aynı tarif iki kez favorilenemez (plan: NFR Reliability)."""
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "recipe_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    recipe: Mapped[Recipe] = relationship(lazy="joined")


class AiCall(Base):
    """Yapay zekâ çağrısı kaydı: günlük kullanıcı sınırı için. Fotoğraf ya da sonuç saklanmaz."""
    __tablename__ = "ai_calls"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)
