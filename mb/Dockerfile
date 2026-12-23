# Flutter Web ビルド
FROM ghcr.io/cirruslabs/flutter:3.22.2 AS builder

WORKDIR /app
COPY pubspec.yaml .
RUN flutter pub get

COPY . .
RUN flutter build web --release --dart-define=API_BASE=/api

# nginx で配信
FROM nginx:alpine
COPY --from=builder /app/build/web /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
