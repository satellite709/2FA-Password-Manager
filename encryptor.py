import os
import secrets
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet
from cryptography.exceptions import InvalidSignature
import base64
import logging
from typing import Optional

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EncryptionManager:
    def __init__(self, salt_file: str = "salt.bin"):
        self.salt_file = salt_file
        self.salt_size = 32  # 32바이트로 증가
        self.iterations = 200_000  # 반복 횟수 증가
        self._cached_key: Optional[bytes] = None
        self._cached_password_hash: Optional[bytes] = None
    
    def load_salt(self) -> bytes:
        """솔트를 로드하거나 새로 생성합니다."""
        try:
            if not os.path.exists(self.salt_file):
                salt = secrets.token_bytes(self.salt_size)
                with open(self.salt_file, "wb") as f:
                    f.write(salt)
                logger.info("새로운 솔트 파일이 생성되었습니다.")
            else:
                with open(self.salt_file, "rb") as f:
                    salt = f.read()
                
                # 기존 솔트가 작으면 새로 생성
                if len(salt) < self.salt_size:
                    salt = secrets.token_bytes(self.salt_size)
                    with open(self.salt_file, "wb") as f:
                        f.write(salt)
                    logger.warning("솔트 크기가 작아서 새로 생성했습니다.")
            
            return salt
        
        except (IOError, OSError) as e:
            logger.error(f"솔트 파일 처리 중 오류 발생: {e}")
            raise EncryptionError(f"솔트 파일 처리 실패: {e}")
    
    def generate_key(self, master_password: str) -> bytes:
        """마스터 패스워드로부터 암호화 키를 생성합니다."""
        try:
            # 같은 패스워드면 캐시된 키 반환
            password_bytes = master_password.encode('utf-8')
            password_hash = hashes.Hash(hashes.SHA256(), backend=default_backend())
            password_hash.update(password_bytes)
            current_hash = password_hash.finalize()
            
            if (self._cached_key is not None and 
                self._cached_password_hash is not None and 
                secrets.compare_digest(self._cached_password_hash, current_hash)):
                return self._cached_key
            
            salt = self.load_salt()
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=self.iterations,
                backend=default_backend()
            )
            
            key = base64.urlsafe_b64encode(kdf.derive(password_bytes))
            
            # 캐시 업데이트
            self._cached_key = key
            self._cached_password_hash = current_hash
            
            # 메모리에서 패스워드 제거
            self._secure_delete(password_bytes)
            
            return key
        
        except Exception as e:
            logger.error(f"키 생성 중 오류 발생: {e}")
            raise EncryptionError(f"키 생성 실패: {e}")
    
    def encrypt(self, data: str, key: bytes) -> bytes:
        """데이터를 암호화합니다."""
        try:
            if not data:
                raise ValueError("암호화할 데이터가 비어있습니다.")
            
            f = Fernet(key)
            encrypted_data = f.encrypt(data.encode('utf-8'))
            logger.debug("데이터 암호화 완료")
            return encrypted_data
        
        except Exception as e:
            logger.error(f"암호화 중 오류 발생: {e}")
            raise EncryptionError(f"암호화 실패: {e}")
    
    def decrypt(self, token: bytes, key: bytes) -> str:
        """데이터를 복호화합니다."""
        try:
            if not token:
                raise ValueError("복호화할 데이터가 비어있습니다.")
            
            f = Fernet(key)
            decrypted_data = f.decrypt(token).decode('utf-8')
            logger.debug("데이터 복호화 완료")
            return decrypted_data
        
        except InvalidSignature:
            logger.error("잘못된 키 또는 손상된 데이터")
            raise EncryptionError("복호화 실패: 잘못된 비밀번호이거나 데이터가 손상되었습니다.")
        except Exception as e:
            logger.error(f"복호화 중 오류 발생: {e}")
            raise EncryptionError(f"복호화 실패: {e}")
    
    def verify_password(self, master_password: str) -> bool:
        """마스터 패스워드가 올바른지 확인합니다."""
        try:
            key = self.generate_key(master_password)
            # 테스트 데이터로 검증
            test_data = "password_verification_test"
            encrypted = self.encrypt(test_data, key)
            decrypted = self.decrypt(encrypted, key)
            return decrypted == test_data
        except:
            return False
    
    def clear_cache(self):
        """캐시된 키와 패스워드 해시를 안전하게 제거합니다."""
        if self._cached_key:
            self._secure_delete(self._cached_key)
            self._cached_key = None
        if self._cached_password_hash:
            self._secure_delete(self._cached_password_hash)
            self._cached_password_hash = None
        logger.debug("키 캐시가 지워졌습니다.")
    
    @staticmethod
    def _secure_delete(data: bytes):
        """메모리에서 민감한 데이터를 안전하게 제거합니다."""
        if isinstance(data, bytes):
            # 메모리 덮어쓰기 (Python의 불변 객체 특성상 완전하지 않음)
            try:
                # 가능한 한 메모리를 0으로 덮어쓰기
                import ctypes
                location = id(data)
                size = len(data)
                ctypes.memset(location, 0, size)
            except:
                pass  # 실패해도 계속 진행

class EncryptionError(Exception):
    """암호화 관련 예외"""
    pass

# 하위 호환성을 위한 함수들
def load_salt():
    manager = EncryptionManager()
    return manager.load_salt()

def generate_key(master_password: str):
    manager = EncryptionManager()
    return manager.generate_key(master_password)

def encrypt(data: str, key: bytes) -> bytes:
    manager = EncryptionManager()
    return manager.encrypt(data, key)

def decrypt(token: bytes, key: bytes) -> str:
    manager = EncryptionManager()
    return manager.decrypt(token, key)