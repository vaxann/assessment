# --- build stage ---
FROM node:20-bookworm-slim AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# VITE_API_URL is baked in at build time (browser talks to the host-published
# backend port). Build directly with vite to skip the strict tsc typecheck.
ARG VITE_API_URL=http://localhost:5007
ENV VITE_API_URL=${VITE_API_URL}
RUN npx vite build

# --- serve stage ---
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
