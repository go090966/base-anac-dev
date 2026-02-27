ARG NODE_IMAGE
ARG NGINX_IMAGE
### STAGE 1:BUILD ###
FROM $NODE_IMAGE AS build

# Create a Virtual directory inside the docker image
WORKDIR /app
# Copy files to virtual directory
# COPY package.json package-lock.json ./
# Run command in Virtual directory
RUN npm cache clean --force

# Copy files from local machine to virtual directory in docker image
COPY . .

RUN rm package-lock.json

# set registry ANAC
ARG GITLAB_REGISTRY
ARG GITLAB_PULL_TOKEN_NPM
ARG CI_SERVER_HOST
RUN echo "REGISTRY URL:  $GITLAB_REGISTRY/npm/"
RUN echo "CI_SERVER_HOST URL:  $CI_SERVER_HOST"
RUN echo "GITLAB_PULL_TOKEN_NPM:  $GITLAB_PULL_TOKEN_NPM"

RUN npm config set "//${CI_SERVER_HOST}/api/v4/packages/npm/:_authToken=${GITLAB_PULL_TOKEN_NPM}"
RUN npm config set "@anacnpm:registry=https://${CI_SERVER_HOST}/api/v4/packages/npm/"



# # chromium dependencies
# ENV CHROME_BIN /usr/bin/chromium-browser
# # chromium dependencies
# RUN set -x \
#     && apk update \
#     && apk upgrade \
#     && apk add --no-cache \
#     dumb-init \
#     udev \
#     ttf-freefont \
#     chromium \
#     && npm install puppeteer-core \
#       \
#       # Cleanup
#       && apk del --no-cache make gcc g++ python binutils-gold gnupg libstdc++ \
#       && rm -rf /usr/include \
#       && rm -rf /var/cache/apk/* /root/.node-gyp /usr/share/man /tmp/* \
#       && echo



# install && build && Test
RUN npm install
RUN echo "END INSTALL"
RUN npm run build:single-spa:ci

### STAGE 2:RUN ###
# Defining nginx image to be used
FROM $NGINX_IMAGE
#FROM nginxinc/nginx-unprivileged:stable-alpine

# Copying compiled code and nginx config to different folder
# NOTE: This path may change according to your project's output folder 
COPY --from=build /app/dist/anac-mf /usr/share/nginx/html



# support running as arbitrary user which belogs to the root group
RUN chmod g+rwx /var/cache/nginx /var/run /var/log/nginx
# users are not allowed to listen on priviliged ports
RUN sed -i.bak 's/listen\(.*\)80;/listen 8080;/' /etc/nginx/conf.d/default.conf

EXPOSE 8080

# # comment user directive as master process is run as user in OpenShift anyhow
RUN sed -i.bak 's/^user/#user/' /etc/nginx/nginx.conf

RUN addgroup nginx root
USER nginx

# Exposing a port, here it means that inside the container 
# the app will be using Port 80 while running

CMD ["nginx", "-g", "daemon off;"]