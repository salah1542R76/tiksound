FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
# YouTube exige un moteur JavaScript pour donner le son (yt-dlp, depuis fin 2025)
COPY --from=denoland/deno:bin /deno /usr/local/bin/deno
# Module expérimental (bgutil) : fabrique les jetons « PO » que YouTube demande pour accepter un serveur.
#  Lancé par Deno seulement quand yt-dlp en a besoin (rien ne tourne en permanence : la mémoire reste libre).
ADD https://github.com/Brainicism/bgutil-ytdlp-pot-provider/archive/refs/tags/2.0.2.tar.gz /tmp/pot.tgz
RUN mkdir -p /root/bgutil-ytdlp-pot-provider && tar -xzf /tmp/pot.tgz -C /root/bgutil-ytdlp-pot-provider --strip-components=1  && rm /tmp/pot.tgz && cd /root/bgutil-ytdlp-pot-provider/server && deno install --allow-scripts=npm:canvas --frozen
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -U -r requirements.txt
COPY . .
# 2 processus x 8 fils : une conversion longue (jusqu'à ~90 s) ne bloque plus le reste du site
CMD gunicorn -b 0.0.0.0:${PORT:-10000} -t 150 -k gthread --workers 1 --threads 16 server:app
