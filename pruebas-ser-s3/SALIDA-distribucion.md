# MinIO: ¿de dónde se saca hoy? (ejecutado 2026-12-03 12:42)

```
$ curl -sI https://dl.min.io/server/minio/release/linux-amd64/minio | head -1
HTTP/1.1 410 Gone
$ docker manifest inspect minio/minio:latest
errors:
denied: requested access to the resource is denied
$ docker manifest inspect quay.io/minio/minio:latest
no such manifest: quay.io/minio/minio:latest
$ gh api repos/minio/minio --jq .archived
true
$ gh api repos/minio/minio/readme ... | head -2
> [!NOTE]
> **THIS REPOSITORY IS NO LONGER MAINTAINED.**
$ ... | grep -A1 "Source-Only"
**Important:** The MinIO community edition is now distributed as source code only. We will no longer provide pre-compiled binary releases for the community version.
$ gh api repos/minio/minio/releases --jq ".[0].tag_name"
RELEASE.2025-10-15T17-29-55Z
```
