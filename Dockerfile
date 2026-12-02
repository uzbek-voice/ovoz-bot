FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY prompts ./prompts
COPY consent ./consent
RUN pip install --no-cache-dir -e .
ENV DATA_DIR=/data
VOLUME /data
CMD ["ovoz-bot"]
