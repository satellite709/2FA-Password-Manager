import sys
import base64
import random
import string
import logging

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QLabel, QDialog,
    QFormLayout, QLineEdit, QCheckBox, QTextEdit, QTabWidget,
    QMessageBox, QAction, QMenu
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap

# ==============================================================================
# 로깅 설정
# ==============================================================================
logging.basicConfig(level=logging.INFO,
                    format='[%(asctime)s] [%(levelname)s] %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S')
logger = logging.getLogger(__name__)

# ==============================================================================
# 더미 클래스 및 오류 정의 (실제 기능은 여기에 구현해야 합니다)
# ==============================================================================

class VaultError(Exception):
    """볼트 관리 관련 오류"""
    pass

class OTPError(Exception):
    """OTP 생성 관련 오류"""
    pass

class VaultManager:
    """
    볼트 데이터(암호화된 JSON)를 로드하고 저장하는 역할을 담당하는 더미 클래스.
    실제 구현 시, 파일 I/O 및 데이터 처리 로직을 추가해야 합니다.
    """
    def load_vault(self, encryption_key):
        logger.info("더미 VaultManager: 볼트 데이터를 로드합니다.")
        return {} # 테스트를 위해 빈 딕셔너리 반환

    def save_vault(self, vault_data, encryption_key):
        logger.info("더미 VaultManager: 볼트 데이터를 저장합니다.")
        # 실제로는 데이터를 암호화하여 파일에 저장하는 로직이 필요
        return True

    def create_backup(self, vault_data, encryption_key):
        logger.info("더미 VaultManager: 백업을 생성합니다.")
        # 실제로는 볼트 데이터의 백업 파일을 생성하는 로직이 필요
        return "backup_path/dummy_backup.json"

class EncryptionManager:
    """
    데이터 암호화/복호화 및 암호 키 파생을 담당하는 더미 클래스.
    실제 구현 시, cryptography 라이브러리 등을 사용해 로직을 추가해야 합니다.
    """
    def generate_encryption_key(self, master_key):
        logger.info("더미 EncryptionManager: 암호화 키를 생성합니다.")
        return master_key.encode('utf-8')

    def encrypt(self, data, key):
        logger.info("더미 EncryptionManager: 데이터를 암호화합니다.")
        # 실제 암호화 로직
        return data

    def decrypt(self, encrypted_data, key):
        logger.info("더미 EncryptionManager: 데이터를 복호화합니다.")
        # 실제 복호화 로직
        return encrypted_data

    def clear_cache(self):
        logger.info("더미 EncryptionManager: 캐시를 지웁니다.")
        pass

class OTPManager:
    """
    OTP(One-Time Password) 생성 및 QR 코드 생성을 담당하는 더미 클래스.
    실제 구현 시, pyotp 라이브러리 등을 사용해 로직을 추가해야 합니다.
    """
    def get_current_otp(self, secret):
        logger.info(f"더미 OTPManager: {secret}에 대한 OTP를 생성합니다.")
        # 실제로는 pyotp.TOTP(secret).now() 같은 코드가 필요
        return "123456"

    def get_otp_remaining_time(self, secret):
        logger.info(f"더미 OTPManager: OTP 남은 시간을 계산합니다.")
        # 실제로는 pyotp.TOTP(secret).provisioning_uri() 같은 코드가 필요
        return random.randint(1, 30)

    def generate_qr_code(self, secret, service_name):
        logger.info("더미 OTPManager: QR 코드를 생성합니다.")
        # 실제로는 pyqrcode 등을 사용해 QR 코드를 생성하는 로직이 필요
        return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="

    def generate_secret_key(self):
        logger.info("더미 OTPManager: 시크릿 키를 생성합니다.")
        # 실제로는 pyotp.random_base32() 같은 코드가 필요
        return "JBSWY3DPEHPK3PXP"
        
