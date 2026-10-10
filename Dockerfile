FROM nginx:alpine
COPY index.html index.css account.html account.css addEvents.html community.css CreateCommunity.html javascript.js /usr/share/nginx/html/
EXPOSE 80