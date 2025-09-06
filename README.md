# Traefik + MinIO with Docker Compose

This project demonstrates how to run [Traefik](https://doc.traefik.io/traefik/) as a reverse proxy in front of [MinIO](https://min.io/) using Docker Compose, with support for **local development** and **staging/production** setups.

---

## 🚀 Environments

We use a **base Compose file** (`docker-compose.yml`) plus environment-specific overrides:

- `docker-compose.dev.yml` → Local development (no TLS, local DNS via `/etc/hosts`)
- `docker-compose.staging.yml` → Staging/Production (TLS via Let’s Encrypt, Cloudflare DNS)

---

## 📂 Project Structure
```commandline
.
├── docker-compose.yml # Base services
├── docker-compose.dev.yml # Dev overrides
├── docker-compose.staging.yml # Staging/production overrides
├── .env.dev # Dev environment variables
├── .env.staging # Staging environment variables
├── data/
│ ├── traefik.yml # Traefik static config (entrypoints, providers, cert resolvers)
│ ├── acme.json # ACME certificates storage
│ └── middlewares.yml # Optional middlewares (e.g. auth)
```
---

## 🛠️ Running with `.env` files

#### Development
````
docker compose --env-file .env.dev -f docker-compose.yml -f docker-compose.dev.yml up -d
````
#### Staging/Production
````
docker compose --env-file .env.staging -f docker-compose.yml -f docker-compose.staging.yml up -d
````

💡 The `-f docker-compose.yml` loads the base file, and the second `-f` overrides environment-specific values.

### 🔑 Basic Auth for Traefik Dashboard

Generate credentials with:
````
htpasswd -nb admin secret
````

* Example output:
````
admin:$apr1$n79rOfb/$x6u3pZISreAI0FyyJv60O1
````
#### Using labels (inline)

* When adding to docker-compose.yml labels, escape the $ signs so Docker Compose doesn’t treat them as environment variables:
````
admin:$$apr1$$n79rOfb/$$x6u3pZISreAI0FyyJv60O1
````

* Example (inside service labels):
````
- "traefik.http.middlewares.dashboard-auth.basicauth.users=admin:$$apr1$$n79rOfb/$$x6u3pZISreAI0FyyJv60O1"
- "traefik.http.routers.traefik-dashboard.middlewares=dashboard-auth"
````
#### Using middlewares.yml (file)

* Alternatively, keep credentials in data/middlewares.yml:
````
http:
  middlewares:
    auth:
      basicAuth:
        users:
          - "admin:$2y$10$xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

````
Then mount it and reference:
````
- "traefik.http.routers.traefik-dashboard.middlewares=auth@file"
````

✅ In this case, no escaping ($$) is needed.

### 🌍 DNS & Domains
#### Local dev:
* Add entries to /etc/hosts, e.g.:
````
127.0.0.1 traefik.localhost minio.localhost console.localhost
````

#### Staging/production:
    
* Use real domains/subdomains. Traefik will fetch TLS certs via Let’s Encrypt and Cloudflare DNS challenge.

### 🛑 Stopping containers

Always include the correct .env file when stopping:
````
docker compose --env-file .env.dev down
````

Otherwise, Compose may warn about unset variables.

