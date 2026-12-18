from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List, Optional
from backend.app.config import settings
from backend.app.database import get_db
from backend.app.models import User
from backend.app.security import (
    hash_password, verify_password, 
    create_access_token, decode_access_token
)
from backend.app.schemas import (
    UserRegisterRequest, UserLoginRequest, UserResponse,
    UserUpdateRequest, PrivacyPolicyResponse, TokenResponse
)

router = APIRouter(prefix="/auth", tags=["Authentication & Privacy Governance"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/token", auto_error=False)
oauth2_strict_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/token", auto_error=True)

def _resolve_user_from_token(token: str, db: Session) -> User:
    """Mendekode JWT Bearer token dan mengembalikan user yang valid."""
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau telah kedaluwarsa.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kredensial token tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        token_user_id = int(sub)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kredensial token tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(User).filter_by(id=token_user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pengguna token tidak ditemukan.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

def get_current_user(
    user_id: Optional[int] = None,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Mengambil pengguna aktif:
    1. Jika token Bearer JWT disertakan, divalidasi secara kriptografis (mencegah impersonasi user_id).
    2. Jika STRICT_AUTH aktif dan tanpa token, tolak dengan 401 Unauthorized.
    3. Mode MVP non-strict tanpa token: fallback ke user_id (jika ada) atau default user pertama.
    """
    if token:
        user = _resolve_user_from_token(token, db)
        if user_id is not None and user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Anda tidak diizinkan mengakses profil pengguna lain."
            )
        return user

    if settings.STRICT_AUTH:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autentikasi Bearer JWT diperlukan.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user_id:
        user = db.query(User).filter_by(id=user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")
        return user

    user = db.query(User).order_by(User.id.asc()).first()
    if not user:
        raise HTTPException(status_code=404, detail="Pengguna belum terdaftar. Silakan lakukan registrasi.")
    return user

def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Memastikan pengguna yang terautentikasi berstatus aktif (is_active = 1)."""
    if not getattr(current_user, "is_active", 1):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun pengguna tidak aktif atau dinonaktifkan."
        )
    return current_user

def require_jwt_user(
    token: str = Depends(oauth2_strict_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Dependency wajib token JWT (menolak request jika tanpa header Authorization: Bearer)."""
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau telah kedaluwarsa.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kredensial token tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(User).filter_by(id=int(sub)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pengguna token tidak ditemukan.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not getattr(user, "is_active", 1):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun pengguna tidak aktif atau dinonaktifkan."
        )
    return user

@router.post("/token", response_model=TokenResponse)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Standarisasi OAuth2 Password Bearer flow untuk menerbitkan JWT access token.
    Menerima 'username' (berisi email) dan 'password' format application/x-www-form-urlencoded.
    """
    email = form_data.username.strip().lower()
    user = db.query(User).filter_by(email=email).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not getattr(user, "is_active", 1):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun pengguna tidak aktif atau dinonaktifkan."
        )
    
    token = create_access_token(user_id=user.id)
    expires_in = settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=user
    )

@router.get("/verify-token", response_model=UserResponse)
def verify_token_endpoint(current_user: User = Depends(require_jwt_user)):
    """Memverifikasi token JWT secara ketat (menolak dengan 401 jika tanpa token)."""
    return current_user

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Registrasi akun pengguna baru dengan penyimpanan password ter-hash aman (PBKDF2-HMAC-SHA256).
    Mematuhi Bab 10 Blueprint: Tidak menyimpan password dalam teks biasa.
    """
    existing = db.query(User).filter_by(email=payload.email.strip().lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email sudah terdaftar. Silakan gunakan email lain atau login."
        )

    # Hash kata sandi dengan PBKDF2
    hashed_pwd = hash_password(payload.password)
    
    new_user = User(
        name=payload.name.strip(),
        email=payload.email.strip().lower(),
        password_hash=hashed_pwd,
        target_career=payload.target_career or "Junior Backend Developer",
        is_active=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=UserResponse)
def login_user(payload: UserLoginRequest, db: Session = Depends(get_db)):
    """
    Autentikasi pengguna berbasis JSON payload untuk kompatibilitas klien lama.
    """
    user = db.query(User).filter_by(email=payload.email.strip().lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi tidak valid."
        )
    if not getattr(user, "is_active", 1):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun pengguna tidak aktif atau dinonaktifkan."
        )
    return user

@router.get("/me", response_model=UserResponse)
def get_user_profile(current_user: User = Depends(get_current_active_user)):
    """Mengambil data profil pengguna aktif."""
    return current_user

@router.put("/me", response_model=UserResponse)
def update_user_profile(
    payload: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Memperbarui informasi profil pengguna dan target karier."""
    if payload.name is not None and payload.name.strip():
        current_user.name = payload.name.strip()
    if payload.target_career is not None and payload.target_career.strip():
        current_user.target_career = payload.target_career.strip()
    current_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(current_user)
    return current_user

@router.delete("/me", status_code=status.HTTP_200_OK)
def delete_user_account(
    user_id: Optional[int] = None,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Hak untuk Dihapus (Right to be Forgotten - Bab 10 Blueprint & UU PDP).
    Menghapus seluruh profil, keterampilan, riwayat analisis, dan rencana belajar pengguna secara permanen.
    Jika token JWT disertakan, penghapusan dibatasi ketat hanya untuk pemilik token (anti-IDOR).
    """
    if token:
        target = _resolve_user_from_token(token, db)
        if user_id is not None and user_id != target.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Anda tidak memiliki izin untuk menghapus akun pengguna lain."
            )
    else:
        if settings.STRICT_AUTH:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Autentikasi Bearer JWT diperlukan untuk menghapus akun.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if user_id is not None:
            target = db.query(User).filter_by(id=user_id).first()
            if not target:
                raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")
        else:
            target = db.query(User).order_by(User.id.asc()).first()
            if not target:
                raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")

    if target.email and target.email.strip().lower() == settings.DEFAULT_USER_EMAIL.strip().lower():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun demo bawaan diproteksi dan tidak dapat dihapus. Silakan daftar akun baru untuk menguji penghapusan permanen (UU PDP)."
        )

    u_id = target.id
    u_name = target.name
    db.delete(target)
    db.commit()
    return {
        "status": "success",
        "message": f"Akun pengguna {u_name} (ID: {u_id}) beserta seluruh data portofolio dan riwayat analisis telah dihapus secara permanen.",
        "deleted_at": datetime.now(timezone.utc).isoformat()
    }

@router.get("/privacy-policy", response_model=PrivacyPolicyResponse)
def get_privacy_policy():
    """Mengambil klausul transparansi privasi data sesuai UU PDP No. 27/2022."""
    return PrivacyPolicyResponse(
        title="Kebijakan Privasi & Tata Kelola Data SkillGap Analyzer",
        version="1.0.0",
        last_updated="2026-10-30",
        disclaimer="Platform ini semata-mata ditujukan untuk evaluasi kesiapan kompetensi akademik dan portofolio koding mahasiswa, bukan alat otomatisasi penerimaan kerja industri.",
        data_retention_policy="Data profil dan riwayat analisis disimpan selama akun berstatus aktif dan akan dihapus secara kaskade ketika hak penghapusan permanen dipanggil. Apabila pengguna menggunakan fitur impor CV PDF, ekstraksi dilakukan sementara di memori (zero-retention) tanpa menyimpan berkas CV di disk maupun basis data.",
        user_rights=[
            "Hak Mengakses: Melihat seluruh data profil dan keterampilan tersimpan.",
            "Hak Memperbarui: Mengubah klaim level keahlian dan URL repositori mandiri.",
            "Hak Menghapus (Right to be Forgotten): Menghapus permanen seluruh jejak digital profil via DELETE /api/auth/me sesuai UU PDP Pasal 8 & 43."
        ],
        anonymization_status="Data lowongan kerja acuan (test corpus) dikurasi dari sumber portal publik berizin non-komersial dan dianonimkan."
    )
