# Cisco Network Automation Lab

這是一個 Cisco switch 網路自動化練習專案，示範如何用 Ansible 設定 MOTD banner，以及用 Python/Paramiko 備份設備的 running configuration。

## Portfolio Position

This repository is the network operations and automation project in my portfolio. It is separate from the SOC triage and log analysis projects: the goal here is to show hands-on networking practice with Cisco IOS, Ansible, SSH, and configuration backup.

It supports my network security direction by connecting CCNA-level networking knowledge with practical automation skills.

## 專案內容

- `ansible/banner.yml`: 使用 Ansible `cisco.ios` collection 設定 Cisco IOS MOTD banner。
- `inventory/hosts.example.yml`: Ansible inventory 範本，不包含真實帳密。
- `scripts/save_running_config.py`: 透過 SSH 執行 `show running-config` 並將輸出存成檔案。
- `samples/running_config_sanitized.txt`: 已去識別化的 running config 範例。

## 環境需求

- Python 3.10+
- Ansible
- Cisco IOS 裝置或模擬器
- 可 SSH 連線到設備

安裝 Python 套件：

```bash
pip install -r requirements.txt
```

安裝 Ansible collection：

```bash
ansible-galaxy collection install -r requirements.yml
```

## 使用方式

先複製 inventory 範本：

```bash
cp inventory/hosts.example.yml inventory/hosts.yml
```

編輯 `inventory/hosts.yml`，填入你的 lab switch IP、帳號與密碼。這個檔案已被 `.gitignore` 排除，不會上傳到 GitHub。

執行 Ansible playbook：

```bash
ansible-playbook ansible/banner.yml
```

備份 running config：

```bash
cp .env.example .env

# 編輯 .env 後載入環境變數
set -a
source .env
set +a

python scripts/save_running_config.py --legacy-ssh
```

輸出預設會存到 `outputs/running_config.txt`，該資料夾也已被 `.gitignore` 排除。

## 安全注意事項

不要把真實設備的 inventory、密碼、running config、憑證、secret hash 或本機 IDE 設定上傳到公開 repo。本專案只保留範本與去識別化範例，真實 lab 檔案請放在 `private/` 或 `outputs/`。
