from app.models.User import User
from sqlalchemy.orm import Session
from datetime import timezone, datetime
import bcrypt
import uuid


class SchemaUserService:

    def __init__(self, db: Session, user: User):

        self.db = db
        self.user = user
    
    @staticmethod
    def _truncate_password(password: str) -> str:
        """Safely truncate password to 72 bytes for bcrypt"""
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            # Truncate at 72 bytes and decode back to string
            # Use 'ignore' to handle any cut-off multi-byte characters
            return password_bytes[:72].decode('utf-8', errors='ignore')
        return password

    def get_user_details(self, email: str):

        user = self.db.query(User).filter(User.email == email).first()

        return user

    def _save(self):

        print("=" * 50, end="\n")
        print(f"calling user save {self.user}")
        
        # Truncate password to 72 bytes (bcrypt limit)
        raw_password = self._truncate_password(self.user.password)
        print(f"Password length after truncation: {len(raw_password.encode('utf-8'))} bytes")
        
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
        
        # Ensure password is truncated to 72 bytes before hashing
        password = self._truncate_password(password)
        print(f"Hashing password of length: {len(password.encode('utf-8'))} bytes")
        
        try:
            # Use bcrypt directly
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            print("✅ Password hashed successfully")
            return hashed.decode('utf-8')
        except Exception as e:
            print(f"❌ Error hashing password: {str(e)}")
            raise

    def _validate_password(self, hashed_password: str, plain_password: str) -> bool:
        """Verify hashed password against plain password"""
        print("=" * 50, end="\n")
        print("Calling password verify method")
        
        # Truncate plain password to 72 bytes if needed (same as during hash)
        plain_password = self._truncate_password(plain_password)
        print(f"Plain password length: {len(plain_password.encode('utf-8'))} bytes")

        try:
            # Use bcrypt directly to verify
            result = bcrypt.checkpw(
                plain_password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
            print(f"✅ Password verification result: {result}")
            return result
        except Exception as e:
            print(f"❌ Password verification error: {str(e)}")
            return False
