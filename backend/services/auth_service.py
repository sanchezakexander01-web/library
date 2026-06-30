import numpy as np
import face_recognition
import pickle
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from backend.models.user import User, FacialProfile, LoginAttempt
from backend.schemas.user import UserRegister
from backend.core.security import hash_password, verify_password

MAX_ATTEMPTS = 5


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()


def is_user_blocked(db: Session, username: str) -> bool:
    cutoff = datetime.utcnow() - timedelta(minutes=5)
    recent_fails = db.query(LoginAttempt).filter(
        LoginAttempt.username == username,
        LoginAttempt.success == False,
        LoginAttempt.attempted_at >= cutoff
    ).count()
    return recent_fails >= MAX_ATTEMPTS


def register_attempt(db: Session, username: str, success: bool, ip: str = None):
    attempt = LoginAttempt(
        username=username,
        success=success,
        ip_address=ip
    )
    db.add(attempt)
    db.commit()


def create_user(db: Session, data: UserRegister) -> User:
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=data.role or 'child',
        security_question=data.security_question,
        security_answer_hash=hash_password(data.security_answer) if data.security_answer else None
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.password_hash):
        return None
    user.last_login = datetime.utcnow()
    db.commit()
    return user


def save_face_encoding(db: Session, user_id: int, encoding: np.ndarray):
    old = db.query(FacialProfile).filter(
        FacialProfile.user_id == user_id,
        FacialProfile.is_active == True
    ).first()
    if old:
        old.is_active = False
    profile = FacialProfile(
        user_id=user_id,
        face_encoding=pickle.dumps(encoding)
    )
    db.add(profile)
    db.commit()


def authenticate_face(db: Session, face_encoding_list: list):
    incoming = np.array(face_encoding_list)
    profiles = db.query(FacialProfile).filter(
        FacialProfile.is_active == True
    ).all()
    for profile in profiles:
        stored = pickle.loads(profile.face_encoding)
        results = face_recognition.compare_faces(
            [stored], incoming, tolerance=0.5
        )
        if results[0]:
            user = db.query(User).filter(
                User.user_id == profile.user_id
            ).first()
            if user and user.is_active:
                user.last_login = datetime.utcnow()
                db.commit()
                return user
    return None


def username_exists(db: Session, username: str) -> bool:
    return db.query(User).filter(
        User.username == username
    ).first() is not None


def recover_password(db: Session, username: str, answer: str, new_password: str) -> bool:
    user = get_user_by_username(db, username)
    if not user or not user.security_answer_hash:
        return False
    if not verify_password(answer, user.security_answer_hash):
        return False
    user.password_hash = hash_password(new_password)
    db.commit()
    return True