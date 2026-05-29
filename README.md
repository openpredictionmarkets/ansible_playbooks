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
