FROM nginx:1.27-alpine

# Чиним проблему с /run/nginx.pid
RUN mkdir -p /run/nginx && chown -R nginx:nginx /run/nginx

# Удаляем дефолтный конфиг
RUN rm /etc/nginx/conf.d/default.conf

# Копируем наш конфиг
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Копируем статику
COPY index.html /usr/share/nginx/html/

# Права на статику
RUN chown -R nginx:nginx /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:80/nginx-health || exit 1