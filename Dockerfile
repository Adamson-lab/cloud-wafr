FROM python:3.12-slim
RUN useradd -r -u 10001 wafr
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY examples ./examples
ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1
USER wafr
EXPOSE 8080
# No auth in the service: publish only behind an authenticating proxy.
CMD ["python", "-m", "wafr", "serve", "--evidence", "examples/evidence", "--waivers", "examples/waivers.json", "--host", "0.0.0.0"]
