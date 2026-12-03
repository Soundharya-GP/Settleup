from app.models.activity import Activity


def find_by_group(group_id, limit=20):
    return (
        Activity.query.filter_by(group_id=group_id)
        .order_by(Activity.created_at.desc(), Activity.id.desc())
        .limit(limit)
        .all()
    )
