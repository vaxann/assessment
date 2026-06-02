FROM node:20-bookworm-slim

# Build tools required for native modules (argon2, sqlite3)
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 make g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies first (better layer caching)
COPY package*.json ./
RUN npm ci

# Copy application source
COPY src ./src
COPY public ./public

EXPOSE 5007

CMD ["npm", "start"]
