# Node 14 LTS per compatibilità con Angular 12
ARG NODE_IMAGE=node:14.21.3
ARG NGINX_IMAGE=nginx:alpine

### STAGE 1: BUILD ###
FROM $NODE_IMAGE AS build

WORKDIR /app

# Copy package files
COPY package.json ./

# Install dependencies (--legacy-peer-deps per compatibilità Angular 12 + chart.js)
RUN npm install --legacy-peer-deps

# Copy project files
COPY . .

# Build standalone app (not single-spa module)
RUN ./node_modules/@angular/cli/bin/ng build --configuration standalone-prod

### STAGE 2: RUN ###
FROM $NGINX_IMAGE

# Copy built application
COPY --from=build /app/dist/document-manager /usr/share/nginx/html

# Verify the build output and create necessary symlinks
RUN ls -la /usr/share/nginx/html/ && \
    if [ -f /usr/share/nginx/html/main-es2017.js ]; then \
        echo "Found main-es2017.js, creating main.js symlink..." && \
        ln -sf main-es2017.js /usr/share/nginx/html/main.js; \
    fi

# Configure nginx: use variable for upstream to avoid DNS resolve at startup
RUN echo 'server { \
    resolver 127.0.0.11 valid=10s; \
    listen 8080; \
    server_name localhost; \
    root /usr/share/nginx/html; \
    index index.html; \
    set $backend_host document-manager-ms:8081; \
    set $pt_backend pt-scraper-bfs-dev:8080; \
    set $elysia_backend elysia-dev:8000; \
    set $gdelt_backend gdelt-news-analyzer-dev:9001; \
    location /api/news/ { \
        rewrite ^/api/news/(.*)$ /api/news/$1 break; \
        proxy_pass http://$gdelt_backend; \
        proxy_http_version 1.1; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_read_timeout 180s; \
        proxy_buffering off; \
    } \
    location /api/risk/ { \
        rewrite ^/api/risk/(.*)$ /api/risk/$1 break; \
        proxy_pass http://$elysia_backend; \
        proxy_http_version 1.1; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_read_timeout 180s; \
        proxy_buffering off; \
    } \
    location /api/v1/transparency/ { \
        rewrite ^/api/v1/transparency/(.*)$ /api/$1 break; \
        proxy_pass http://$pt_backend; \
        proxy_http_version 1.1; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \
        proxy_set_header X-Forwarded-Proto $scheme; \
        proxy_read_timeout 180s; \
        proxy_buffering off; \
    } \
    location /api/ { \
        proxy_pass http://$backend_host$request_uri; \
        proxy_http_version 1.1; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \
        proxy_set_header X-Forwarded-Proto $scheme; \
        proxy_read_timeout 180s; \
        proxy_buffering off; \
    } \
    location /api { \
        proxy_pass http://$backend_host$request_uri; \
        proxy_http_version 1.1; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \
        proxy_set_header X-Forwarded-Proto $scheme; \
        proxy_read_timeout 180s; \
        proxy_buffering off; \
    } \
    location / { \
        try_files $uri $uri/ /index.html; \
        add_header Access-Control-Allow-Origin *; \
        add_header Access-Control-Allow-Methods "GET, POST, OPTIONS"; \
        add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range"; \
    } \
    location ~* \.(js|css)$ { \
        expires -1; \
        add_header Cache-Control "no-cache, no-store, must-revalidate"; \
        add_header Pragma "no-cache"; \
    } \
    location ~* \.(png|jpg|jpeg|gif|ico|svg)$ { \
        expires 1y; \
        add_header Cache-Control "public, immutable"; \
    } \
}' > /etc/nginx/conf.d/default.conf

# Fix nginx permissions for running as non-root
RUN chown -R nginx:nginx /var/cache/nginx /var/run /var/log/nginx /usr/share/nginx/html /etc/nginx/conf.d && \
    chmod -R 755 /var/cache/nginx /var/run /var/log/nginx /usr/share/nginx/html /etc/nginx/conf.d && \
    sed -i 's/pid.*nginx.pid;/pid \/tmp\/nginx.pid;/' /etc/nginx/nginx.conf && \
    sed -i 's/http {/http {\n    client_body_temp_path \/tmp\/client_temp;\n    proxy_temp_path \/tmp\/proxy_temp_path;\n    fastcgi_temp_path \/tmp\/fastcgi_temp;\n    uwsgi_temp_path \/tmp\/uwsgi_temp;\n    scgi_temp_path \/tmp\/scgi_temp;\n/' /etc/nginx/nginx.conf

EXPOSE 8080

USER nginx

CMD ["nginx", "-g", "daemon off;"]