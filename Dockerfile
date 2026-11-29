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

FROM node:22-bookworm-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production HOST=0.0.0.0 PORT=3100
COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/apps/api ./apps/api
COPY --from=deps /app/packages/shared ./packages/shared
COPY --from=build /app/apps/api/dist ./apps/api/dist
COPY --from=build /app/apps/web/dist ./apps/web/dist
COPY --from=build /app/packages/shared/dist ./packages/shared/dist
USER node
EXPOSE 3100
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s CMD ["node","-e","fetch('http://127.0.0.1:'+process.env.PORT+'/api/health/ready').then(response=>{if(!response.ok)process.exitCode=1}).catch(()=>{process.exitCode=1})"]
CMD ["node","--max-old-space-size=192","apps/api/dist/server.js"]