# ==============================================================================
# AccountDialog 클래스 (계정 추가/편집 대화상자)
# ==============================================================================
class AccountDialog(QDialog):
    """
    계정 추가/편집 대화상자
    """
    def __init__(self, parent=None, otp_manager=None, account_data=None):
        super().__init__(parent)
        self.otp_manager = otp_manager
        self.account_data = account_data if account_data else {}
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("계정 정보" if self.account_data else "새 계정 추가")
        self.setModal(True)
        self.resize(500, 450)

        layout = QVBoxLayout(self)
        tab_widget = QTabWidget()

        # 기본 정보 탭
        tab_basic = QWidget()
        form_basic = QFormLayout(tab_basic)
        form_basic.setLabelAlignment(Qt.AlignRight)

        self.service_input = QLineEdit()
        self.service_input.setPlaceholderText("예: Gmail, Facebook, ...")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("사용자명 또는 이메일")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("비밀번호")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://...")
        self.show_password_cb = QCheckBox("비밀번호 표시")
        self.show_password_cb.toggled.connect(
            lambda checked: self.password_input.setEchoMode(
                QLineEdit.Normal if checked else QLineEdit.Password
            )
        )

        form_basic.addRow("서비스명*:", self.service_input)
        form_basic.addRow("사용자명*:", self.username_input)
        form_basic.addRow("비밀번호*:", self.password_input)
        form_basic.addRow("URL:", self.url_input)
        form_basic.addRow("", self.show_password_cb)
        tab_widget.addTab(tab_basic, "기본 정보")

        # OTP 탭
        tab_otp = QWidget()
        otp_layout = QFormLayout(tab_otp)
        otp_layout.setLabelAlignment(Qt.AlignRight)
        
        self.otp_enabled_cb = QCheckBox("OTP 사용")
        self.otp_secret_input = QLineEdit()
        self.otp_secret_input.setPlaceholderText("OTP 시크릿 키")
        self.btn_generate_otp_secret = QPushButton("시크릿 키 생성")
        self.btn_generate_otp_secret.clicked.connect(self.generate_otp_secret)
        
        otp_layout.addRow(self.otp_enabled_cb)
        otp_layout.addRow("시크릿 키:", self.otp_secret_input)
        otp_layout.addRow("", self.btn_generate_otp_secret)
        tab_widget.addTab(tab_otp, "OTP")

        # 메모 탭
        tab_notes = QWidget()
        notes_layout = QVBoxLayout(tab_notes)
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("메모를 입력하세요.")
        notes_layout.addWidget(self.notes_input)
        tab_widget.addTab(tab_notes, "메모")

        layout.addWidget(tab_widget)
        btn_layout = QHBoxLayout()
        self.btn_generate_password = QPushButton("비밀번호 생성")
        self.btn_save = QPushButton("저장")
        self.btn_cancel = QPushButton("취소")
        self.btn_generate_password.clicked.connect(self.generate_password)
        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_generate_password.setStyleSheet("background-color: #3f51b5; color: white; padding: 8px; border-radius: 5px;")
        self.btn_save.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px; border-radius: 5px;")
        self.btn_cancel.setStyleSheet("background-color: #f44336; color: white; padding: 8px; border-radius: 5px;")

        btn_layout.addWidget(self.btn_generate_password)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

        if self.account_data:
            self.load_account_data()

    def load_account_data(self):
        """편집 모드일 때 기존 데이터를 불러옵니다."""
        self.service_input.setText(self.account_data.get('service', ''))
        self.username_input.setText(self.account_data.get('username', ''))
        self.password_input.setText(self.account_data.get('password', ''))
        self.url_input.setText(self.account_data.get('url', ''))
        self.notes_input.setText(self.account_data.get('notes', ''))
        otp_enabled = self.account_data.get('otp_enabled', False)
        self.otp_enabled_cb.setChecked(otp_enabled)
        self.otp_secret_input.setText(self.account_data.get('otp_secret', ''))

    def get_account_data(self):
        """대화상자의 입력 데이터를 딕셔너리로 반환합니다."""
        return {
            "service": self.service_input.text().strip(),
            "username": self.username_input.text().strip(),
            "password": self.password_input.text(),
            "url": self.url_input.text().strip(),
            "notes": self.notes_input.toPlainText().strip(),
            "otp_enabled": self.otp_enabled_cb.isChecked(),
            "otp_secret": self.otp_secret_input.text().strip()
        }

    def generate_password(self):
        """강력한 랜덤 비밀번호를 생성하여 입력 필드에 채웁니다."""
        chars = string.ascii_letters + string.digits + string.punctuation
        while True:
            pwd = ''.join(random.choice(chars) for _ in range(16))
            if (any(c.islower() for c in pwd) and
                any(c.isupper() for c in pwd) and
                any(c.isdigit() for c in pwd) and
                any(c in string.punctuation for c in pwd)):
                break
        self.password_input.setText(pwd)
        
    def generate_otp_secret(self):
        """새로운 OTP 시크릿 키를 생성하여 입력 필드에 채웁니다."""
        try:
            secret = self.otp_manager.generate_secret_key()
            self.otp_secret_input.setText(secret)
            QMessageBox.information(self, "완료", "새로운 OTP 시크릿 키가 생성되었습니다.")
        except OTPError as e:
            QMessageBox.critical(self, "오류", f"시크릿 키 생성에 실패했습니다: {e}")

