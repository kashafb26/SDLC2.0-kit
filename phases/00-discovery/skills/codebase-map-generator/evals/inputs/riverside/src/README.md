# Riverside Lettings — maintenance portal

Tenants report repairs; the lettings team assigns contractors.

## Stack
- React front end (`apps/web`)
- Node API (`apps/api`) on **MySQL 5.7**
- Nightly PHP reports (`legacy/php-reports`)

## Run
```
npm install
npm run dev
```
The API needs `DATABASE_URL`. Ask Dev for the staging dump.
