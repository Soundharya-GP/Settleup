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
