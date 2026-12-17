FROM python:3.15-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# GDAL, GEOS y PROJ para GeoDjango (ADR 0009); Pango y fuentes para WeasyPrint (ADR 0022);
# msmtp para los avisos al administrador (ADR 0019): su configuración, con la
# contraseña, se monta desde el servidor y no va en la imagen
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        gdal-bin curl msmtp \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Tailwind sin Node: el ejecutable oficial, verificado con su suma (ADR 0002)
ARG TAILWIND_VERSION=4.3.5
ARG TARGETARCH
RUN case "${TARGETARCH:-amd64}" in \
        amd64) arquitectura=x64; suma=e47695cee3f0d90623a91f3939b08bdee610eb5ad99340adff9d4145b284d6cc ;; \
        arm64) arquitectura=arm64; suma=ffcd0d21dbd7c605dc12743ff0c0b47debc963c86b399674084c1c8f2c96ecad ;; \
    esac \
    && curl -fsSL -o /usr/local/bin/tailwindcss \
        "https://github.com/tailwindlabs/tailwindcss/releases/download/v${TAILWIND_VERSION}/tailwindcss-linux-${arquitectura}" \
    && echo "${suma}  /usr/local/bin/tailwindcss" | sha256sum -c - \
    && chmod +x /usr/local/bin/tailwindcss

WORKDIR /app

ARG REQUIREMENTS=requirements/prod.txt
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r ${REQUIREMENTS}

COPY . .
RUN tailwindcss -i static/css/entrada.css -o static/css/app.css --minify

RUN useradd --create-home --uid 1000 app
USER app

CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000"]
