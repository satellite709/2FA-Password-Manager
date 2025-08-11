#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
비밀번호 관리 프로그램
안전한 비밀번호 저장 및 관리를 위한 애플리케이션
"""

import sys
import os
import logging
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
import signal

def setup_logging():
    """로깅 설정"""
    # 로그 디렉토리 생성
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 로깅 설정
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'password_manager.log'), encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def setup_app_properties(app):
    """애플리케이션 속성 설정"""
    app.setApplicationName("비밀번호 관리자")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("SecureVault")
    
    # 고해상도 디스플레이 지원
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # 아이콘 설정 (아이콘 파일이 있다면)
    icon_path = "resources/icon.ico"
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

def handle_exception(exc_type, exc_value, exc_traceback):
    """전역 예외 처리기"""
    if issubclass(exc_type, KeyboardInterrupt):
        # Ctrl+C 처리
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    logging.error("예상치 못한 오류 발생", exc_info=(exc_type, exc_value, exc_traceback))
    
    # 사용자에게 오류 알림
    error_msg = f"예상치 못한 오류가 발생했습니다:\n{exc_type.__name__}: {exc_value}"
    QMessageBox.critical(None, "오류", error_msg)

def signal_handler(signum, frame):
    """시그널 처리기 (Ctrl+C 등)"""
    logging.info("프로그램 종료 신호 수신")
    QApplication.quit()

def check_dependencies():
    """필수 의존성 확인"""
    required_modules = ['PyQt5', 'cryptography']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        error_msg = f"다음 모듈들이 설치되지 않았습니다: {', '.join(missing_modules)}\n"
        error_msg += "pip install PyQt5 cryptography 로 설치해주세요."
        print(error_msg)
        sys.exit(1)

def main():
    """메인 함수"""
    # 의존성 확인
    check_dependencies()
    
    # 로깅 설정
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("비밀번호 관리 프로그램 시작")
    
    try:
        # 전역 예외 처리기 설정
        sys.excepthook = handle_exception
        
        # 시그널 처리기 설정
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # 애플리케이션 생성
        app = QApplication(sys.argv)
        
        # 애플리케이션 속성 설정
        setup_app_properties(app)
        
        # UI 모듈 동적 임포트 (순환 참조 방지)
        try:
            from ui import PasswordManagerUI
        except ImportError as e:
            logger.error(f"UI 모듈 임포트 실패: {e}")
            QMessageBox.critical(None, "오류", f"UI 모듈을 로드할 수 없습니다: {e}")
            sys.exit(1)
        
        # 메인 윈도우 생성
        try:
            window = PasswordManagerUI()
            window.show()
            logger.info("메인 윈도우 생성 완료")
        except Exception as e:
            logger.error(f"메인 윈도우 생성 실패: {e}")
            QMessageBox.critical(None, "오류", f"프로그램을 시작할 수 없습니다: {e}")
            sys.exit(1)
        
        # 애플리케이션 실행
        logger.info("애플리케이션 이벤트 루프 시작")
        exit_code = app.exec_()
        
        logger.info(f"프로그램 종료 (exit code: {exit_code})")
        return exit_code
        
    except Exception as e:
        logger.error(f"프로그램 실행 중 치명적 오류: {e}")
        try:
            QMessageBox.critical(None, "치명적 오류", f"프로그램을 실행할 수 없습니다: {e}")
        except:
            print(f"치명적 오류: {e}")
        return 1
    
    finally:
        # 정리 작업
        logger.info("프로그램 정리 작업 수행")
        # 여기서 필요한 정리 작업 수행 (임시 파일 삭제, 캐시 클리어 등)

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)