FROM nginx/nginx-unprivileged:1.31.10-alpine3.24@sha256:0b6e0a5899ea3f5f9cb08ffa346501ffce05bc2e7b88f45e1289386667eaaf97

USER root
RUN apk upgrade --no-cache
USER 101

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html
COPY styles.css /usr/share/nginx/html/styles.css
COPY app.js /usr/share/nginx/html/app.js
COPY owner-context.html owner-context.js owner-context.css /usr/share/nginx/html/
COPY platform-overview.js /usr/share/nginx/html/platform-overview.js

USER 101

EXPOSE 8080
COPY functional-overview.js /usr/share/nginx/html/functional-overview.js
