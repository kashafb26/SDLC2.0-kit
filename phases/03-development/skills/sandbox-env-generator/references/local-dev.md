# Local Dev Environment Patterns

- **`compose.yaml`:**
  - Images pinned to a version from the project or the image's official tags (never `latest`).
  - `healthcheck` on every data service; the app uses `depends_on: { db: { condition: service_healthy } }`.
  - Ports bound to loopback: `"127.0.0.1:5432:5432"`.
  - Named volumes for data; a `seed` service or script that runs once and is safe to re-run.
  - Credentials from `.env` (git-ignored); `.env.example` committed with names and obviously fake placeholders.
- **Stubs for things that can't run locally:** third-party APIs, email, payments, cloud-only services. Use the provider's official sandbox or test mode where one is documented, or a small mock service; say which, and never point local at production endpoints.
- **`.devcontainer/devcontainer.json`:** `dockerComposeFile` pointing at `compose.yaml`, the app `service`, `workspaceFolder`, the language's official dev container feature or image (pinned), `postCreateCommand` to install dependencies, `forwardPorts` for the app only.
- **Seed data:** generated from the data model (entities, states, rules) so demos show realistic flows; `@example.com` emails, fake names; cover each state the demo needs.
- **Scripts:** `scripts/sandbox-up` (build, start, wait for health, seed, print URLs) and `scripts/sandbox-down` (stop; `--purge` removes volumes after confirmation). Or `make up` / `make down`.
- **Validate:** `docker compose config` (no containers started). Starting the stack is the user's call.
