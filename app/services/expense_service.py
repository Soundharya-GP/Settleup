from app.models.expense import Expense
from app.models.expense_split import ExpenseSplit
from app.repositories import expense_repository
from app.services import group_service
from app.services.group_service import GroupNotFoundError


class PayerNotMemberError(Exception):
    pass


class InvalidSplitTypeError(Exception):
    pass

class InvalidAmountError(Exception):
    pass

def add_expense(
    group_id, paid_by, description, amount_paise, category="other", split_type="equal"
):
    group = group_service.get_group(group_id)

    member_user_ids = {member.user_id for member in group.members}
    if paid_by not in member_user_ids:
        raise PayerNotMemberError("Payer must be a member of the group")

    if split_type != "equal":
        raise InvalidSplitTypeError("Only 'equal' split_type is supported")

    if not isinstance(amount_paise, int) or amount_paise <= 0:
        raise InvalidAmountError("Amount is invalid")

    ordered_members = sorted(
        group.members,
        key=lambda m: (0 if m.user_id == paid_by else 1, m.user_id),
    )

    n = len(ordered_members)
    share = amount_paise // n
    remainder = amount_paise % n

    splits = []
    for index, member in enumerate(ordered_members):
        extra = 1 if index < remainder else 0
        splits.append(
            ExpenseSplit(
                user_id=member.user_id,
                share_paise=share + extra,
            )
        )

    expense = Expense(
        group_id=group_id,
        paid_by=paid_by,
        description=description,
        amount_paise=amount_paise,
        category=category or "other",
        split_type=split_type,
    )

    return expense_repository.add_expense_with_splits(expense, splits)


def get_group_expenses(group_id):
    group_service.get_group(group_id)
    return expense_repository.find_by_group(group_id)
