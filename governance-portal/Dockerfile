FROM nginx/nginx-unprivileged@sha256:0b6e0a5899ea3f5f9cb08ffa346501ffce05bc2e7b88f45e1289386667eaaf97

USER root
RUN apk upgrade --no-cache
USER 101

COPY --chmod=0644 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chmod=0644 index.html /usr/share/nginx/html/index.html
COPY --chmod=0644 styles.css /usr/share/nginx/html/styles.css
COPY --chmod=0644 app.js /usr/share/nginx/html/app.js
COPY --chmod=0644 classification-primary.js /usr/share/nginx/html/classification-primary.js
COPY --chmod=0644 owner-context.html owner-context.js owner-context.css /usr/share/nginx/html/
COPY --chmod=0644 platform-overview.js /usr/share/nginx/html/platform-overview.js

USER 101

EXPOSE 8080
COPY --chmod=0644 functional-overview.js /usr/share/nginx/html/functional-overview.js
