FROM python:3.12-slim
# GigaAM audio o'qish uchun ffmpeg kerak
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
# Faqat CPU bo'lsa torch'ni kichikroq CPU versiyasidan o'rnatamiz
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu '.[gigaam]'
# Model og'irliklari keshi (audio emas)
ENV HF_HOME=/models
VOLUME /models
CMD ["ovoz-bot"]
