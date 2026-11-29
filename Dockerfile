FROM node:22-bookworm-slim AS tooling
WORKDIR /app
RUN npm install --global pnpm@10.4.1
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/api/package.json apps/api/package.json
COPY apps/web/package.json apps/web/package.json
COPY packages/shared/package.json packages/shared/package.json

FROM tooling AS build
RUN pnpm install --frozen-lockfile
COPY tsconfig.base.json ./
COPY apps apps
COPY packages packages
RUN pnpm build

FROM tooling AS deps
RUN pnpm --filter @healthoptima/api... install --prod --frozen-lockfile

FROM python:3.12-slim-bookworm AS demo-data
WORKDIR /generator
RUN pip install --no-cache-dir numpy==2.2.6 pandas==2.3.3
COPY analysis/scripts/demo.py analysis/scripts/snapshot.py analysis/scripts/intelligence.py ./
RUN python demo.py --db /generated/healthoptima-demo.sqlite && chmod 0444 /generated/healthoptima-demo.sqlite

FROM node:22-bookworm-slim AS competition-data
WORKDIR /artifact
COPY data/processed/ ./
RUN set -eu; mkdir -p /verified; \
    if [ -e healthoptima-competition.sqlite ] || [ -e healthoptima-competition.sqlite.sha256 ]; then \
      test -f healthoptima-competition.sqlite; \
      test "$(wc -l < healthoptima-competition.sqlite.sha256)" -eq 1; \
      grep -Ex '[0-9a-f]{64}  healthoptima-competition[.]sqlite' healthoptima-competition.sqlite.sha256; \
      sha256sum --strict --check healthoptima-competition.sqlite.sha256; \
      install -m 0444 healthoptima-competition.sqlite /verified/healthoptima-competition.sqlite; \
    fi

FROM node:22-bookworm-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production HOST=0.0.0.0 PORT=8080 DATA_MODE=demo
COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/apps/api ./apps/api
COPY --from=deps /app/packages/shared ./packages/shared
COPY --from=build /app/apps/api/dist ./apps/api/dist
COPY --from=build /app/apps/web/dist ./apps/web/dist
COPY --from=build /app/packages/shared/dist ./packages/shared/dist
COPY --from=demo-data /generated/healthoptima-demo.sqlite ./data/processed/healthoptima-demo.sqlite
COPY --from=competition-data /verified/ ./data/processed/
USER node
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s CMD ["node","-e","fetch('http://127.0.0.1:'+process.env.PORT+'/api/health/ready').then(response=>{if(!response.ok)process.exitCode=1}).catch(()=>{process.exitCode=1})"]
CMD ["node","--max-old-space-size=192","apps/api/dist/server.js"]
