from app.models.activity import Activity
from app.models.expense import Expense
from app.models.expense_split import ExpenseSplit
from app.repositories import expense_repository
from app.services import group_service, split_calculator
from app.services.group_service import GroupNotFoundError
from app.services.split_calculator import InvalidSplitError
from app.utils.money import paise_to_rupees


class PayerNotMemberError(Exception):
    pass


class InvalidSplitTypeError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


def _validate_split_members(splits, member_user_ids):
    if not isinstance(splits, list) or not splits:
        raise InvalidSplitError("splits must be a non-empty list")

    seen_user_ids = set()
    for item in splits:
        if not isinstance(item, dict):
            raise InvalidSplitError("Each split item must be an object")

        user_id = item.get("user_id")
        if isinstance(user_id, bool) or not isinstance(user_id, int):
            raise InvalidSplitError("Each split must include an integer user_id")
        if user_id in seen_user_ids:
            raise InvalidSplitError("Duplicate user_id in splits")
        if user_id not in member_user_ids:
            raise InvalidSplitError(
                f"User {user_id} is not a member of the group"
            )
        seen_user_ids.add(user_id)


def add_expense(
    group_id,
    paid_by,
    description,
    amount_paise,
    category="other",
    split_type="equal",
    splits=None,
):
    if amount_paise <= 0:
        raise InvalidAmountError("amount_paise must be greater than 0")

    group = group_service.get_group(group_id)

    member_user_ids = {member.user_id for member in group.members}
    payer_member = next(
        (member for member in group.members if member.user_id == paid_by),
        None,
    )
    if payer_member is None:
        raise PayerNotMemberError("Payer must be a member of the group")

    if split_type == "equal":
        share_map = split_calculator.split_equal(
            amount_paise, list(member_user_ids), paid_by
        )
    elif split_type == "exact":
        _validate_split_members(splits, member_user_ids)
        share_map = split_calculator.split_exact(amount_paise, splits)
    elif split_type == "percentage":
        _validate_split_members(splits, member_user_ids)
        share_map = split_calculator.split_percentage(
            amount_paise, splits, paid_by
        )
    else:
        raise InvalidSplitTypeError(
            "split_type must be 'equal', 'exact', or 'percentage'"
        )

    split_objects = [
        ExpenseSplit(user_id=user_id, share_paise=share_paise)
        for user_id, share_paise in share_map.items()
    ]

    expense = Expense(
        group_id=group_id,
        paid_by=paid_by,
        description=description,
        amount_paise=amount_paise,
        category=category or "other",
        split_type=split_type,
    )

    activity = Activity(
        group_id=group_id,
        user_id=paid_by,
        message=f"{payer_member.user.name} added {description} ₹{paise_to_rupees(amount_paise)}",
    )

    return expense_repository.add_expense_with_splits(
        expense, split_objects, activity
    )


def get_group_expenses(group_id):
    group_service.get_group(group_id)
    return expense_repository.find_by_group(group_id)


def get_group_summary(group_id):
    group_service.get_group(group_id)
    rows = expense_repository.get_category_summary_by_group(group_id)

    grand_total = sum(row["total_paise"] for row in rows)
    if not rows or grand_total == 0:
        return {
            "group_id": group_id,
            "total_paise": 0,
            "total_rupees": paise_to_rupees(0),
            "categories": [],
        }

    categories = [
        {
            "category": row["category"],
            "total_paise": row["total_paise"],
            "total_rupees": paise_to_rupees(row["total_paise"]),
            "expense_count": row["expense_count"],
            "percent": (row["total_paise"] * 100) // grand_total,
        }
        for row in rows
    ]

    return {
        "group_id": group_id,
        "total_paise": grand_total,
        "total_rupees": paise_to_rupees(grand_total),
        "categories": categories,
    }
