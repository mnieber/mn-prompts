# Skill: le-add-react-service-to-compose

Applies when adding a React (Vite) frontend service to the Docker Compose configuration for local development.

Primary reference: `examples/blogs/src/services/blogs_fe/`, `examples/blogs/env/local/docker/`

---

## What this skill covers

- The frontend service's Dockerfile and Dockerfile.local
- Adding the service to `docker-compose.yml`
- Adding the service to `docker-compose.dockerfile-local.yml`
- Adding the service to `docker-compose.src-overlays.yml`
- Creating the service's environment file template
- The jazzoo stub library in the images, and the minimal targets of the service's `jazzoo` file

## What this skill does NOT cover

- **Adding the service to `docker-compose.override.yml`** → follow the same interactive process described in `layers/local_env/skills/le-add-python-service-to-compose.md`
- **React/Vite project structure and configuration** → see the react_app layer (`react_app_layer/index.md`)

---

## Dockerfile and Dockerfile.local

Unlike Python services, the frontend service does **not** use a shared base image. It builds directly from an official Node image.

### Dockerfile (production)

```dockerfile
FROM node:18-alpine

# install pkg dependencies
RUN apk update && apk add \
    bash \
    make \
    py3-pip \
    python3

# Copy each library
COPY libs/jazzoo /app/libs/jazzoo

# Install the libraries
RUN pip install --break-system-packages -e /app/libs/jazzoo

# install dev pkg dependencies
RUN apk update && apk add \
    curl \
    fish \
    nano

WORKDIR /app/src
```

### Dockerfile.local (development)

`Dockerfile.local` uses a newer Node version, enables corepack (for yarn), and installs the jazzoo stub library:

```dockerfile
FROM node:20-alpine

# install pkg dependencies
RUN apk update && apk add \
    make

RUN corepack enable

# install dev pkg dependencies
RUN apk update && apk add \
    bash \
    curl \
    fish \
    nano \
    py3-pip \
    python3

# Copy the requirements file(s) for each library
COPY libs/jazzoo/pyproject.toml libs/jazzoo/setup.py libs/jazzoo/README.md /app/libs/jazzoo/

# Install the libraries
RUN pip install --break-system-packages -e /app/libs/jazzoo

WORKDIR /app/src
```

**RULE:** Node modules are not installed during the Docker build. They are installed at runtime via `jaz install` (or `jaz init-dev`) in the container after it starts, because they live inside the src-overlaid directory.

**RULE:** Set `WORKDIR` to `/app/src` to match the src-overlay mount point.

**RULE:** The Node images have no Python, so both Dockerfiles install `python3` and `py3-pip`, and then the jazzoo stub library (see `layers/local_env/skills/le-add-python-stub-lib.md`). jazzoo runs shell lines in bash, so both also install `bash`.

---

## Adding to docker-compose.yml

```yaml
services:
  blogs_fe:
    container_name: blogs_fe
    build:
      context: ${ROOT_DIR}/src
      dockerfile: services/blogs_fe/Dockerfile
    command: sleep infinity
    depends_on:
      - blogs_be
    env_file:
      - ./env_files/blogs_fe.env
    image: blogs_fe
    ports:
      - 3000:3000 # React
```

**depends_on:** The frontend depends on the backend service so the API is available when the frontend starts.

**ports:** Expose the Vite dev server port (3000). Adjust if your project uses a different port.

---

## Adding to docker-compose.dockerfile-local.yml

```yaml
services:
  blogs_fe:
    build:
      context: ${ROOT_DIR}/src
      dockerfile: services/blogs_fe/Dockerfile.local
    image: blogs_fe_local
```

---

## Adding to docker-compose.src-overlays.yml

```yaml
services:
  blogs_fe:
    volumes:
      - ${ROOT_DIR}/src/services/blogs_fe:/app/src
      - ${ROOT_DIR}/src/libs/jazzoo:/app/libs/jazzoo
```

The entire service directory is mounted to `/app/src`. This includes `package.json`, source files, and — once installed — `node_modules`.

**RULE:** Do not add a separate volume for `node_modules`. They live inside the mounted service directory and are installed there at runtime.

---

## Creating the environment file template

Create `env/local/docker/env_files/blogs_fe.env.in`:

