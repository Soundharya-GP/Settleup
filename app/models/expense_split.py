from app.extensions import db


class ExpenseSplit(db.Model):
    __tablename__ = "expense_splits"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    expense_id = db.Column(
        db.Integer, db.ForeignKey("expenses.id"), nullable=False
    )
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    share_paise = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("expense_id", "user_id", name="uq_expense_split"),
    )

    expense = db.relationship("Expense", back_populates="splits")
    user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "share_paise": self.share_paise,
        }
