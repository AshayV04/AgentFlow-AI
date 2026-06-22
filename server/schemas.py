from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

# Shopping List Schemas
class ShoppingListBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Name of the shopping list")
    description: Optional[str] = Field(None, description="Optional description of the shopping list")

class ShoppingListCreate(ShoppingListBase):
    pass

class ShoppingListUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None

class ShoppingListResponse(ShoppingListBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Shopping Item Schemas
class ShoppingItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Name of the item")
    quantity: int = Field(1, ge=1, description="Quantity of the item")
    unit: Optional[str] = Field(None, max_length=50, description="Unit of measurement (e.g., kg, pieces)")
    notes: Optional[str] = Field(None, description="Additional notes about the item")
    is_completed: bool = Field(False, description="Whether the item has been purchased")

class ShoppingItemCreate(ShoppingItemBase):
    shopping_list_id: int = Field(..., description="ID of the shopping list this item belongs to")

class ShoppingItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    quantity: Optional[int] = Field(None, ge=1)
    unit: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None
    is_completed: Optional[bool] = None

class ShoppingItemResponse(ShoppingItemBase):
    id: int
    shopping_list_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Combined Response Schemas
class ShoppingListWithItems(ShoppingListResponse):
    items: List[ShoppingItemResponse] = []
    
    class Config:
        from_attributes = True


# --- Smart Tool Response Schemas ---

class PriceLookupResponse(BaseModel):
    item_name: str
    found: bool
    product_name: Optional[str] = None
    brand: Optional[str] = None
    categories: Optional[str] = None
    nutrition_grade: Optional[str] = None
    price_note: str = "Prices vary by store. Check your local grocery store for exact pricing."
    source: str = "Open Food Facts"

class RecipeSuggestionsResponse(BaseModel):
    shopping_list_id: int
    items_used: List[str]
    recipes: List[str]

class CategorizationResponse(BaseModel):
    shopping_list_id: int
    categories: dict
    total_items: int