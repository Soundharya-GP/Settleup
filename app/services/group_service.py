from sqlalchemy.exc import IntegrityError

from app.models.group_member import GroupMember
from app.repositories import group_repository
from app.services import user_service
from app.services.user_service import UserNotFoundError


class GroupNotFoundError(Exception):
    pass


class AlreadyMemberError(Exception):
    pass


def create_group(name, created_by):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Group name is required")

    user_service.get_user(created_by)
    return group_repository.create_group_with_creator(name.strip(), created_by)


def get_group(group_id):
    group = group_repository.find_by_id(group_id)
    if group is None:
        raise GroupNotFoundError("Group not found")
    return group


def add_member(group_id, user_id):
    get_group(group_id)
    user_service.get_user(user_id)

    existing = group_repository.find_member(group_id, user_id)
    if existing is not None:
        raise AlreadyMemberError("User is already a member of this group")

    member = GroupMember(group_id=group_id, user_id=user_id)
    try:
        return group_repository.add_member(member)
    except IntegrityError:
        raise AlreadyMemberError("User is already a member of this group")
