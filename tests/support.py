import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBMODULE = Path('external/Should_Developers_wrtie_well')


class GitFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='ai-writing-test-')
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.home = self.directory / 'isolated home'
        self.home.mkdir()
        self.env = os.environ.copy()
        for key in list(self.env):
            if key.startswith('GIT_'):
                self.env.pop(key)
        self.env.update({
            'HOME': str(self.home), 'GIT_CONFIG_NOSYSTEM': '1',
            'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ALLOW_PROTOCOL': 'file',
            'GIT_TERMINAL_PROMPT': '0', 'GIT_AUTHOR_NAME': 'Test',
            'GIT_AUTHOR_EMAIL': 'test@example.invalid', 'GIT_COMMITTER_NAME': 'Test',
            'GIT_COMMITTER_EMAIL': 'test@example.invalid',
        })
        self.external = self.directory / 'external.git'
        self.git('clone', '--bare', str(ROOT / SUBMODULE), str(self.external))
        pinned = self.git('rev-parse', 'HEAD', cwd=ROOT / SUBMODULE).stdout.strip()
        self.git('--git-dir', str(self.external), 'update-ref', 'refs/heads/main', pinned)
        self.git('--git-dir', str(self.external), 'symbolic-ref', 'HEAD', 'refs/heads/main')
        self.seed = self.directory / 'seed'
        self.seed.mkdir()
        self.git('init', '-b', 'main', cwd=self.seed)
        for name in ('SKILL.md', 'install.sh', 'update.sh'):
            shutil.copy2(ROOT / name, self.seed / name)
        for name in ('references', 'examples'):
            shutil.copytree(ROOT / name, self.seed / name)
        self.git('submodule', 'add', str(self.external), str(SUBMODULE), cwd=self.seed)
        # The checked-out submodule, rather than its default branch, is the fixture pin.
        self.git('checkout', '--detach', pinned, cwd=self.seed / SUBMODULE)
        self.git('add', '.', cwd=self.seed)
        self.git('commit', '-m', 'fixture', cwd=self.seed)
        self.remote = self.directory / 'parent.git'
        self.git('clone', '--bare', str(self.seed), str(self.remote))
        self.repo = self.directory / 'repository with spaces'
        self.git('clone', str(self.remote), str(self.repo))

    def run_command(self, args, *, cwd=None, success=True):
        result = subprocess.run(args, cwd=cwd or self.directory, env=self.env,
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def git(self, *args, cwd=None, success=True):
        return self.run_command(['git', *args], cwd=cwd, success=success)

    def script(self, name, *args, success=True):
        return self.run_command(['bash', str(self.repo / name), *args], success=success)

    def commit(self, repo, message):
        self.git('add', '-A', cwd=repo)
        self.git('commit', '-m', message, cwd=repo)

    def push_seed(self):
        self.git('push', str(self.remote), 'HEAD:main', cwd=self.seed)

    def install_link(self):
        return self.home / '.agents/skills/ai-writing'
