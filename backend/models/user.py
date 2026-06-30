from sqlalchemy import Column, Integer, String, Boolean, DateTime, LargeBinary, ForeignKey
from sqlalchemy.sql import func
from backend.db.database import Base


class User(Base):
    __tablename__ = 'Users'

    user_id              = Column(Integer, primary_key=True, index=True)
    username             = Column(String(50), unique=True, nullable=False)
    password_hash        = Column(String(255), nullable=False)
    role                 = Column(String(20), default='child')
    full_name            = Column(String(100))
    is_active            = Column(Boolean, default=True)
    is_first_login       = Column(Boolean, default=True)
    security_question    = Column(String(255))
    security_answer_hash = Column(String(255))
    created_at           = Column(DateTime, server_default=func.now())
    last_login           = Column(DateTime)


class FacialProfile(Base):
    __tablename__ = 'FacialProfiles'

    profile_id    = Column(Integer, primary_key=True, index=True)
    user_id       = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    face_encoding = Column(LargeBinary, nullable=False)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, server_default=func.now())


class UserSession(Base):
    __tablename__ = 'UserSessions'

    session_id   = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    login_at     = Column(DateTime, server_default=func.now())
    logout_at    = Column(DateTime)
    login_method = Column(String(20))
    device_info  = Column(String(255))


class LoginAttempt(Base):
    __tablename__ = 'LoginAttempts'

    attempt_id   = Column(Integer, primary_key=True, index=True)
    username     = Column(String(50))
    attempted_at = Column(DateTime, server_default=func.now())
    success      = Column(Boolean, default=False)
    ip_address   = Column(String(50))

class Module(Base):
    __tablename__ = 'Modules'

    module_id   = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False)
    type        = Column(String(20), nullable=False)
    order_seq   = Column(Integer, nullable=False)
    description = Column(String(255))
    color_hex   = Column(String(7))
    emoji       = Column(String(10))
    is_active   = Column(Boolean, default=True)


class ModuleProgress(Base):
    __tablename__ = 'ModuleProgress'

    progress_id    = Column(Integer, primary_key=True, index=True)
    child_id       = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    module_id      = Column(Integer, ForeignKey('Modules.module_id'), nullable=False)
    status         = Column(String(20), default='locked')
    pretest_score  = Column(Integer, default=0)
    posttest_score = Column(Integer, default=0)
    stars          = Column(Integer, default=0)
    started_at     = Column(DateTime)
    completed_at   = Column(DateTime)


class Reward(Base):
    __tablename__ = 'Rewards'

    reward_id     = Column(Integer, primary_key=True, index=True)
    child_id      = Column(Integer, ForeignKey('Users.user_id'), nullable=False)
    type          = Column(String(20), nullable=False)
    name          = Column(String(100), nullable=False)
    earned_at     = Column(DateTime, server_default=func.now())
    trigger_event = Column(String(100))