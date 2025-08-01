# MySQL 備份資料夾

## 資料夾結構
```
mysql_backups/
├── README.md              # 本說明文件
├── manual_backup.sh       # 手動備份腳本
├── backup_utils.py        # 備份工具函數
├── init_db.sh             # Docker 容器初始化腳本
├── daily/                 # 每日備份
│   └── vigordb.sql.gz    # 主要備份檔案（自動導入用）
└── static_sql/            # 靜態 SQL 檔案
    ├── schema/            # 資料庫結構
    ├── data/              # 資料匯出
    └── procedures/        # 預存程序
```

## 備份類型
- **完整備份**：包含所有資料庫和表格
- **結構備份**：僅包含資料庫結構（不含資料）
- **資料備份**：僅包含特定表格的資料

## 使用方式

### 1. Docker 自動導入（推薦）
MySQL 容器會在首次啟動時自動導入 `daily/vigordb.sql.gz` 備份檔案：

```bash
# 啟動所有服務（包含自動導入）
docker-compose up -d

# 查看導入日誌
docker-compose logs mysql
```

**自動導入流程**：
1. MySQL 容器啟動
2. 初始化腳本 `init_db.sh` 自動執行
3. 解壓縮 `vigordb.sql.gz` 並導入資料庫
4. 每次啟動都會重新導入備份檔案

### 2. 手動備份
執行 `./manual_backup.sh` 進行手動備份

### 3. 靜態 SQL
查看 `static_sql/` 資料夾中的 SQL 檔案進行手動導入

## 檔案說明

### init_db.sh
Docker 容器初始化腳本，功能包括：
- 等待 MySQL 服務完全啟動
- 每次啟動都重新導入備份檔案
- 解壓縮並導入 `.gz` 備份檔案

### vigordb.sql.gz
主要備份檔案，位於 `daily/` 資料夾中，會被 Docker 容器自動導入。

## 注意事項
- 每次執行 `docker-compose up` 都會重新導入備份檔案
- 現有資料庫內容會被備份檔案覆蓋
- 備份檔案會自動解壓縮並導入到 `vigordb` 資料庫 