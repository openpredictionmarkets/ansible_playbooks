#!/usr/bin/env python3
"""Validate staging candidate identity before a deployment can access the host."""

import os
import re
import sys


def validate_candidate(revision, frontend_image, backend_image, *, required):
    if not any((revision, frontend_image, backend_image)) and not required:
        return False
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("staging candidate requires a full lowercase source commit SHA")
    for component, image in [("frontend", frontend_image), ("backend", backend_image)]:
        pattern = rf"ghcr\.io/openpredictionmarkets/socialpredict-{component}@sha256:[0-9a-f]{{64}}"
        if not isinstance(image, str) or not re.fullmatch(pattern, image):
            raise ValueError(f"staging candidate requires its expected {component} repository by digest")
    return True


def main():
    revision = os.environ.get("STAGING_APP_REVISION", "")
    try:
        pinned = validate_candidate(
            revision,
            os.environ.get("STAGING_FRONTEND_IMAGE", ""),
            os.environ.get("STAGING_BACKEND_IMAGE", ""),
            required=os.environ.get("GITHUB_EVENT_NAME") == "repository_dispatch",
        )
    except ValueError as error:
        print(f"Invalid staging candidate: {error}", file=sys.stderr)
        return 1
    print(f"Validated staging candidate {revision}" if pinned else "Manual staging deploy uses configured image defaults")
    return 0


if __name__ == "__main__":
    sys.exit(main())
