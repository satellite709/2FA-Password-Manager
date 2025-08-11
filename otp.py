# 필요한 라이브러리들을 불러옵니다.
import json
import base64
import os
import time
from getpass import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import pyotp

# 파일 경로 및 환경 변수 설정
# 데이터는 암호화된 상태로 'data.json' 파일에 저장됩니다.
DATA_FILE = "data.json"
# 마스터 키 저장을 위한 파일입니다. 마스터 키는 프로그램의 핵심 보안 요소입니다.
MASTER_KEY_FILE = "master_key.key"
# 암호화에 사용될 salt 값을 설정합니다. 이 값은 보안을 위해 변경하지 않는 것이 좋습니다.
SALT = b'thisisalongsaltforourpasswordmanager'

class PasswordManager:
    """
    2단계 인증(2FA)을 지원하는 비밀번호 관리자 클래스입니다.
    암호화, 복호화, OTP 생성 및 사용자 인터페이스 기능을 제공합니다.
    """
    def __init__(self):
        self.fernet = None
        self.data = {}
        # 클래스가 초기화될 때 마스터 키와 데이터를 로드합니다.
        self.load_master_key_and_data()

    def generate_key_from_password(self, password):
        """
        사용자 비밀번호로부터 암호화 키를 생성합니다.
        보안 강화를 위해 PBKDF2HMAC 알고리즘을 사용합니다.
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=SALT,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key

    def load_master_key_and_data(self):
        """
        마스터 키 파일과 데이터 파일을 로드합니다.
        마스터 키가 없으면 새로 생성하도록 안내합니다.
        """
        if os.path.exists(MASTER_KEY_FILE):
            with open(MASTER_KEY_FILE, "rb") as f:
                self.fernet = Fernet(f.read())
            self.load_data()
        else:
            print("마스터 키 파일이 없습니다. 프로그램을 초기화해야 합니다.")
            print("1. 새 마스터 키 생성")
            print("2. 프로그램 종료")
            choice = input("선택: ")
            if choice == '1':
                self.setup_new_master_key()
                self.save_data()
            else:
                exit()

    def setup_new_master_key(self):
        """
        새로운 마스터 키를 설정하고 파일에 저장합니다.
        """
        while True:
            password = getpass("새 마스터 비밀번호를 설정해주세요: ")
            password_confirm = getpass("마스터 비밀번호를 다시 입력해주세요: ")
            if password == password_confirm:
                key = self.generate_key_from_password(password)
                with open(MASTER_KEY_FILE, "wb") as f:
                    f.write(key)
                self.fernet = Fernet(key)
                print("마스터 키가 성공적으로 설정되었습니다.")
                break
            else:
                print("비밀번호가 일치하지 않습니다. 다시 시도해주세요.")

    def load_data(self):
        """
        암호화된 데이터 파일을 불러와 복호화합니다.
        """
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "rb") as f:
                encrypted_data = f.read()
            try:
                decrypted_data = self.fernet.decrypt(encrypted_data)
                self.data = json.loads(decrypted_data)
            except Exception as e:
                print("데이터 복호화에 실패했습니다. 마스터 비밀번호가 올바르지 않거나 파일이 손상되었습니다.")
                print(f"오류: {e}")
                exit()
        else:
            self.data = {}
        
    def save_data(self):
        """
        현재 데이터를 암호화하여 파일에 저장합니다.
        """
        try:
            encrypted_data = self.fernet.encrypt(json.dumps(self.data).encode())
            with open(DATA_FILE, "wb") as f:
                f.write(encrypted_data)
            print("데이터가 성공적으로 저장되었습니다.")
        except Exception as e:
            print(f"데이터 암호화 또는 저장 중 오류가 발생했습니다: {e}")

    def add_account(self):
        """
        새로운 계정 정보를 추가합니다.
        """
        service = input("서비스명: ")
        username = input("아이디: ")
        password = getpass("비밀번호: ")
        # 2단계 인증 키는 선택 사항입니다.
        fa_key = input("2FA 키 (없으면 엔터): ")
        
        self.data[service] = {
            "username": username,
            "password": password,
            "2fa_key": fa_key
        }
        self.save_data()
        print(f"'{service}' 계정이 추가되었습니다.")

    def view_accounts(self):
        """
        저장된 모든 계정 정보를 출력합니다.
        """
        if not self.data:
            print("저장된 계정이 없습니다.")
            return

        print("\n--- 저장된 계정 목록 ---")
        for service, account in self.data.items():
            print(f"서비스명: {service}")
            print(f"  아이디: {account['username']}")
            print(f"  비밀번호: {account['password']}")
            print("-" * 20)

    def delete_account(self):
        """
        특정 계정 정보를 삭제합니다.
        """
        service = input("삭제할 서비스명을 입력하세요: ")
        if service in self.data:
            del self.data[service]
            self.save_data()
            print(f"'{service}' 계정이 삭제되었습니다.")
        else:
            print(f"'{service}' 계정을 찾을 수 없습니다.")

    def generate_otp(self):
        """
        2단계 인증 키를 이용하여 현재 OTP 코드를 생성하고 남은 시간을 표시합니다.
        """
        service = input("OTP를 생성할 서비스명을 입력하세요: ")
        if service in self.data and self.data[service]['2fa_key']:
            secret_key = self.data[service]['2fa_key']
            totp = pyotp.TOTP(secret_key)
            
            print("\n--- OTP 생성 ---")
            print(f"서비스명: {service}")
            
            while True:
                # 현재 OTP 코드를 생성합니다.
                otp_code = totp.now()
                # OTP 코드의 남은 시간을 pyotp 내장 함수로 계산하여 정확도를 높였습니다.
                remaining_time = totp.time_remaining()
                
                print(f"현재 OTP 코드: {otp_code} (남은 시간: {remaining_time}초)", end="\r")
                time.sleep(1)
        else:
            print(f"'{service}' 계정을 찾을 수 없거나 2FA 키가 설정되지 않았습니다.")

    def change_master_password(self):
        """
        마스터 비밀번호를 변경합니다.
        """
        old_password = getpass("기존 마스터 비밀번호를 입력하세요: ")
        try:
            # 기존 비밀번호로 키를 다시 생성하여 확인합니다.
            key = self.generate_key_from_password(old_password)
            Fernet(key).decrypt(self.fernet.encrypt(json.dumps(self.data).encode()))
            
            self.setup_new_master_key()
            self.save_data()
            
            print("마스터 비밀번호가 성공적으로 변경되었습니다.")
        except Exception:
            print("기존 마스터 비밀번호가 올바르지 않습니다.")

    def run(self):
        """
        프로그램의 메인 루프를 실행하여 사용자에게 메뉴를 제공합니다.
        """
        while True:
            print("\n--- 2FA 비밀번호 관리자 ---")
            print("1. 계정 등록")
            print("2. 계정 조회")
            print("3. 계정 삭제")
            print("4. OTP 생성")
            print("5. 마스터 비밀번호 변경")
            print("6. 프로그램 종료")
            choice = input("메뉴를 선택해주세요: ")

            if choice == '1':
                self.add_account()
            elif choice == '2':
                self.view_accounts()
            elif choice == '3':
                self.delete_account()
            elif choice == '4':
                self.generate_otp()
            elif choice == '5':
                self.change_master_password()
            elif choice == '6':
                print("프로그램을 종료합니다.")
                break
            else:
                print("올바른 메뉴를 선택해주세요.")

if __name__ == "__main__":
    pm = PasswordManager()
    pm.run()
