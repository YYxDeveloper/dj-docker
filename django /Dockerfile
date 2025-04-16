# 使用 Python 3.14-rc 版本，基於 Debian Bookworm
FROM python:3.14-rc-bookworm

# 設定工作目錄（確保 Django 程式碼在正確位置）
WORKDIR /vigorpjt

# 安裝系統依賴（Git & SSH）
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*

# 設置 SSH 目錄（避免權限問題）
RUN mkdir -p /root/.ssh && chmod 700 /root/.ssh

# 複製 SSH 金鑰（來自 secrets），確保權限正確
RUN --mount=type=secret,id=ssh_key \
    install -m 600 /run/secrets/ssh_key /root/.ssh/id_rsa

# 複製應用程式程式碼（確保 `manage.py` 在 `/app/manage.py`）
COPY vigor-dj .
COPY requirements.txt .
# 複製並安裝 Python 依賴
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
EXPOSE 8000

# 指定非 root 使用者來執行應用（提升安全性）
# RUN useradd -m -d /home/appuser appuser && \
#     chown -R appuser:appuser /vigorpjt /home/appuser
# USER appuser

# 暴露 Django 的運行端口
# EXPOSE 8000

# 啟動 Django 開發伺服器
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]