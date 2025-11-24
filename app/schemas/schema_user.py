from app.models.User import User
from sqlalchemy.orm import Session
from datetime import timezone, datetime
from passlib.context import CryptContext
import uuid


class SchemaUserService:
    # Support both bcrypt and argon2 for backward compatibility
    pwd_context = CryptContext(schemes=["bcrypt", "argon2"], deprecated="auto")

    def __init__(self, db: Session, user: User):

        self.db = db
        self.user = user

    def get_user_details(self, email: str):

        user = self.db.query(User).filter(User.email == email).first()

        return user

    def _save(self):

        print("=" * 50, end="\n")
        print(f"calling user save {self.user}")
        
        # ✅ Get password and truncate to 72 bytes (bcrypt limit)
        raw_password = self.user.password
        password_bytes = raw_password.encode('utf-8')
        print(f"Raw password length: {len(password_bytes)} bytes")
        
        # Truncate to 72 bytes if needed
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
            raw_password = password_bytes.decode('utf-8', errors='ignore')
            print(f"Truncated password length: {len(raw_password.encode('utf-8'))} bytes")
        
        user = User(
            id=uuid.uuid4(),
            email=self.user.email,
            password_hash=self._hash_password(raw_password),
            created_at=datetime.now(timezone.utc),
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        print("=" * 50, end="\n")
        return {"id": str(user.id), "email": user.email}

    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt (password should already be <= 72 bytes)"""
        print("=" * 50, end="\n")
        print("calling hash password")
        
        # ✅ Ensure password is truncated to 72 bytes before hashing
        password_bytes = password.encode('utf-8')
        print(f"Hashing password of length: {len(password_bytes)} bytes")
        
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
            password = password_bytes.decode('utf-8', errors='ignore')
            print(f"Truncated password to: {len(password.encode('utf-8'))} bytes")
        
        try:
            hashed = self.pwd_context.hash(password)
            print("✅ Password hashed successfully")
            return hashed
        except Exception as e:
            print(f"❌ Error hashing password: {str(e)}")
            raise

    def _validate_password(self, hashed_password: str, plain_password: str) -> bool:
        """Verify hashed password against plain password (supports bcrypt and argon2)"""
        print("=" * 50, end="\n")
        print("Calling password verify method")
        
        plain_bytes = len(plain_password.encode('utf-8'))
        print(f"Plain password length: {plain_bytes} bytes")
        
        # ✅ Truncate plain password to 72 bytes if needed (same as during hash)
        if plain_bytes > 72:
            print("Password longer than 72 bytes, truncating...")
            plain_password = plain_password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
            print(f"Truncated to: {len(plain_password.encode('utf-8'))} bytes")

        try:
            # This will auto-detect the hash algorithm (bcrypt or argon2)
            result = self.pwd_context.verify(plain_password, hashed_password)
            print(f"✅ Password verification result: {result}")
            return result
        except Exception as e:
            print(f"❌ Password verification error: {str(e)}")
            return False
