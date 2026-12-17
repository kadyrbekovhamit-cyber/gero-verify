FROM node:24-bookworm-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund --ignore-scripts
COPY checks.mjs batch.mjs main.mjs ./
RUN chown node:node /app
USER node
CMD ["node","main.mjs"]
