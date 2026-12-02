# AKSP on DSpace 10.1

Clean build of the African Union Knowledge Sharing Platform, running in Docker.

- `dspace10/`: Docker setup, collections, search filters and submission form
- `metadata-test/`: fixed subject list and old-to-new value tables
- `migration/`: turns old records into clean records

Create `dspace10/.env` with `DB_PASSWORD`, `ADMIN_EMAIL` and `ADMIN_PASSWORD`, then run `docker compose up -d` in `dspace10/`.
