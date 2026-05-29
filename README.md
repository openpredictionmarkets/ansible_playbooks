# SocialPredict Ansible Playbooks

This repo holds the Ansible playbooks for deploying
[SocialPredict](https://github.com/openpredictionmarkets/socialpredict) to
OpenPredictionMarkets staging and production/model-office hosts.

## Rate-Limit Profiles

SocialPredict runtime rate limits are owned by the application `.env`, but the
deploy playbooks select the install profile by setting `RATE_LIMIT_PROFILE`
while running `./SocialPredict install`.

Defaults:

- Staging: `small-droplet-staging`
- Production/model office: `secure-default`

Optional GitHub secrets can override those defaults:

```text
STAGING_RATE_LIMIT_PROFILE
PRODUCTION_RATE_LIMIT_PROFILE
```

If those secrets are unset or empty, the playbook defaults above are used. This
keeps staging ready for load-test measurement on the small DigitalOcean droplet
while keeping production conservative by default.
