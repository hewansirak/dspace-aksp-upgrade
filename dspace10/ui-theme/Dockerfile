# The AKSP interface: DSpace 10.1 with the African Union look.
FROM docker.io/node:22-alpine AS build
RUN apk --no-cache add python3 make g++ git
WORKDIR /app
RUN git clone -q --depth 1 --branch dspace-10.1 https://github.com/DSpace/dspace-angular.git . && npm ci
ENV NODE_OPTIONS="--max_old_space_size=6144"
COPY src /app/src
COPY patch.js texts.js texts-dspace.js /app/
RUN node patch.js && npm run build:prod

FROM docker.io/node:22-alpine
RUN npm install --global pm2
WORKDIR /app
COPY --chown=node:node --from=build /app/dist dist
COPY --chown=node:node --from=build /app/config config
COPY --chown=node:node --from=build /app/docker/dspace-ui.json dspace-ui.json
USER node
ENV NODE_ENV=production
EXPOSE 4000
ENTRYPOINT ["pm2-runtime", "start", "dspace-ui.json"]
