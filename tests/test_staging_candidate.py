import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_staging_candidate.py"
REVISION = "a" * 40
FRONTEND = "ghcr.io/openpredictionmarkets/socialpredict-frontend@sha256:" + "b" * 64
BACKEND = "ghcr.io/openpredictionmarkets/socialpredict-backend@sha256:" + "c" * 64


class StagingCandidateTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.exists(), "staging candidate validation is not implemented")
        spec = importlib.util.spec_from_file_location("validate_staging_candidate", SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_accepts_a_complete_digest_pinned_candidate(self):
        self.assertTrue(self.module.validate_candidate(REVISION, FRONTEND, BACKEND, required=True))

    def test_rejects_repository_dispatch_without_a_candidate(self):
        with self.assertRaises(ValueError):
            self.module.validate_candidate("", "", "", required=True)

    def test_preserves_empty_legacy_manual_dispatch(self):
        self.assertFalse(self.module.validate_candidate("", "", "", required=False))

    def test_rejects_partial_candidates_even_for_manual_dispatch(self):
        for values in [(REVISION, "", ""), ("", FRONTEND, BACKEND), (REVISION, FRONTEND, "")]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.module.validate_candidate(*values, required=False)

    def test_rejects_non_commit_revisions(self):
        for revision in ["main", "a" * 39, "A" * 40, REVISION + "\n"]:
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                self.module.validate_candidate(revision, FRONTEND, BACKEND, required=True)

    def test_rejects_mutable_image_tags(self):
        with self.assertRaises(ValueError):
            self.module.validate_candidate(REVISION, FRONTEND.split("@")[0] + ":latest", BACKEND, required=True)

    def test_rejects_foreign_or_swapped_image_repositories(self):
        for image in [BACKEND, FRONTEND.replace("openpredictionmarkets", "other")]:
            with self.subTest(image=image), self.assertRaises(ValueError):
                self.module.validate_candidate(REVISION, image, BACKEND, required=True)

    def test_rejects_malformed_or_extra_digest_input(self):
        for image in [FRONTEND[:-1], FRONTEND + "\n", FRONTEND + ";echo unexpected"]:
            with self.subTest(image=image), self.assertRaises(ValueError):
                self.module.validate_candidate(REVISION, image, BACKEND, required=True)


if __name__ == "__main__":
    unittest.main()
