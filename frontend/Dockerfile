# syntax=docker/dockerfile:1
FROM node:24-bookworm-slim AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY frontend/index.html ./
COPY frontend/src ./src
ENV VITE_API_URL=""
RUN npm run build

FROM nginx:1.28
ENV NGINX_MAX_BODY_SIZE=9m \
    NGINX_ENVSUBST_FILTER=^NGINX_MAX_BODY_SIZE$
COPY frontend/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist/ /usr/share/nginx/html/
HEALTHCHECK --interval=15s --timeout=4s --start-period=10s --retries=3 \
    CMD ["curl", "--fail", "--silent", "--show-error", "http://127.0.0.1/"]

