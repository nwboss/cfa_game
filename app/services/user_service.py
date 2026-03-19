from datetime import datetime
import re
import uuid

from sqlalchemy.orm import Session

from app.models import UserProfile


class UserService:
    def list_users(self, db: Session) -> list[UserProfile]:
        return (
            db.query(UserProfile)
            .order_by(UserProfile.last_login_at.desc(), UserProfile.created_at.desc())
            .all()
        )

    def login(
        self,
        db: Session,
        *,
        user_id: str | None = None,
        display_name: str | None = None,
    ) -> UserProfile:
        profile = None
        normalized_user_id = (user_id or "").strip()
        normalized_name = self._normalize_display_name(display_name)

        if normalized_user_id:
            profile = (
                db.query(UserProfile)
                .filter(UserProfile.user_id == normalized_user_id)
                .first()
            )
            if profile:
                if normalized_name:
                    profile.display_name = normalized_name
                profile.last_login_at = datetime.utcnow()
                db.commit()
                db.refresh(profile)
                return profile

        if not normalized_name:
            normalized_name = "新交易员"

        profile = UserProfile(
            user_id=normalized_user_id or self._generate_user_id(normalized_name),
            display_name=normalized_name,
            last_login_at=datetime.utcnow(),
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    def get_by_id(self, db: Session, *, user_id: str) -> UserProfile | None:
        normalized_user_id = user_id.strip()
        if not normalized_user_id:
            return None
        return db.query(UserProfile).filter(UserProfile.user_id == normalized_user_id).first()

    def _normalize_display_name(self, display_name: str | None) -> str:
        if not display_name:
            return ""
        cleaned = re.sub(r"\s+", " ", display_name).strip()
        return cleaned[:24]

    def _generate_user_id(self, display_name: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", display_name.lower()).strip("-")
        if not slug:
            slug = "trader"
        return f"{slug}-{uuid.uuid4().hex[:8]}"


user_service = UserService()
