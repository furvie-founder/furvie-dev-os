---
name: r2-upload
description: "Set up Cloudflare R2 file storage in a NestJS API and build upload features on it \u2014 one storage service (S3-compatible SDK), upload via presigned URL or through the API, type and size checks, random object keys, linking files to records, deleting them with their record, private vs public access, tests. Use when stack.storage is r2: once for setup, then for every feature that stores files."
---

# Storage — Cloudflare R2 uploads

Use only when `project.yaml > stack.storage` is `r2`. Another provider gets its own skill
(e.g. `s3-upload`, `local-upload`). Follows the storage rules below.

The upload pattern comes from `project.yaml > stack.storage_upload`:
- `presigned` — the API issues a short-lived upload URL; the browser uploads straight to R2.
  Less load on the server.
- `via-api` — the browser sends the file to the API, which checks and uploads it. Simpler.
If it is not set, stop and ask the human which one.

## Storage rules (checked by QA)
1. Allowed file types and max size are checked before upload.
2. Object keys are random (UUID-based), never built from user input or file names.
3. Deleting the owning record deletes its files.
4. Private files are never served from a public URL.
5. Storage credentials only through config.
6. Use the storage tool in `stack.storage` through one storage service in `common/` or its own
   module; feature code never calls the provider's SDK directly, so the provider can change.

## Part A — Setup (once per project)
1. **Check** — no storage service exists; read the installed AWS S3 SDK version (R2 is
   S3-compatible).
2. **Config** — env variables in the Zod schema and `.env.example`: account id / endpoint,
   access key, secret key, bucket name(s), public base URL if public files exist.
3. **Storage service** — one service (e.g. `common/storage/storage.service.ts` or
   `modules/storage/`) wrapping the SDK with: `createUploadUrl`, `putObject` (via-api),
   `deleteObject`, `getSignedReadUrl`, `publicUrl`. Feature code uses only this service.
4. **Buckets / access** — private by default; public files only through a separate public
   bucket or path that the tech design allows.
5. **Tests** — the service with a faked S3 client: key format, URL expiry, delete called.

## Part B — Upload feature (each new file type)
### Inputs
- Tech design: what is uploaded (e.g. pet photo), allowed types, max size, max count per
  record, who can upload, public or private, what happens on delete.

### Steps
1. **Key** — random, UUID-based, grouped by purpose: `<purpose>/<record-id>/<uuid>.<ext>`.
   Never use the user's file name or any user input in the key.
2. **Validate before storing** — content type in the allowed list, size under the limit, count
   under the limit, ownership of the target record.
3. **Upload**
   - `presigned`: endpoint returns `{ uploadUrl, key, expiresAt }` with the content type and
     max size bound into the URL; a second endpoint confirms the upload, checks the object
     exists and its size/type, then saves the key on the record.
   - `via-api`: endpoint accepts the file with a size limit, checks type by content (not only
     the extension), uploads via the storage service, saves the key.
4. **Save** — store the key (not a full URL) on the record or a files table, as designed.
5. **Read** — private: short-lived signed read URL; public: the public URL, only if the record
   is public.
6. **Delete** — deleting the record (or replacing the file) deletes the object; if the record
   delete fails, the file stays; if the file delete fails, log it for clean-up.
7. **Tests** — wrong type rejected, too large rejected, other user's record rejected, key
   format, delete removes the object (faked client).
8. **Run** typecheck, lint, tests; upload once locally against a dev bucket.

## Done when
- Allowed files upload, disallowed ones are rejected with the designed errors, deleting the
  record removes its files, and private files are never reachable by a public URL.

## Never
- Call the S3 SDK outside the storage service.
- Put user input or original file names in object keys.
- Store full signed URLs in the database.
- Make a private file public to "fix" a display problem.