# ==============================================================================
# AccountDetailWidget 클래스 (계정 상세 정보 위젯)
# ==============================================================================
class AccountDetailWidget(QWidget):
    """
    계정 상세 정보를 표시하는 위젯
    """
    def __init__(self, service_name, account_data, otp_manager):
        super().__init__()
        self.service_name = service_name
        self.account_data = account_data
        self.otp_manager = otp_manager
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title_label = QLabel(f"<b>{self.service_name}</b>")
        title_label.setStyleSheet("font-size: 20pt; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)

        tab_widget = QTabWidget()

        # 기본 정보 탭
        tab_basic = QWidget()
        form_basic = QFormLayout(tab_basic)
        form_basic.setLabelAlignment(Qt.AlignRight)

        lbl_username = QLabel(f"<b>사용자명:</b> {self.account_data.get('username', '')}")
        lbl_url = QLabel(f"<b>URL:</b> <a href='{self.account_data.get('url', '')}'>{self.account_data.get('url', '')}</a>")
        lbl_url.setOpenExternalLinks(True)

        # 비밀번호 관련 UI
        password_layout = QHBoxLayout()
        self.lbl_password = QLabel("<b>비밀번호:</b> ********")
        self.lbl_password.setStyleSheet("font-family: 'Courier New', Courier, monospace;")
        self.btn_copy_password = QPushButton("복사")
        self.btn_show_password = QPushButton("보기")
        self.btn_show_password.clicked.connect(self.toggle_password_visibility)
        self.btn_copy_password.clicked.connect(self.copy_password)
        password_layout.addWidget(self.lbl_password)
        password_layout.addStretch()
        password_layout.addWidget(self.btn_show_password)
        password_layout.addWidget(self.btn_copy_password)
        
        form_basic.addRow(lbl_username)
        form_basic.addRow(lbl_url)
        form_basic.addRow("", password_layout)

        tab_widget.addTab(tab_basic, "기본 정보")
        
        # OTP 탭
        tab_otp = QWidget()
        otp_layout = QVBoxLayout(tab_otp)
        otp_layout.setAlignment(Qt.AlignCenter)
        
        self.otp_secret = self.account_data.get('otp_secret', '')
        self.otp_enabled = self.account_data.get('otp_enabled', False)

        if self.otp_enabled and self.otp_secret:
            lbl_title = QLabel("2단계 인증(OTP)")
            lbl_title.setStyleSheet("font-size: 16pt; font-weight: bold; margin-bottom: 10px;")
            
            self.lbl_otp_code = QLabel()
            self.lbl_otp_code.setStyleSheet("font-size: 48pt; font-weight: bold; color: #1a73e8; margin: 10px;")
            self.lbl_otp_code.setAlignment(Qt.AlignCenter)

            self.lbl_remaining_time = QLabel()
            self.lbl_remaining_time.setAlignment(Qt.AlignCenter)
            self.lbl_remaining_time.setStyleSheet("font-size: 14pt;")

            btn_qr_code = QPushButton("QR 코드 보기")
            btn_qr_code.clicked.connect(self.show_qr_code)
            btn_qr_code.setStyleSheet("background-color: #007bff; color: white; padding: 8px; border-radius: 5px;")
            
            otp_layout.addWidget(lbl_title)
            otp_layout.addWidget(self.lbl_otp_code)
            otp_layout.addWidget(self.lbl_remaining_time)
            otp_layout.addStretch()
            otp_layout.addWidget(btn_qr_code)
            
            self.otp_timer = QTimer(self)
            self.otp_timer.timeout.connect(self.update_otp_display)
            self.otp_timer.start(1000) # 1초마다 업데이트
            
            self.update_otp_display() # 초기 화면 갱신
        else:
            lbl_no_otp = QLabel("이 계정은 OTP 기능이 활성화되어 있지 않습니다.")
            lbl_no_otp.setAlignment(Qt.AlignCenter)
            lbl_no_otp.setStyleSheet("color: #666; font-style: italic; font-size: 12pt;")
            otp_layout.addWidget(lbl_no_otp)
            
        tab_widget.addTab(tab_otp, "OTP")
        
        # 메모 탭
        tab_notes = QWidget()
        notes_layout = QVBoxLayout(tab_notes)
        self.notes_display = QTextEdit()
        self.notes_display.setReadOnly(True)
        self.notes_display.setText(self.account_data.get('notes', ''))
        notes_layout.addWidget(self.notes_display)
        tab_widget.addTab(tab_notes, "메모")

        layout.addWidget(tab_widget)
        
    def toggle_password_visibility(self):
        """비밀번호 가시성을 토글합니다."""
        current_text = self.btn_show_password.text()
        if current_text == "보기":
            self.lbl_password.setText(f"<b>비밀번호:</b> {self.account_data.get('password', '')}")
            self.btn_show_password.setText("숨기기")
        else:
            self.lbl_password.setText("<b>비밀번호:</b> ********")
            self.btn_show_password.setText("보기")
            
    def copy_password(self):
        """비밀번호를 클립보드에 복사합니다."""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.account_data.get('password', ''))
        QMessageBox.information(self, "알림", "비밀번호가 클립보드에 복사되었습니다.")
        
    def update_otp_display(self):
        """OTP 코드와 남은 시간을 실시간으로 갱신합니다."""
        try:
            current_otp = self.otp_manager.get_current_otp(self.otp_secret)
            remaining_time = self.otp_manager.get_otp_remaining_time(self.otp_secret)
            self.lbl_otp_code.setText(f"{current_otp}")
            self.lbl_remaining_time.setText(f"남은 시간: {remaining_time}초")
            
            if remaining_time <= 10:
                self.lbl_remaining_time.setStyleSheet("color: red; font-weight: bold; font-size: 14pt;")
            else:
                self.lbl_remaining_time.setStyleSheet("color: black; font-size: 14pt;")
                
        except OTPError as e:
            logger.error(f"OTP 갱신 실패: {e}")
            self.lbl_otp_code.setText("오류")
            self.lbl_remaining_time.setText("OTP 갱신 실패")
            self.otp_timer.stop()

    def show_qr_code(self):
        """QR 코드를 새 대화상자에 표시합니다."""
        try:
            qr_data_url = self.otp_manager.generate_qr_code(self.otp_secret, self.service_name)
            if qr_data_url:
                dialog = QDialog(self)
                dialog.setWindowTitle(f"{self.service_name} OTP QR 코드")
                dialog.setModal(True)
                dialog.setFixedSize(300, 350)
                layout = QVBoxLayout(dialog)
                
                label = QLabel("모바일 OTP 앱으로 스캔하세요.")
                label.setAlignment(Qt.AlignCenter)
                
                img_label = QLabel()
                pixmap = QPixmap()
                img_bytes = base64.b64decode(qr_data_url.split(",")[1])
                pixmap.loadFromData(img_bytes)
                img_label.setPixmap(pixmap.scaled(250, 250, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                img_label.setAlignment(Qt.AlignCenter)
                
                layout.addWidget(label)
                layout.addWidget(img_label)
                
                dialog.exec_()
            else:
                QMessageBox.warning(self, "경고", "QR 코드 생성에 실패했습니다.")
        except OTPError as e:
            QMessageBox.critical(self, "오류", f"QR 코드 생성에 실패했습니다: {e}")
            
# ==============================================================================
# PasswordManagerUI 클래스 (메인 윈도우)
# ==============================================================================
class PasswordManagerUI(QMainWindow):
    def __init__(self):
        super().__init__()
        # 더미 클래스 초기화
        self.vault_manager = VaultManager()
        self.encryption_manager = EncryptionManager()
        self.otp_manager = OTPManager()
        
        self.master_key = "dummy_master_key" # 실제로는 사용자 입력으로 받아야 함
        self.encryption_key = self.encryption_manager.generate_encryption_key(self.master_key)
        self.vault_data = self.vault_manager.load_vault(self.encryption_key)
        
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("2단계 인증 비밀번호 관리자")
        self.setGeometry(100, 100, 1000, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        
        # 왼쪽 패널: 계정 목록
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.list_widget = QListWidget()
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.itemClicked.connect(self.show_account_details)
        self.list_widget.customContextMenuRequested.connect(self.show_context_menu)
        
        left_layout.addWidget(QLabel("<h2><b>계정 목록</b></h2>"))
        left_layout.addWidget(self.list_widget)
        
        # 버튼 레이아웃
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("계정 추가")
        self.btn_backup = QPushButton("백업")
        self.btn_logout = QPushButton("로그아웃")
        
        self.btn_add.clicked.connect(self.add_account_dialog)
        self.btn_backup.clicked.connect(self.create_backup)
        self.btn_logout.clicked.connect(self.logout)

        self.btn_add.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; border-radius: 5px;")
        self.btn_backup.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; border-radius: 5px;")
        self.btn_logout.setStyleSheet("background-color: #f44336; color: white; padding: 10px; border-radius: 5px;")

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_backup)
        btn_layout.addWidget(self.btn_logout)
        
        left_layout.addLayout(btn_layout)
        
        # 오른쪽 패널: 상세 정보
        self.right_panel = QWidget()
        self.right_panel.setLayout(QVBoxLayout())
        
        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(self.right_panel, 2)
        
        self.refresh_account_list()
        
    def refresh_account_list(self):
        """계정 목록을 새로고침합니다."""
        self.list_widget.clear()
        
        # 키를 기준으로 정렬하여 목록에 추가
        sorted_items = sorted(self.vault_data.items(), key=lambda item: item[0].lower())
        
        for service_name, account_info in sorted_items:
            username = account_info.get('username', '알 수 없음')
            item_text = f"{service_name} ({username})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, service_name)
            self.list_widget.addItem(item)
            
        logger.debug(f"계정 목록 새로고침 완료: {len(self.vault_data)}개 항목")
        # 오른쪽 패널 초기화
        layout = self.right_panel.layout()
        if layout.count() > 0:
            for i in reversed(range(layout.count())):
                widget_to_remove = layout.itemAt(i).widget()
                if widget_to_remove:
                    widget_to_remove.deleteLater()
                    
        self.detail_label = QLabel("계정을 선택하여 상세 정보를 확인하세요.")
        self.detail_label.setAlignment(Qt.AlignCenter)
        self.detail_label.setStyleSheet("color: #666; font-size: 14pt; margin: 50px;")
        layout.addWidget(self.detail_label)

    def show_context_menu(self, position):
        """계정 목록 아이템에 대한 컨텍스트 메뉴를 표시합니다."""
        item = self.list_widget.itemAt(position)
        if item:
            menu = QMenu()
            edit_action = QAction("편집", self)
            edit_action.triggered.connect(lambda: self.edit_account(item))
            delete_action = QAction("삭제", self)
            delete_action.triggered.connect(lambda: self.delete_account(item))
            menu.addAction(edit_action)
            menu.addAction(delete_action)
            menu.exec_(self.list_widget.mapToGlobal(position))

    def add_account_dialog(self):
        """새 계정 추가 대화상자를 엽니다."""
        dialog = AccountDialog(self, self.otp_manager)
        if dialog.exec_() == QDialog.Accepted:
            account_data = dialog.get_account_data()
            self.add_account(account_data)

    def add_account(self, account_data):
        """새 계정 데이터를 볼트에 추가하고 저장합니다."""
        try:
            service_name = account_data['service']
            if not service_name:
                QMessageBox.warning(self, "경고", "서비스 이름을 입력해주세요.")
                return

            if service_name in self.vault_data:
                reply = QMessageBox.question(
                    self, "확인",
                    f"'{service_name}' 계정이 이미 존재합니다. 덮어쓰시겠습니까?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply != QMessageBox.Yes:
                    return

            self.vault_data[service_name] = account_data
            self.vault_manager.save_vault(self.vault_data, self.encryption_key)

            self.refresh_account_list()
            QMessageBox.information(self, "완료", "계정이 성공적으로 추가되었습니다.")
            logger.info(f"계정 추가 완료: {service_name}")
        except Exception as e:
            logger.error(f"계정 추가 실패: {e}")
            QMessageBox.critical(self, "오류", f"계정 추가에 실패했습니다: {e}")

    def edit_account(self, item):
        """선택된 계정을 편집하는 대화상자를 엽니다."""
        service_name = item.data(Qt.UserRole)
        account_data = self.vault_data.get(service_name)

        if account_data:
            dialog = AccountDialog(self, self.otp_manager, account_data)
            if dialog.exec_() == QDialog.Accepted:
                updated_data = dialog.get_account_data()
                
                # 서비스명 변경 시 처리
                new_service_name = updated_data['service']
                if new_service_name != service_name:
                    if new_service_name in self.vault_data:
                        QMessageBox.warning(self, "경고", f"'{new_service_name}' 이름의 계정이 이미 존재합니다.")
                        return
                    del self.vault_data[service_name]
                
                self.vault_data[new_service_name] = updated_data
                self.vault_manager.save_vault(self.vault_data, self.encryption_key)
                self.refresh_account_list()
                logger.info(f"계정 편집 완료: {service_name} -> {new_service_name}")

    def delete_account(self, item):
        """선택된 계정을 삭제합니다."""
        service_name = item.data(Qt.UserRole)

        reply = QMessageBox.question(
            self, "확인",
            f"'{service_name}' 계정을 삭제하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                del self.vault_data[service_name]
                self.vault_manager.save_vault(self.vault_data, self.encryption_key)
                self.refresh_account_list()
                QMessageBox.information(self, "완료", "계정이 삭제되었습니다.")
                logger.info(f"계정 삭제 완료: {service_name}")
            except Exception as e:
                logger.error(f"계정 삭제 실패: {e}")
                QMessageBox.critical(self, "오류", f"계정 삭제에 실패했습니다: {e}")

    def show_account_details(self, item):
        """선택된 계정의 상세 정보를 오른쪽 패널에 표시합니다."""
        service_name = item.data(Qt.UserRole)
        account_data = self.vault_data.get(service_name)
        if not account_data:
            return
        
        self.update_detail_panel(service_name, account_data)

    def update_detail_panel(self, service_name, account_data):
        """오른쪽 상세 정보 패널의 내용을 갱신합니다."""
        layout = self.right_panel.layout()
        if layout.count() > 0:
            for i in reversed(range(layout.count())):
                widget_to_remove = layout.itemAt(i).widget()
                if widget_to_remove:
                    widget_to_remove.deleteLater()
        
        detail_widget = AccountDetailWidget(service_name, account_data, self.otp_manager)
        layout.addWidget(detail_widget)

    def create_backup(self):
        """볼트 데이터를 백업합니다."""
        try:
            backup_path = self.vault_manager.create_backup(self.vault_data, self.encryption_key)
            QMessageBox.information(self, "완료", f"백업이 생성되었습니다:\n{backup_path}")
        except VaultError as e:
            logger.error(f"백업 생성 실패: {e}")
            QMessageBox.critical(self, "오류", f"백업 생성에 실패했습니다: {e}")

    def logout(self):
        """로그아웃하고 로그인 화면으로 돌아갑니다."""
        reply = QMessageBox.question(
            self, "확인",
            "로그아웃 하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.master_key = None
            self.encryption_key = None
            self.vault_data = {}
            self.encryption_manager.clear_cache()
            logger.info("로그아웃 완료")
            # 이 부분은 로그인 화면을 다시 띄우는 로직으로 대체되어야 함
            QMessageBox.information(self, "안내", "로그아웃 되었습니다.")
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PasswordManagerUI()
    window.show()
    sys.exit(app.exec_())
