from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class VariantIn(BaseModel):
    color: str = Field(min_length=1, max_length=50)
    storage_gb: int = Field(gt=0, le=4096)
    ram_gb: int = Field(gt=0, le=1024)
    price_uzs: Decimal = Field(gt=0, max_digits=14, decimal_places=2)


class ProductCreate(BaseModel):
    brand: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=5000)
    specifications: dict[str, str] = Field(default_factory=dict)
    condition: Literal["new", "used"] = "new"
    seller_type: Literal["store", "user"] = "store"
    image_url: str | None = None
    gallery_images: list[str] = Field(default_factory=list, max_length=20)
    variants: list[VariantIn] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_battery_health(self):
        value = (self.specifications or {}).get("battery_health", "").strip()
        if self.condition == "new":
            self.specifications["battery_health"] = "100"
        else:
            try:
                health = float(value)
            except (TypeError, ValueError):
                raise ValueError("Для б/у устройства укажите здоровье аккумулятора от 70 до 100%")
            if not 70 <= health <= 100:
                raise ValueError("Здоровье аккумулятора б/у устройства должно быть от 70 до 100%")
        return self


class VariantOut(VariantIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ProductOut(BaseModel):
    id: int
    discount_percent: int = Field(default=0, ge=0, le=90)
    is_featured: bool = False
    seller_type: Literal["store", "user"] = "store"
    brand: str
    model: str
    description: str
    specifications: dict[str, str] = Field(default_factory=dict)
    condition: str
    image_url: str | None
    gallery_images: list[str] = Field(default_factory=list, max_length=20)
    variants: list[VariantOut]
    model_config = ConfigDict(from_attributes=True)


class CheckoutIn(BaseModel):
    variant_id: int
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=32)
    address: str = Field(min_length=5, max_length=1000)


class InstallmentIn(CheckoutIn):
    term_months: Literal[12] = 12


class ApplicationDecision(BaseModel):
    status: Literal["approved", "rejected"]
    down_payment_uzs: Decimal | None = Field(default=None, gt=0)
    admin_note: str = Field(default="", max_length=1000)


class ProductActiveUpdate(BaseModel):
    is_active: bool


class ProductDiscountUpdate(BaseModel):
    discount_percent: int = Field(ge=0, le=90)


class ProductFeaturedUpdate(BaseModel):
    is_featured: bool


class LanguagePreferenceIn(BaseModel):
    preferred_language: Literal["ru", "uz"]


class TelegramUserIn(BaseModel):
    id: int = Field(gt=0)
    username: str | None = Field(default=None, max_length=64)
    first_name: str | None = Field(default=None, max_length=128)
    last_name: str | None = Field(default=None, max_length=128)
    language_code: str | None = Field(default=None, max_length=16)
    preferred_language: Literal["ru", "uz"] | None = None


class VariantEditIn(VariantIn):
    id: int | None = Field(default=None, gt=0)


class ProductUpdate(BaseModel):
    brand: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=5000)
    specifications: dict[str, str] = Field(default_factory=dict)
    condition: Literal["new", "used"] = "new"
    seller_type: Literal["store", "user"] = "store"
    variants: list[VariantEditIn] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_battery_health(self):
        value = (self.specifications or {}).get("battery_health", "").strip()
        if self.condition == "new":
            self.specifications["battery_health"] = "100"
        else:
            try:
                health = float(value)
            except (TypeError, ValueError):
                raise ValueError("Для б/у устройства укажите здоровье аккумулятора от 70 до 100%")
            if not 70 <= health <= 100:
                raise ValueError("Здоровье аккумулятора б/у устройства должно быть от 70 до 100%")
        return self
