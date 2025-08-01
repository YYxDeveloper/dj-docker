#!/bin/bash

# MySQL 備份腳本
# 作者：Vigor Django 專案
# 日期：$(date +%Y-%m-%d)

# 設定變數
BACKUP_DIR="$(dirname "$0")"
BACKUP_NAME="vigordb.sql"
COMPRESSED_BACKUP="${BACKUP_NAME}.gz"

# 資料庫連線設定
DB_HOST="localhost"
DB_PORT="3306"
DB_NAME="vigordb"
DB_USER="host1"
DB_PASSWORD="qwe123"

# 顏色設定
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 函數：顯示訊息
print_message() {
    echo -e "${GREEN}[$(date +%Y-%m-%d\ %H:%M:%S)] $1${NC}"
}

print_error() {
    echo -e "${RED}[錯誤] $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}[警告] $1${NC}"
}

# 函數：檢查 Docker 容器狀態
check_docker_container() {
    if ! docker ps | grep -q "mysql_container"; then
        print_error "MySQL 容器未運行，請先啟動 Docker 容器"
        print_message "執行命令：docker-compose up -d"
        exit 1
    fi
}

# 函數：清理舊備份檔案
cleanup_old_backup() {
    print_message "清理舊備份檔案..."
    
    # 刪除舊的 SQL 檔案
    if [ -f "$BACKUP_DIR/daily/$BACKUP_NAME" ]; then
        rm "$BACKUP_DIR/daily/$BACKUP_NAME"
        print_message "已刪除舊的 SQL 檔案"
    fi
    
    # 刪除舊的壓縮檔案
    if [ -f "$BACKUP_DIR/daily/$COMPRESSED_BACKUP" ]; then
        rm "$BACKUP_DIR/daily/$COMPRESSED_BACKUP"
        print_message "已刪除舊的壓縮檔案"
    fi
}

# 函數：完整備份
full_backup() {
    print_message "開始完整備份..."
    
    # 清理舊備份檔案
    cleanup_old_backup
    
    # 使用 Docker 執行 mysqldump
    docker exec mysql_container mysqldump \
        -h localhost \
        -u "$DB_USER" \
        -p"$DB_PASSWORD" \
        --single-transaction \
        --routines \
        --triggers \
        --events \
        --add-drop-database \
        --create-options \
        --complete-insert \
        --extended-insert \
        "$DB_NAME" > "$BACKUP_DIR/daily/$BACKUP_NAME"
    
    if [ $? -eq 0 ]; then
        print_message "完整備份完成：$BACKUP_NAME"
        
        # 壓縮備份檔案
        gzip "$BACKUP_DIR/daily/$BACKUP_NAME"
        print_message "備份檔案已壓縮：$COMPRESSED_BACKUP"
        
        # 顯示檔案大小
        FILE_SIZE=$(du -h "$BACKUP_DIR/daily/$COMPRESSED_BACKUP" | cut -f1)
        print_message "備份檔案大小：$FILE_SIZE"
        
        # 顯示備份時間
        print_message "備份時間：$(date)"
    else
        print_error "備份失敗"
        exit 1
    fi
}

# 主程式
main() {
    print_message "=== MySQL 備份腳本 ==="
    print_message "備份時間：$(date)"
    print_message "備份目錄：$BACKUP_DIR"
    print_message "備份檔案：$COMPRESSED_BACKUP"
    
    # 檢查 Docker 容器
    check_docker_container
    
    # 建立備份目錄（如果不存在）
    mkdir -p "$BACKUP_DIR/daily"
    
    # 執行完整備份
    full_backup
    
    print_message "=== 備份完成 ==="
}

# 執行主程式
main "$@" 