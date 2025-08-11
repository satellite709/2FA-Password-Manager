import json
import os
import shutil

VAULT_FILE = "vault.json"
BACKUP_FILE = "vault_backup.json"

def load_vault():
    """vault.json 파일을 읽어서 dict로 반환합니다."""
    if not os.path.exists(VAULT_FILE):
        return {}
    with open(VAULT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_vault(data: dict):
    """dict 데이터를 vault.json 파일에 저장합니다."""
    with open(VAULT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def backup_vault():
    """vault.json 파일을 백업 파일로 복사합니다."""
    if os.path.exists(VAULT_FILE):
        shutil.copy(VAULT_FILE, BACKUP_FILE)
