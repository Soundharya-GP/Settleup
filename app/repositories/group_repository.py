from app.extensions import db
from app.models.group import Group
from app.models.group_member import GroupMember


def create_group_with_creator(name, created_by):
    try:
        group = Group(name=name, created_by=created_by)
        db.session.add(group)
        db.session.flush()  # Assigns group.id within the same transaction

        member = GroupMember(group_id=group.id, user_id=created_by)
        db.session.add(member)
        db.session.commit()
        return group
    except Exception:
        db.session.rollback()
        raise


def find_by_id(group_id):
    return db.session.get(Group, group_id)


def find_member(group_id, user_id):
    return GroupMember.query.filter_by(
        group_id=group_id, user_id=user_id
    ).first()


def add_member(member):
    try:
        db.session.add(member)
        db.session.commit()
        return member
    except Exception:
        db.session.rollback()
        raise
