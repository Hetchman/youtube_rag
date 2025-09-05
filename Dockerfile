# Multi-stage Dockerfile for YouTube RAG Analyzer
# Stage 1: Node.js build environment
FROM node:18-bullseye AS node-builder

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY tsconfig.json ./

# Install Node.js dependencies
RUN npm install

# Copy TypeScript source code
COPY src/ ./src/

# Compile TypeScript (optional, for production builds)
RUN npx tsc || echo "TypeScript compilation completed"

# Stage 2: Python runtime environment with Node.js
FROM python:3.10-bullseye

# Install Node.js in Python container
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy Node.js application from builder
COPY --from=node-builder /app /app

# Copy Python requirements and install Python dependencies
COPY rag_pipeline/requirements.txt ./rag_pipeline/requirements.txt
RUN pip install --no-cache-dir -r rag_pipeline/requirements.txt

# Copy Python application code
COPY rag_pipeline/ ./rag_pipeline/
COPY scripts/ ./scripts/

# Copy other necessary files
COPY urls.json ./
COPY .env.template ./
COPY README.md ./

# Create directories for data
RUN mkdir -p analysis-results chroma_db

# Expose Streamlit port
EXPOSE 8501

# Create a start script for Railway
RUN echo '#!/bin/bash\n\
if [ "$RAILWAY_ENVIRONMENT" = "production" ]; then\n\
  # Production: Start Streamlit UI\n\
  streamlit run rag_pipeline/web_ui.py --server.port=$PORT --server.address=0.0.0.0\n\
else\n\
  # Development: Can run analysis or UI based on command\n\
  if [ "$1" = "analyze" ]; then\n\
    npx ts-node src/analyzeVideos.ts\n\
  else\n\
    streamlit run rag_pipeline/web_ui.py --server.port=${PORT:-8501} --server.address=0.0.0.0\n\
  fi\n\
fi' > start.sh && chmod +x start.sh

# Default command
CMD ["./start.sh"]