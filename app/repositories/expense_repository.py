from app.extensions import db
from app.models.expense import Expense


def add_expense_with_splits(expense, splits):
    try:
        db.session.add(expense)
        db.session.flush()  # Gets expense.id within the same transaction

        for split in splits:
            split.expense_id = expense.id
            db.session.add(split)

        db.session.commit()
        return expense
    except Exception:
        db.session.rollback()
        raise


def find_by_group(group_id):
    return (
        Expense.query.filter_by(group_id=group_id)
        .order_by(Expense.created_at.desc(), Expense.id.desc())
        .all()
    )
