from sqlalchemy import Column, Integer, String, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from database import Base

# ===============================
# GROUP (Updated Many-to-Many)
# ===============================
class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

    members = relationship("GroupMember", back_populates="group", cascade="all, delete")


# ===============================
# USER
# ===============================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="user")

    groups = relationship("GroupMember", back_populates="user")


# ===============================
# GROUP MEMBERS (NEW 🔥)
# ===============================
class GroupMember(Base):
    __tablename__ = "group_members"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    group_id = Column(Integer, ForeignKey("groups.id"))
    role = Column(String, default="member")

    user = relationship("User", back_populates="groups")
    group = relationship("Group", back_populates="members")


# ===============================
# CYCLES SYSTEM
# ===============================
class Cycle(Base):
    __tablename__ = "cycles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    duration = Column(Integer, nullable=False)
    current_month = Column(Integer, default=1)


class CycleMember(Base):
    __tablename__ = "cycle_members"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    cycle_id = Column(Integer, ForeignKey("cycles.id"))
    position = Column(Integer)

    user = relationship("User")
    cycle = relationship("Cycle")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    cycle_id = Column(Integer)
    month = Column(Integer)
    paid = Column(Boolean, default=False)