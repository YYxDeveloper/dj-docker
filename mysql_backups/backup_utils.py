#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL 備份工具函數
提供 Python 版本的備份功能
"""

import os
import sys
import subprocess
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MySQLBackupUtils:
    """MySQL 備份工具類別"""
    
    def __init__(self):
        self.backup_dir = os.path.dirname(os.path.abspath(__file__))
        self.date = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 資料庫設定
        self.db_config = {
            'host': 'localhost',
            'port': '3306',
            'database': 'vigordb',
            'user': 'host1',
            'password': 'qwe123'
        }
    
    def check_docker_container(self) -> bool:
        """檢查 Docker 容器是否運行"""
        try:
            result = subprocess.run(
                ['docker', 'ps', '--filter', 'name=mysql_container', '--format', '{{.Names}}'],
                capture_output=True,
                text=True,
                check=True
            )
            return 'mysql_container' in result.stdout
        except subprocess.CalledProcessError:
            logger.error("無法檢查 Docker 容器狀態")
            return False
    
    def execute_mysqldump(self, options: List[str], output_file: str) -> bool:
        """執行 mysqldump 命令"""
        try:
            # 基本 mysqldump 命令
            cmd = [
                'docker', 'exec', 'mysql_container', 'mysqldump',
                '-h', 'localhost',
                '-u', self.db_config['user'],
                f'-p{self.db_config["password"]}',
                *options,
                self.db_config['database']
            ]
            
            # 執行命令並重導向輸出到檔案
            with open(output_file, 'w') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
            
            if result.returncode == 0:
                logger.info(f"備份完成：{output_file}")
                return True
            else:
                logger.error(f"備份失敗：{result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"執行備份時發生錯誤：{str(e)}")
            return False
    
    def full_backup(self) -> bool:
        """完整備份"""
        logger.info("開始完整備份...")
        
        backup_file = os.path.join(
            self.backup_dir, 
            'daily', 
            f'vigordb_backup_{self.date}.sql'
        )
        
        options = [
            '--single-transaction',
            '--routines',
            '--triggers',
            '--events',
            '--add-drop-database',
            '--create-options',
            '--complete-insert',
            '--extended-insert'
        ]
        
        return self.execute_mysqldump(options, backup_file)
    
    def schema_backup(self) -> bool:
        """結構備份"""
        logger.info("開始結構備份...")
        
        backup_file = os.path.join(
            self.backup_dir,
            'static_sql',
            'schema',
            f'vigordb_schema_{self.date}.sql'
        )
        
        options = [
            '--no-data',
            '--routines',
            '--triggers',
            '--events',
            '--add-drop-database',
            '--create-options'
        ]
        
        return self.execute_mysqldump(options, backup_file)
    
    def data_backup(self) -> bool:
        """資料備份"""
        logger.info("開始資料備份...")
        
        backup_file = os.path.join(
            self.backup_dir,
            'static_sql',
            'data',
            f'vigordb_data_{self.date}.sql'
        )
        
        options = [
            '--no-create-info',
            '--complete-insert',
            '--extended-insert'
        ]
        
        return self.execute_mysqldump(options, backup_file)
    
    def table_backup(self, table_name: str) -> bool:
        """特定表格備份"""
        logger.info(f"開始備份表格：{table_name}")
        
        backup_file = os.path.join(
            self.backup_dir,
            'static_sql',
            'data',
            f'{table_name}_backup_{self.date}.sql'
        )
        
        options = [
            '--single-transaction',
            '--complete-insert',
            '--extended-insert'
        ]
        
        # 修改命令以備份特定表格
        try:
            cmd = [
                'docker', 'exec', 'mysql_container', 'mysqldump',
                '-h', 'localhost',
                '-u', self.db_config['user'],
                f'-p{self.db_config["password"]}',
                *options,
                self.db_config['database'],
                table_name
            ]
            
            with open(backup_file, 'w') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
            
            if result.returncode == 0:
                logger.info(f"表格備份完成：{backup_file}")
                return True
            else:
                logger.error(f"表格備份失敗：{result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"執行表格備份時發生錯誤：{str(e)}")
            return False
    
    def compress_backup(self, file_path: str) -> bool:
        """壓縮備份檔案"""
        try:
            import gzip
            import shutil
            
            with open(file_path, 'rb') as f_in:
                with gzip.open(f'{file_path}.gz', 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            
            # 刪除原始檔案
            os.remove(file_path)
            logger.info(f"備份檔案已壓縮：{file_path}.gz")
            return True
            
        except Exception as e:
            logger.error(f"壓縮檔案時發生錯誤：{str(e)}")
            return False
    
    def cleanup_old_backups(self, days: int = 7) -> None:
        """清理舊備份檔案"""
        logger.info(f"清理 {days} 天前的備份檔案...")
        
        import time
        current_time = time.time()
        cutoff_time = current_time - (days * 24 * 60 * 60)
        
        for root, dirs, files in os.walk(self.backup_dir):
            for file in files:
                if file.endswith('.sql') or file.endswith('.sql.gz'):
                    file_path = os.path.join(root, file)
                    if os.path.getmtime(file_path) < cutoff_time:
                        try:
                            os.remove(file_path)
                            logger.info(f"已刪除舊備份：{file}")
                        except Exception as e:
                            logger.error(f"刪除檔案失敗：{file} - {str(e)}")
    
    def list_backups(self) -> Dict[str, List[str]]:
        """列出所有備份檔案"""
        backups = {
            'daily': [],
            'weekly': [],
            'monthly': [],
            'schema': [],
            'data': []
        }
        
        for backup_type in backups.keys():
            backup_path = os.path.join(self.backup_dir, backup_type)
            if os.path.exists(backup_path):
                for file in os.listdir(backup_path):
                    if file.endswith('.sql') or file.endswith('.sql.gz'):
                        backups[backup_type].append(file)
        
        return backups
    
    def restore_backup(self, backup_file: str) -> bool:
        """還原備份檔案"""
        logger.info(f"開始還原備份：{backup_file}")
        
        try:
            # 檢查檔案是否存在
            if not os.path.exists(backup_file):
                logger.error(f"備份檔案不存在：{backup_file}")
                return False
            
            # 如果是壓縮檔案，先解壓
            if backup_file.endswith('.gz'):
                import gzip
                import tempfile
                
                with gzip.open(backup_file, 'rt') as f_in:
                    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.sql') as f_out:
                        f_out.write(f_in.read())
                        temp_file = f_out.name
                
                backup_file = temp_file
            
            # 執行還原
            cmd = [
                'docker', 'exec', '-i', 'mysql_container', 'mysql',
                '-h', 'localhost',
                '-u', self.db_config['user'],
                f'-p{self.db_config["password"]}',
                self.db_config['database']
            ]
            
            with open(backup_file, 'r') as f:
                result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, text=True)
            
            # 清理臨時檔案
            if backup_file.endswith('.sql') and 'temp' in backup_file:
                os.unlink(backup_file)
            
            if result.returncode == 0:
                logger.info("備份還原完成")
                return True
            else:
                logger.error(f"備份還原失敗：{result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"還原備份時發生錯誤：{str(e)}")
            return False

def main():
    """主函數"""
    if len(sys.argv) < 2:
        print("使用方式：python backup_utils.py [command] [options]")
        print("可用命令：")
        print("  full          - 完整備份")
        print("  schema        - 結構備份")
        print("  data          - 資料備份")
        print("  table [name]  - 特定表格備份")
        print("  list          - 列出備份檔案")
        print("  restore [file] - 還原備份")
        print("  cleanup [days] - 清理舊備份")
        return
    
    backup_utils = MySQLBackupUtils()
    
    # 檢查 Docker 容器
    if not backup_utils.check_docker_container():
        logger.error("MySQL 容器未運行，請先啟動 Docker 容器")
        return
    
    command = sys.argv[1]
    
    if command == 'full':
        backup_utils.full_backup()
    elif command == 'schema':
        backup_utils.schema_backup()
    elif command == 'data':
        backup_utils.data_backup()
    elif command == 'table':
        if len(sys.argv) < 3:
            print("請指定表格名稱")
            return
        backup_utils.table_backup(sys.argv[2])
    elif command == 'list':
        backups = backup_utils.list_backups()
        for backup_type, files in backups.items():
            print(f"\n{backup_type.upper()} 備份：")
            for file in files:
                print(f"  - {file}")
    elif command == 'restore':
        if len(sys.argv) < 3:
            print("請指定備份檔案路徑")
            return
        backup_utils.restore_backup(sys.argv[2])
    elif command == 'cleanup':
        days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
        backup_utils.cleanup_old_backups(days)
    else:
        print(f"未知命令：{command}")

if __name__ == "__main__":
    main() 