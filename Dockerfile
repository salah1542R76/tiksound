FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
# YouTube exige un moteur JavaScript pour donner le son (yt-dlp, depuis fin 2025)
COPY --from=denoland/deno:bin /deno /usr/local/bin/deno
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -U -r requirements.txt
COPY . .
# 1 processus, 16 fils. Une conversion à la fois sur le service existant.
CMD gunicorn -b 0.0.0.0:${PORT:-10000} -t 150 -k gthread --workers 1 --threads 16 server:app
