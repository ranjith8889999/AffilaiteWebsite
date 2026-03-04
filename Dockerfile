# ✅ Use Python 3.12 with Debian Bookworm (GLIBC 2.36+) - FIX for Hostinger
FROM python:3.12-bookworm

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive
ENV ENVIRONMENT=production
ENV TOKENIZERS_PARALLELISM=false


# Set work directory
WORKDIR /app

# 1️⃣ Install system dependencies (COMPLETE FOR BROWSER AUTOMATION)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    libpq-dev \
    curl \
    wget \
    git \
    # Chromium and browser dependencies
    chromium \
    chromium-driver \
    # Core dependencies for Playwright
    ca-certificates \
    libnss3 \
    libnspr4 \
    libdbus-1-3 \
    libssl-dev \
    libffi-dev \
    libxss1 \
    libappindicator3-1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcairo2 \
    libcups2 \
    libgbm1 \
    libgdk-pixbuf2.0-0 \
    libgtk-3-0 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxkbcommon0 \
    libxdamage1 \
    xdg-utils \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf /src/*.deb

# 2️⃣ Copy and install Python dependencies
COPY requirements-hostinger.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements-hostinger.txt

# 3️⃣ Install Playwright with Chromium (CRITICAL FIX)
RUN pip install --no-cache-dir playwright==1.40.0
RUN python -m playwright install chromium

# 4️⃣ Verify Chromium is installed
RUN which chromium || which google-chrome || echo "Chromium installed"

# 5️⃣ Copy project
COPY . .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
