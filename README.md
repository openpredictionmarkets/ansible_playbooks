# SocialPredict Ansible Playbooks

This repo holds the Ansible playbooks for deploying
[SocialPredict](https://github.com/openpredictionmarkets/socialpredict) to
OpenPredictionMarkets staging and production/model-office hosts.

## Rate-Limit Env Overlays

SocialPredict runtime rate limits are owned by the application `.env`, but the
deploy playbooks can source non-secret rate-limit overlays from the checked-out
SocialPredict repo before running `./SocialPredict install`.

Defaults:

- Staging: `/opt/socialpredict/deploy/env/.env.staging`
- Production/model office: `/opt/socialpredict/deploy/env/.env.mo`

Optional GitHub secrets can override those defaults:

```text
STAGING_RATE_LIMIT_ENV_FILE
PRODUCTION_RATE_LIMIT_ENV_FILE
STAGING_RATE_LIMIT_PROFILE
PRODUCTION_RATE_LIMIT_PROFILE
```

If the env overlay file exists, it wins and should set `RATE_LIMIT_PROFILE=env-file`
plus the explicit `RATE_LIMIT_*` values. If the file is absent, the playbook
falls back to `STAGING_RATE_LIMIT_PROFILE` or `PRODUCTION_RATE_LIMIT_PROFILE`.

This keeps staging ready for temporary single-source load-test measurement while
keeping production/model-office conservative on a per-client basis by default.

## Container Image Deploys

The deploy playbooks pull packaged SocialPredict images from GitHub Container
Registry instead of building backend/frontend images on the Droplet. This keeps
deploys faster and avoids spending host CPU, RAM, and disk on Go/frontend build
work.

Default images:

```text
ghcr.io/openpredictionmarkets/socialpredict-backend:latest
ghcr.io/openpredictionmarkets/socialpredict-frontend:latest
```

Optional GitHub secrets can override the tag or image repository per
environment:

```text
STAGING_IMAGE_TAG
STAGING_BACKEND_IMAGE_NAME
STAGING_FRONTEND_IMAGE_NAME
PRODUCTION_IMAGE_TAG
PRODUCTION_BACKEND_IMAGE_NAME
PRODUCTION_FRONTEND_IMAGE_NAME
LOADTEST_IMAGE_TAG
LOADTEST_BACKEND_IMAGE_NAME
LOADTEST_FRONTEND_IMAGE_NAME
```

Staging repository dispatches carry `app_revision`, `frontend_image`, and
`backend_image`. The revision must be a full commit SHA and both image references
must identify the expected SocialPredict repositories using `@sha256:` digests.
The workflow validates this complete contract before accessing SSH credentials.
The playbook checks out that source commit, pulls the selected digests, writes
them into `.env`, and verifies the serving containers use those references.

SocialPredict builds and scans each candidate before publishing its staging tag
and dispatching these immutable references. Staging does not update production's
`latest` tag. Merge the Ansible contract changes before enabling the application
producer; old repository dispatches without a candidate are rejected.

Manual dispatch accepts the same three optional inputs. An all-empty manual
dispatch preserves the configured image defaults above; partially supplied
candidate inputs are rejected. Production and load-test image selection remain
unchanged.

## Temporary Load-Test Deploys

The `Deploy to Temporary Load-Test Host with Ansible` workflow deploys
SocialPredict to an ephemeral host, usually a raw-IP DigitalOcean Droplet used
for a short capacity-test window.

Required GitHub secrets:

```text
LOADTEST_PRIVATE_KEY
LOADTEST_USER
LOADTEST_HOST
LOADTEST_PORT
```

Optional GitHub secrets:

```text
LOADTEST_DOMAIN_OR_IP
LOADTEST_EMAIL
LOADTEST_PASSWORD
LOADTEST_RATE_LIMIT_ENV_FILE
LOADTEST_RATE_LIMIT_PROFILE
```

Defaults:

- `LOADTEST_DOMAIN_OR_IP` falls back to `LOADTEST_HOST`.
- `tls_mode` is supplied by workflow input and defaults to `http`.
- `LOADTEST_RATE_LIMIT_PROFILE` falls back to `loadtest`.
- `socialpredict_ref` is supplied by workflow input and defaults to `main`.

For a raw-IP temporary Droplet, run the workflow manually with:

```text
socialpredict_ref: main
tls_mode: http
domain_or_ip: <temporary droplet public IPv4>
```

To test an unmerged SocialPredict branch, set `socialpredict_ref` to that branch
name. For example, while testing the temporary HTTP install support before it is
merged:

```text
socialpredict_ref: feat/temp-loadtest-http-install
tls_mode: http
domain_or_ip: <temporary droplet public IPv4>
```

The playbook intentionally keeps `APP_ENV=production` and invokes the new
SocialPredict install shape:

```bash
./SocialPredict install -e production -d "$LOADTEST_DOMAIN_OR_IP" -r loadtest --tls-mode http
./SocialPredict up
```

Use `tls_mode: https` only when the temporary host has a real DNS name and
`LOADTEST_EMAIL` is configured for Let's Encrypt.
