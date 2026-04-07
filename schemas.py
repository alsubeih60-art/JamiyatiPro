from pydantic import BaseModel, EmailStr

# ================= USERS =================
class UserBase(BaseModel):
    name: str
    email: EmailStr
    group_id: int | None = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    group_id: int | None = None

class User(UserBase):
    id: int
    model_config = {"from_attributes": True}

# ================= GROUPS =================
class GroupBase(BaseModel):
    name: str

class GroupCreate(GroupBase):
    pass

class Group(BaseModel):
    id: int
    name: str
    users: list[User] = []
    model_config = {"from_attributes": True}

# ================= CYCLES =================
class CycleBase(BaseModel):
    name: str
    amount: float
    duration: int

class CycleCreate(CycleBase):
    pass

class Cycle(BaseModel):
    id: int
    name: str
    amount: float
    duration: int
    current_month: int
    model_config = {"from_attributes": True}

class CycleMember(BaseModel):
    user_id: int
    cycle_id: int
    position: int
    model_config = {"from_attributes": True}

class Payment(BaseModel):
    user_id: int
    cycle_id: int
    month: int
    paid: bool
    model_config = {"from_attributes": True}