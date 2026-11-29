# RumptyCloud deployment runbook

The release image serves Express and the compiled React assets from one port. It needs a separately provisioned, organizer-approved SQLite snapshot. The default in-memory database preserves the shell and local tools. It returns 503 from official-data routes and readiness until an official snapshot is supplied.

## Build the two release artifacts

Use the project root and Node 22 with pnpm 10.4.1. Place the five authorized challenge CSVs in `data/raw/` with the supplied dictionary in `docs/`.

```bash
pnpm install --frozen-lockfile
python3 -m venv .venv
.venv/bin/pip install -r analysis/requirements.txt
pnpm db:init
pnpm data:ingest
diff -u docs/DATA_AUDIT.md <(.venv/bin/python analysis/scripts/audit.py)
pnpm data:status
sha256sum data/processed/healthoptima.sqlite
docker build -t healthoptima:release .
```

Record the file checksum and the source release fingerprint. The snapshot must contain only the official synthetic serving tables and provenance metadata in the manifest. Do not stage the raw CSVs, external files, private extracts or SQLite snapshots in Git. Copy the verified snapshot as a private artifact outside any public document root. Run ingestion locally and stop it before copying the resulting file. Verify the checksum again after transfer.

## Managed Web Service settings

After release authorization, create a **Compute → Deployments → Web Service/Backend** from the approved repository and branch. Use the repository root, Dockerfile build, and a 512 MiB plan if offered. Disable automatic deployment until the first release is approved. Retain the image start command. [RumptyCloud deployment setup](https://docs.rumptycloud.com/deployments/create-a-deployment/) · [GitHub integration](https://docs.rumptycloud.com/deployments/github-deploy/)

| Setting             | Value                                                                                   |
| ------------------- | --------------------------------------------------------------------------------------- |
| Port                | `8080` in RumptyCloud. The platform injects `PORT`.                                     |
| Bind address        | `HOST=0.0.0.0`                                                                          |
| Runtime environment | `NODE_ENV=production`                                                                   |
| Snapshot path       | `SQLITE_PATH=/data/healthoptima.sqlite`                                                 |
| Readiness path      | `/api/health/ready`                                                                     |
| Persistent storage  | Mount `/data` only if using the managed volume for the separately provisioned snapshot. |

The platform documentation describes the deployment volume but does not document a direct file-upload path into it. Before using managed deployment, arrange a supported private provisioning path with the workspace owner and verify the file exists and is readable to the image's `node` user. Use the VM path below where direct artifact transfer is required. Keep the snapshot read-only at the mount or OS permission level. The server also enables SQLite query-only mode. The platform terminates HTTPS on managed deployments. [Ports and readiness](https://docs.rumptycloud.com/deployments/ports/) · [Persistent storage](https://docs.rumptycloud.com/deployments/persistent-storage/)

## Direct artifact provisioning on a RumptyCloud VM

Use an authorized Docker-enabled VM with an existing TLS proxy or load balancer, and set `HEALTHOPTIMA_VM` to its real RumptyCloud VM name. Use a VM with enough headroom for Docker and TLS in addition to the app. Create or use a private artifact directory that the Docker daemon can read. Substitute the remote absolute directory if the VM account differs.

```bash
docker image save healthoptima:release | gzip > /tmp/healthoptima-release-image.tar.gz
rumpty exec "$HEALTHOPTIMA_VM" -- mkdir -m 0700 /tmp/healthoptima-stage
rumpty copy /tmp/healthoptima-release-image.tar.gz "$HEALTHOPTIMA_VM:/tmp/healthoptima-stage/image.tar.gz"
rumpty copy data/processed/healthoptima.sqlite "$HEALTHOPTIMA_VM:/tmp/healthoptima-stage/healthoptima.sqlite"
rumpty exec "$HEALTHOPTIMA_VM" -- sha256sum /tmp/healthoptima-stage/healthoptima.sqlite
```

After comparing the checksum, run these commands on that VM as the operator. Use an approved persistent host path. The example assumes a fresh container name. A later rollout uses a new versioned image and snapshot so the last verified pair remains available for rollback.

```bash
sudo install -d /srv/healthoptima
sudo install -m 0444 /tmp/healthoptima-stage/healthoptima.sqlite /srv/healthoptima/healthoptima.sqlite
sudo docker load -i /tmp/healthoptima-stage/image.tar.gz
sudo docker run -d --name healthoptima --restart unless-stopped \
  --read-only --memory=512m --memory-swap=512m --cap-drop=ALL \
  --security-opt no-new-privileges -p 127.0.0.1:13100:8080 \
  -e PORT=8080 -e HOST=0.0.0.0 -e NODE_ENV=production \
  -e SQLITE_PATH=/data/healthoptima.sqlite \
  --mount type=bind,source=/srv/healthoptima/healthoptima.sqlite,target=/data/healthoptima.sqlite,readonly \
  healthoptima:release
curl --fail http://127.0.0.1:13100/api/health/ready
```

Route the authorized HTTPS hostname through the VM's TLS proxy to `127.0.0.1:13100`. Leave that container port private. Follow the provider's documented destination format for VM copies. [RumptyCloud VM deployment and artifact transfer](https://docs.rumptycloud.com/virtual-machines/deploy/)

## Validate and roll back

Use the issued service URL with `node scripts/check-release.mjs <service-url>`. Check the official release fingerprint in `/api/datasets/status`, the executive view, workforce filter and board export. Restart once and confirm readiness and the same fingerprint. If readiness fails, check the listen address, injected port, mounted file permissions and whether the snapshot contains all five intelligence views. Roll back the image and snapshot together. No cloud service was created during release review.
