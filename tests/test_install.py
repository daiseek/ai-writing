from support import GitFixture, SUBMODULE


class InstallTests(GitFixture):
    def test_initial_and_repeat_install_from_other_directory(self):
        self.assertFalse((self.repo / SUBMODULE / '.git').exists())
        self.script('install.sh')
        link = self.install_link()
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), self.repo.resolve())
        actual = self.git('rev-parse', 'HEAD', cwd=self.repo / SUBMODULE).stdout.strip()
        expected = self.git('rev-parse', f'HEAD:{SUBMODULE}', cwd=self.repo).stdout.strip()
        self.assertEqual(actual, expected)
        self.script('install.sh')
        self.assertEqual(link.resolve(), self.repo.resolve())

    def test_missing_internal_file(self):
        (self.repo / 'references/style-guide.md').unlink()
        result = self.script('install.sh', success=False)
        self.assertIn('references/style-guide.md', result.stdout)
        self.assertFalse(self.install_link().exists())
    def test_missing_external_reference(self):
        external_work = self.directory / 'external-work'
        self.git('clone', str(self.external), str(external_work))
        (external_work / '02_checklists/00_common/01_common_quality.md').unlink()
        self.commit(external_work, 'remove external file')
        self.git('push', 'origin', 'HEAD', cwd=external_work)
        self.git('fetch', cwd=self.seed / SUBMODULE)
        self.git('checkout', '--detach', 'origin/HEAD', cwd=self.seed / SUBMODULE)
        self.commit(self.seed, 'update fixture pin')
        self.push_seed()
        self.git('pull', '--ff-only', cwd=self.repo)
        result = self.script('install.sh', success=False)
        self.assertIn('01_common_quality.md', result.stdout)
        self.assertFalse(self.install_link().exists())

    def test_existing_file_directory_and_symlink_are_preserved(self):
        link = self.install_link()
        link.parent.mkdir(parents=True)
        for kind in ('file', 'directory', 'symlink'):
            with self.subTest(kind=kind):
                target = self.directory / 'existing target'
                target.write_text('preserve', encoding='utf-8')
                if kind == 'file':
                    link.write_text('preserve', encoding='utf-8')
                elif kind == 'directory':
                    link.mkdir()
                    (link / 'contents').write_text('preserve', encoding='utf-8')
                else:
                    link.symlink_to(target)
                self.script('install.sh', success=False)
                if kind == 'file':
                    self.assertEqual(link.read_text(), 'preserve')
                    link.unlink()
                elif kind == 'directory':
                    self.assertEqual((link / 'contents').read_text(), 'preserve')
                    (link / 'contents').unlink()
                    link.rmdir()
                else:
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(target.read_text(), 'preserve')
                    link.unlink()
