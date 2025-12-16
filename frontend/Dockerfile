# Use the official Nginx image as the base image
FROM nginx:1.29.3-alpine

# Copy frontend build output to Nginx HTML directory
COPY dist/ /usr/share/nginx/html/

# Copy custom Nginx configuration
COPY config/default.conf /etc/nginx/conf.d/default.conf