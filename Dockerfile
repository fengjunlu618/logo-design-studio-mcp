
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv/logo-design-studio
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN git clone --depth 1 https://github.com/kaankiziltug/logo-design-skill.git /opt/logo-design-skill
ENV LOGO_SKILL_DIR=/opt/logo-design-skill/skills/logo-design
ENV HOST=0.0.0.0
ENV PORT=8080

COPY app ./app
EXPOSE 8080
CMD ["python", "app/server.py"]
