# ============================================================
# Nginx на Alpine — минимальный образ (~40 МБ)
# ============================================================
FROM nginx:1.27-alpine

# Удаляем дефолтный конфиг Nginx
RUN rm /etc/nginx/conf.d/default.conf

# Копируем наш кастомный конфиг
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Копируем статический файл
COPY index.html /usr/share/nginx/html/

# Создаём runtime-директории и задаём права
RUN mkdir -p /var/cache/nginx /var/run && \
    chown -R nginx:nginx /usr/share/nginx/html /var/cache/nginx /var/run

# Переключаемся на непривилегированного пользователя nginx
USER nginx

# Документируем порт
EXPOSE 80

# Healthcheck для контейнера
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:80/nginx-health || exit 1

# Nginx сам запускается через CMD базового образа (переопределять не нужно)