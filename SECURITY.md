# Security policy

## Reporting a vulnerability

Report security issues privately through [GitHub's private vulnerability reporting](https://github.com/Salajalaludin/statdash/security/advisories/new). Do not open a public issue. Include the affected StatDash version, deployment model, reproduction steps, and a minimal synthetic file. Never attach real user data, credentials, or production session files.

Fixes are made on the latest release only.

## StatDash security model

StatDash is a starter kit, not a hosted multi-tenant service or a compliance-certified data platform. The default API has no authentication or authorization. Anyone who can reach it can create sessions, and possession of a session UUID provides access to that session until it expires. Put production deployments behind application authentication, authorization, TLS, request-rate controls, and a trusted reverse proxy.

Uploaded CSV/XLS/XLSX data is parsed in process and stored temporarily under `STATDASH_SESSION_DIR`. Dataset frames use compressed JSON Table files; metadata uses JSON. StatDash does not deserialize session data with Python pickle. Files are still readable plaintext after decompression and are not encrypted at rest. Do not use the default local store for highly sensitive or regulated data without an approved encrypted storage design, access controls, audit logging, retention controls, and threat review.

Session directories use random UUIDv4 names, strict canonical UUID validation, parent-path checks, expiry-on-access, and scheduled deletion. These controls reduce accidental exposure but are not a substitute for operating-system permissions. The API process must have exclusive write access to its session root. Do not share that directory with untrusted users, containers, or network-mounted writers. Configure an isolated persistent volume only when persistence is explicitly required; otherwise prefer ephemeral storage.

## Upload and parser risks

The ingestion layer checks extension, declared MIME type, file signature, configured file-size limits, row and column limits, XLSX expanded size, archive expansion ratio, and formula cells in the preview range. `defusedxml` is installed to harden XML parsing used by workbook dependencies. These checks cannot prove that every spreadsheet is safe.

- Keep upload, uncompressed workbook, row, and column limits appropriate for available CPU and memory.
- Apply reverse-proxy body-size limits and request timeouts in addition to application limits.
- Treat spreadsheet formulas as untrusted content. StatDash does not execute formulas, but exported or subsequently opened content may require CSV/formula-injection controls in downstream systems.
- Process untrusted uploads in an isolated, non-root container with restricted filesystem access, memory/CPU limits, and no unnecessary network or cloud-metadata access.
- Keep Python, operating-system packages, and both dependency lockfiles patched and review parser advisories before release.

## Deployment baseline

- Run the provided containers as non-root behind TLS.
- Set an explicit `STATDASH_CORS_ORIGINS`; never use a broad production origin list.
- Do not expose development servers or debugging output publicly.
- Restrict proxy trust and forwarded headers to known proxies.
- Add authentication, authorization, rate limiting, request logging, and monitoring before internet exposure.
- Store secrets outside the repository and release archives; rotate any secret that is accidentally distributed.
- Back up only when required, encrypt backups, and apply deletion/retention rules to session data.
- Rebuild images regularly from reviewed lockfiles and scan the exact release artifact and container image.

## Statistical and privacy limitations

Generated summaries are exploratory and can reveal sensitive values through previews, categories, minima, maxima, and exported reports. Apply data minimization, access control, and disclosure review. StatDash must not be used as-is for regulated decisions or as a substitute for domain, privacy, security, or statistical review.
