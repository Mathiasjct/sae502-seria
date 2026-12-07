FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY generator.py .
# Utilisateur non privilégié (moindre privilège)
RUN useradd --system --no-create-home generator
USER generator
EXPOSE 8001
CMD ["gunicorn", "--bind", "0.0.0.0:8001", "--workers", "2", "generator:app"]
