# The helpdesk in one image; the command picks what it runs (serve, worker, migrate, seed).
# Run `sh deploy/build.sh` first: it makes build/linux/*.o, which the first stage links.
FROM gcc:14 AS link
COPY build/linux/helpdesk.o build/linux/rt.o /src/
RUN cc -o /src/helpdesk /src/helpdesk.o /src/rt.o -Wl,--gc-sections -lm -lpthread -ldl

# the same Debian as gcc:14, so the same C library the link used
FROM debian:trixie-slim
# certificates for HTTPS (OpenAI, S3, SMTP with TLS)
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=link /src/helpdesk /app/helpdesk
COPY migrations /app/migrations
COPY public /app/public
COPY seed /app/seed
# not root
USER 65532:65532
ENV HELPDESK_ADDR=0.0.0.0:8080
EXPOSE 8080
ENTRYPOINT ["/app/helpdesk"]
CMD ["serve"]
