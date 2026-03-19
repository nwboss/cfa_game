from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserLoginRequest(BaseModel):
    user_id: str | None = None
    display_name: str | None = None


class UserProfileRead(BaseModel):
    user_id: str
    display_name: str
    created_at: datetime
    last_login_at: datetime

    model_config = ConfigDict(from_attributes=True)
