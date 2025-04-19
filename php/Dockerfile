FROM php:8.2-fpm

# 安裝必要的工具和 PHP 擴展
RUN apt-get update && apt-get install -y \
    procps \
    && docker-php-ext-install pdo pdo_mysql

# 設置工作目錄
WORKDIR /var/www/html

# 複製 PHP 配置文件
COPY config/php.ini /usr/local/etc/php/conf.d/custom.ini
COPY config/php-fpm.conf /usr/local/etc/php-fpm.d/www.conf
COPY config/www.conf /usr/local/etc/php-fpm.d/www.conf

# 設置權限
RUN chown -R www-data:www-data /var/www/html \
    && chmod -R 755 /var/www/html

# 創建日誌目錄並設置權限
RUN mkdir -p /var/log/php-fpm \
    && chown -R www-data:www-data /var/log/php-fpm

USER www-data 