from app.repositories import expense_repository
from app.services import group_service
from app.services.group_service import GroupNotFoundError


def paise_to_rupees(paise):
    sign = "-" if paise < 0 else ""
    rupees, rem = divmod(abs(paise), 100)
    return f"{sign}{rupees}.{rem:02d}"


def get_group_balances(group_id):
    group = group_service.get_group(group_id)

    paid_by_user = expense_repository.get_total_paid_by_group(group_id)
    owed_by_user = expense_repository.get_total_owed_by_group(group_id)

    ordered_members = sorted(group.members, key=lambda m: m.user_id)

    balances = []
    total_net_paise = 0

    for member in ordered_members:
        user_id = member.user_id
        paid_paise = paid_by_user.get(user_id, 0)
        owed_paise = owed_by_user.get(user_id, 0)
        net_paise = paid_paise - owed_paise
        total_net_paise += net_paise

        balances.append(
            {
                "user_id": user_id,
                "name": member.user.name,
                "paid_paise": paid_paise,
                "owed_paise": owed_paise,
                "net_paise": net_paise,
                "net_rupees": paise_to_rupees(net_paise),
            }
        )

    return {
        "group_id": group_id,
        "balances": balances,
        "total_net_paise": total_net_paise,
    }
