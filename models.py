from sqlalchemy import ForeignKey, select
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List

from database import Base


class User(Base):
    email: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str] = mapped_column(unique=False)
    password: Mapped[str]
    is_admin: Mapped[bool] = mapped_column(unique=False, default=False)
    is_active: Mapped[bool] = mapped_column(unique=False, default=True)   # для удаления

    accounts: Mapped[List["Account"]] = relationship(
        "Account",
        back_populates="user",
        cascade="all, delete-orphan", lazy="joined", join_depth=5
    )


    def __repr__(self):
        return str(self.to_user_dict())

    def get_accounts(self) -> List["Account"]:
        return self.accounts

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "accounts":
                {
                    "count": len(self.accounts),
                    "accounts": [acc.to_dict() for acc in self.accounts]
                }
        }

    def to_full_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "accounts":
                {
                    "count": len(self.accounts),
                    "accounts": [acc.to_full_dict() for acc in self.accounts]
                }
        }

    def to_user_dict(self):
        return {"id": self.id, "email": self.email, "full_name": self.full_name}

    def to_admin_dict(self):
        dd = self.to_user_dict()
        dd.update({"is_admin": True})
        return dd

    def check_is_admin(self,  is_admin: bool):
        return self.is_admin == is_admin

    def check_password(self, password: str) -> bool:
        return password == self.password

    async def get_by_id(self, user_id: int, session) -> "User":
        async with session:
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            user = result.unique().scalar_one_or_none()
            self = user
            return user



class Account(Base):
    balance: Mapped[int] = mapped_column(default=0)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(
        "User",
        back_populates="accounts"
    )

    transactions: Mapped[List["Transaction"]] = relationship("Transaction", back_populates="account", lazy="joined", join_depth=5)

    def to_dict(self) -> dict:
        return {"id": self.id, "user_id": self.user_id, "balance": self.balance}

    def to_full_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "balance": self.balance,
            "transactions":
                {
                    "count": len(self.transactions),
                    "transactions": [t.to_dict() for t in self.transactions]
                }
        }


    def __repr__(self):
        return str({"id": self.id, "balance": self.balance})

    async def get_by_id(self, account_id: int, session) -> "Account":
        async with session:
            stmt = select(Account).where(Account.id == account_id)
            result = await session.execute(stmt)
            account = result.unique().scalar_one_or_none()
            self = account
            return account


class Transaction(Base):
    amount: Mapped[int]
    transaction_id: Mapped[str] = mapped_column(unique=True)

    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    account: Mapped["Account"] = relationship("Account", back_populates="transactions")


    def to_dict(self) -> dict:
        return {"id": self.id, "account_id": self.account_id, "amount": self.amount, "transaction_id": self.transaction_id}
