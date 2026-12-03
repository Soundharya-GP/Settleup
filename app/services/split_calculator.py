class InvalidSplitError(Exception):
    pass


def _is_valid_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _order_member_ids(member_ids, payer_id):
    return sorted(
        member_ids,
        key=lambda uid: (0 if uid == payer_id else 1, uid),
    )


def split_equal(amount_paise, member_ids, payer_id):
    if not member_ids:
        raise InvalidSplitError("At least one member is required for equal split")

    ordered_ids = _order_member_ids(member_ids, payer_id)
    n = len(ordered_ids)
    share = amount_paise // n
    remainder = amount_paise % n

    return {
        uid: share + (1 if index < remainder else 0)
        for index, uid in enumerate(ordered_ids)
    }


def split_exact(amount_paise, splits):
    if not isinstance(splits, list) or not splits:
        raise InvalidSplitError("splits must be a non-empty list for exact split")

    shares = {}
    for item in splits:
        if not isinstance(item, dict):
            raise InvalidSplitError("Each split item must be an object")

        user_id = item.get("user_id")
        share_paise = item.get("share_paise")

        if not _is_valid_int(user_id):
            raise InvalidSplitError("Each split must include an integer user_id")
        if user_id in shares:
            raise InvalidSplitError("Duplicate user_id in splits")
        if not _is_valid_int(share_paise) or share_paise <= 0:
            raise InvalidSplitError(
                "Each share_paise must be an integer greater than 0"
            )

        shares[user_id] = share_paise

    if sum(shares.values()) != amount_paise:
        raise InvalidSplitError(
            "Exact split shares must sum to total amount_paise"
        )

    return shares


def split_percentage(amount_paise, splits, payer_id):
    if not isinstance(splits, list) or not splits:
        raise InvalidSplitError(
            "splits must be a non-empty list for percentage split"
        )

    percents = {}
    for item in splits:
        if not isinstance(item, dict):
            raise InvalidSplitError("Each split item must be an object")

        user_id = item.get("user_id")
        percent = item.get("percent")

        if not _is_valid_int(user_id):
            raise InvalidSplitError("Each split must include an integer user_id")
        if user_id in percents:
            raise InvalidSplitError("Duplicate user_id in splits")
        if not _is_valid_int(percent) or percent <= 0:
            raise InvalidSplitError(
                "Each percent must be a whole integer greater than 0"
            )

        percents[user_id] = percent
        
    total = sum(percents.values())
    if total != 100:
        raise InvalidSplitError(
            f"Percentages must add up to 100, got {total}"
        )

   
    shares = {
        uid: (amount_paise * percent) // 100
        for uid, percent in percents.items()
    }

    remainder = amount_paise - sum(shares.values())
    if remainder > 0:
        ordered_ids = _order_member_ids(list(shares.keys()), payer_id)
        for index in range(remainder):
            uid = ordered_ids[index % len(ordered_ids)]
            shares[uid] += 1

    return shares
