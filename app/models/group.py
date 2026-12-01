from datetime import datetime, timezone

from app.extensions import db


class Group(db.Model):
    __tablename__ = "expense_groups"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    members = db.relationship("GroupMember", back_populates="group")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "members": [
                {
                    "user_id": member.user_id,
                    "name": member.user.name,
                    "joined_at": (
                        member.joined_at.isoformat() if member.joined_at else None
                    ),
                }
                for member in self.members
            ],
        }
