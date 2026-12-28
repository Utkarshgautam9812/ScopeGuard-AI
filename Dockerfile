FROM node:22-bookworm-slim AS frontend-build
WORKDIR /app/frontend
ENV NEXT_TELEMETRY_DISABLED=1
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM node:22-bookworm-slim AS runtime
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates && rm -rf /var/lib/apt/lists/* && python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" NEXT_TELEMETRY_DISABLED=1 NODE_ENV=production BACKEND_URL=http://127.0.0.1:8000 HOSTNAME=0.0.0.0 PORT=3000 PYTHONDONTWRITEBYTECODE=1
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt
COPY backend/main.py backend/reliability.py /app/backend/
COPY --from=frontend-build /app/frontend/.next/standalone /app/frontend
COPY --from=frontend-build /app/frontend/.next/static /app/frontend/.next/static
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh && chown -R node:node /app
USER node
EXPOSE 3000
CMD ["/app/start.sh"]
