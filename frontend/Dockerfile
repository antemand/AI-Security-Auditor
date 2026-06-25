# AI Security Auditor - Frontend Service
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Install dependencies
COPY package.json .
RUN npm install

# Copy source files
COPY . .

# Build the application
RUN npm run build

# Serve the application
RUN npm install -g serve

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Command to run the application
CMD ["serve", "-s", "dist", "-l", "3000"]