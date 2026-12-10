# public-cameras-mcp: the published release from the package index, nothing from source.
ARG VERSION=0.1.0
FROM python:3.14-slim
ARG VERSION
RUN pip install --no-cache-dir "public-cameras-mcp==${VERSION}"
USER 65532:65532
EXPOSE 8000
ENTRYPOINT ["public-cameras-mcp"]
CMD ["--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8000"]
