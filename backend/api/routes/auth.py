from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import numpy as np
from backend.db.database import get_db
from backend.schemas.user import (
    UserRegister, UserLogin, TokenResponse,
    FaceLoginRequest, PasswordRecovery
)
from backend.services import auth_service
from backend.core.security import create_access_token

router = APIRouter(prefix='/auth', tags=['Autenticacion'])


@router.post('/register', status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        if auth_service.username_exists(db, data.username):
            raise HTTPException(
                status_code=400,
                detail='El nombre de usuario ya existe'
            )
        user = auth_service.create_user(db, data)
        return {
            'message': 'Usuario registrado exitosamente',
            'user_id': user.user_id
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print("❌ ERROR COMPLETO:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/login', response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    if auth_service.is_user_blocked(db, data.username):
        raise HTTPException(
            status_code=429,
            detail='Cuenta bloqueada temporalmente. Intenta en 5 minutos'
        )
    user = auth_service.authenticate_user(db, data.username, data.password)
    if not user:
        auth_service.register_attempt(db, data.username, False)
        raise HTTPException(
            status_code=401,
            detail='Usuario o contrasena incorrectos'
        )
    auth_service.register_attempt(db, data.username, True)
    token = create_access_token({
        'sub': str(user.user_id),
        'role': user.role
    })
    return {
        'access_token': token,
        'token_type': 'bearer',
        'user': user
    }


@router.post('/login/face', response_model=TokenResponse)
def login_face(data: FaceLoginRequest, db: Session = Depends(get_db)):
    user = auth_service.authenticate_face(db, data.face_encoding)
    if not user:
        raise HTTPException(
            status_code=401,
            detail='Rostro no reconocido'
        )
    token = create_access_token({
        'sub': str(user.user_id),
        'role': user.role
    })
    return {
        'access_token': token,
        'token_type': 'bearer',
        'user': user
    }


@router.post('/register/face')
def register_face(
    user_id: int,
    data: FaceLoginRequest,
    db: Session = Depends(get_db)
):
    encoding = np.array(data.face_encoding)
    auth_service.save_face_encoding(db, user_id, encoding)
    return {'message': 'Rostro registrado exitosamente'}


@router.post('/recover-password')
def recover_password(data: PasswordRecovery, db: Session = Depends(get_db)):
    success = auth_service.recover_password(
        db, data.username, data.security_answer, data.new_password
    )
    if not success:
        raise HTTPException(
            status_code=400,
            detail='Datos incorrectos para recuperar la contrasena'
        )
    return {'message': 'Contrasena actualizada exitosamente'}


@router.get('/check-username/{username}')
def check_username(username: str, db: Session = Depends(get_db)):
    exists = auth_service.username_exists(db, username)
    return {'exists': exists}