```bash
COREPACK_ENABLE_DOWNLOAD_PROMPT=0
```

Frontend environment variables exposed to Vite must be prefixed with `VITE_`. The app has no variable for the API url: the browser calls `/api/` on its own origin, and `vite.config.ts` proxies this path to the backend container.

**RULE:** Set `COREPACK_ENABLE_DOWNLOAD_PROMPT=0`. Corepack downloads the yarn version of `packageManager` on first
use, and otherwise asks first, which blocks `jaz compose.init` (it runs `yarn install` without a terminal).

**RULE:** Find out which port (e.g. `8000`) is used by the backend service (e.g. `blogs_be`) that is targetted by the react service (e.g. `blogs_fe`).

**RULE:** Only add a variable to `secrets.env` if it is genuinely secret. API endpoint URLs are not secrets and belong directly in `.env.in`.

---

## Minimal targets of the jazzoo file

Every frontend service must provide at minimum these targets in `src/services/<service_name>/jazzoo`:

```
#
# React
#

install():
    yarn install

[interactive]
run-server():
    yarn dev --host

#
# Stack
#

init-dev(): install()

check():
    wget -q -O /dev/null http://127.0.0.1:3000/
```

**run-server:** Must pass `--host` so the Vite dev server binds to `0.0.0.0` and is reachable from the host machine via the exposed port.

**init-dev:** Called once after the container first starts to install node modules.

**check:** Succeeds when the dev server responds. `jaz compose.init` uses it as the healthcheck of the service
(see [le-use-compose-ops](./le-use-compose-ops.md)). It uses busybox `wget`, which the alpine image has, and
`127.0.0.1`, because the server binds to `0.0.0.0` (IPv4).

The service gets an entry in `docker-compose.init-stack.yml` that runs `init-dev` and `run-server`, with `jaz check`
as its healthcheck, a `start_period` long enough for the first `yarn install`, and `depends_on` the backend with
`condition: service_healthy`.

## Optional: create-opt-paths

The volume overlays of `docker-compose.override.yml` (see
[le-add-python-service-to-compose](./le-add-python-service-to-compose.md)) can mount directories of
`/opt/projects/<project-name>/<service_name>`. A `create-opt-paths` target creates them. It runs on the host, so it
belongs in the host layer of the service, `env/local/jaz/fe/fe.jaz` (see
[le-manage-docker-containers](./le-manage-docker-containers.md)), and not in the `jazzoo` file of the service, whose
targets run in the container. Run it with `jaz fe.create-opt-paths`.

```
# Create the directories and files in /opt/projects/blogs/blogs_fe that
# docker-compose.override.yml can mount in the container of blogs_fe. Asks for the
# sudo password.
[interactive]
create-opt-paths():
    sudo mkdir -p /opt/projects/blogs/blogs_fe
    sudo chmod -R 777 /opt/projects/blogs
    sudo echo     "- cmd: echo 'start of the fish history'" >> /opt/projects/blogs/blogs_fe/fish_history
    sudo chmod -R 777 /opt/projects/blogs
```

**RULE:** Run the first `chmod` before writing `fish_history`: the `>>` redirect is done by the developer's own shell, not by
`sudo`, so it fails while the directory is only writable for root.

---

## Checklist

- [ ] `Dockerfile` created using `node:18-alpine` (or appropriate version)
- [ ] `Dockerfile.local` created using a newer Node version with `corepack enable`
- [ ] Both Dockerfiles install `bash`, `python3`, `py3-pip` and the jazzoo stub library
- [ ] Both Dockerfiles use `WORKDIR /app/src`
- [ ] Service added to `docker-compose.yml` with `sleep infinity`, correct ports, and `depends_on` the backend
- [ ] Service added to `docker-compose.dockerfile-local.yml` with `_local` image suffix
- [ ] Service added to `docker-compose.src-overlays.yml` mounting to `/app/src`, and the jazzoo stub to `/app/libs/jazzoo`
- [ ] Environment file template created at `env_files/blogs_fe.env.in`
- [ ] `VITE_` prefix used for variables that must be accessible in the browser
- [ ] `jazzoo` file includes `install`, `run-server` (with `--host`), `init-dev` and `check`
- [ ] Service added to `docker-compose.init-stack.yml`
