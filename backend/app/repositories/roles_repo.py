


from sqlalchemy.orm import Session
from typing import Optional, List

from app.models.roles_models import Role, UserRole
from app.models.auth_models import User

# Roles
def create_role(db: Session, **fields) -> Role:
    obj = Role(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def list_roles(db: Session) -> List[Role]:
    return db.query(Role).order_by(Role.id.asc()).all()

def get_role(db: Session, role_id: int) -> Role | None:
    return db.query(Role).filter(Role.id == role_id).first()

def delete_role(db: Session, role: Role) -> None:
    db.delete(role); db.commit()

def update_role(db: Session, role: Role, data: dict) -> Role:
    for k, v in data.items(): setattr(role, k, v)
    db.commit(); db.refresh(role); return role

# Users
def create_user(db: Session, **fields) -> User:
    obj = User(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def list_users(db: Session) -> List[User]:
    return db.query(User).order_by(User.id.asc()).all()

def get_user(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()

def delete_user(db: Session, user: User) -> None:
    db.delete(user); db.commit()

def update_user(db: Session, user: User, data: dict) -> User:
    for k, v in data.items(): setattr(user, k, v)
    db.commit(); db.refresh(user); return user

def assign_role(db: Session, user: User, role: Role):
    if role not in user.roles:
        user.roles.append(role)
        db.commit(); db.refresh(user)
