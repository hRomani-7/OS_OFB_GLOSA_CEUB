# Reprodutibilidade (Ficha 19): imagem mínima, usuário sem privilégios, dependências fixadas.
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home app
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock gunicorn==23.0.0
COPY src ./src
RUN mkdir -p /app/src/instance && chown -R app:app /app
USER app
WORKDIR /app/src
EXPOSE 8000
VOLUME /app/src/instance
# Cria os usuários de demonstração na primeira subida (a senha inicial aparece nos logs do contêiner).
CMD ["sh", "-c", "flask --app app seed && gunicorn -b 0.0.0.0:8000 'app:create_app()'"]
