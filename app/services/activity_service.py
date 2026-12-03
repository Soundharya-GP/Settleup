from app.repositories import activity_repository
from app.services import group_service


def get_group_activity(group_id, limit=20):
    group_service.get_group(group_id)
    return activity_repository.find_by_group(group_id, limit=limit)
