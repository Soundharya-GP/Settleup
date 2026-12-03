from datetime import datetime, timezone

from app.extensions import db


class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    group_id = db.Column(
        db.Integer, db.ForeignKey("expense_groups.id"), nullable=False
    )
    paid_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    amount_paise = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(50), nullable=False, default="other")
    split_type = db.Column(db.String(20), nullable=False, default="equal")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    splits = db.relationship("ExpenseSplit", back_populates="expense")

    def to_dict(self):
        return {
            "id": self.id,
            "group_id": self.group_id,
            "paid_by": self.paid_by,
            "description": self.description,
            "amount_paise": self.amount_paise,
            "category": self.category,
            "split_type": self.split_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "splits": [split.to_dict() for split in self.splits],
        }
