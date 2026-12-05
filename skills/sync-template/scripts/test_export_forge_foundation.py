"""Check which tracked files a fresh customer receives from a Forge revision."""
import io
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest


EXPORT = Path(__file__).with_name("export-forge-foundation.sh")


class FoundationExportTest(unittest.TestCase):
    def test_uses_pinned_source_and_omits_provider_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", "-C", directory, *args], text=True).strip()

            application = ["src/route.ts", "openspec/config.yaml", ".env.example", ".env.schema"]
            provider = [
                "docs/registry-sync.md", "docs/registry-sync/forge-inventory-history.yaml",
                ".sync-template/config.json", ".agents/configs/.sync-template/report.html",
                "openspec/changes/example/tasks.md", "openspec/specs/stack/spec.md",
                ".release/config.json", "docs/releases/v1.md", "MECHANICS.md",
                ".env.local", ".mcp.json", ".vscode/mcp.json",
            ]
            git("init", "-q")
            for name in application + provider:
                file = repo / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(name)
            git("add", "--force", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--no-verify", "-qm", "fixture")
            pinned = git("rev-parse", "HEAD")
            (repo / application[0]).write_text("later change")
            result = subprocess.check_output(["sh", str(EXPORT), directory, pinned])
            with tarfile.open(fileobj=io.BytesIO(result)) as archive:
                files = {member.name for member in archive if member.isfile()}
                self.assertEqual(files, set(application))
                self.assertEqual(archive.extractfile(application[0]).read(), application[0].encode())
