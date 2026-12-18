import re
import subprocess
import unittest
from pathlib import Path

import yaml

from support import ROOT, SUBMODULE


class StructureTests(unittest.TestCase):
    def test_frontmatter(self):
        content = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        match = re.match(r'\A---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
        self.assertIsNotNone(match, 'SKILL.md YAML frontmatter missing')
        data = yaml.safe_load(match.group(1))
        self.assertIsInstance(data, dict)
        self.assertEqual(data.get('name'), 'ai-writing')
        self.assertIsInstance(data.get('description'), str)
        self.assertTrue(data['description'].strip())

    def test_required_files_and_links(self):
        required = ['SKILL.md', 'references/style-guide.md', 'references/sentence-rules.md',
                    'references/structure-rules.md', 'references/conciseness-rules.md',
                    'references/document-selection.md', 'references/review-checklist.md',
                    'references/integration-im-not-ai.md', 'examples/preferred.md',
                    'examples/before-after.md', 'examples/preference-tests.md']
        for name in required:
            with self.subTest(path=name):
                self.assertTrue((ROOT / name).is_file(), name)
        for name in ('SKILL.md', 'references/document-selection.md',
                     'references/integration-im-not-ai.md'):
            document = ROOT / name
            for target in re.findall(r'\]\(([^)]+)\)', document.read_text(encoding='utf-8')):
                if '://' in target or target.startswith('#'):
                    continue
                with self.subTest(document=name, target=target):
                    self.assertTrue((document.parent / target.split('#', 1)[0]).is_file(), target)

    def test_submodule_commit(self):
        def git(*args, cwd=ROOT):
            return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()
        recorded = git('rev-parse', f':{SUBMODULE.as_posix()}')
        self.assertEqual(git('rev-parse', 'HEAD', cwd=ROOT / SUBMODULE), recorded)
        status = git('submodule', 'status', '--recursive')
        for line in status.splitlines():
            self.assertFalse(line.startswith(('-', '+', 'U')), line)


if __name__ == '__main__':
    unittest.main()
