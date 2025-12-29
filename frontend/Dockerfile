FROM node:20-alpine

WORKDIR /app

# Install deps first (better layer caching)
COPY package.json package-lock.json ./
RUN npm ci

# Copy the rest of the frontend
COPY . .

EXPOSE 5173

# Vite dev server (easy local run)
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
