#!/bin/bash

# 等待 MySQL 服務完全啟動
echo "等待 MySQL 服務啟動..."
while ! mysqladmin ping -h"localhost" -u"root" -p"$MYSQL_ROOT_PASSWORD" --silent; do
    sleep 2
done

echo "MySQL 服務已啟動"

# 檢查備份檔案是否存在
BACKUP_FILE="/docker-entrypoint-initdb.d/vigordb.sql.gz"
if [ -f "$BACKUP_FILE" ]; then
    echo "找到備份檔案，開始導入..."
    
    # 解壓縮並導入資料庫
    gunzip -c "$BACKUP_FILE" | mysql -u"root" -p"$MYSQL_ROOT_PASSWORD" vigordb
    
    if [ $? -eq 0 ]; then
        echo "資料庫導入成功"
    else
        echo "資料庫導入失敗"
        exit 1
    fi
else
    echo "未找到備份檔案 $BACKUP_FILE，跳過導入步驟"
fi

echo "初始化完成" 