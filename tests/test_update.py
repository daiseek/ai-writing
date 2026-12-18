from support import GitFixture, SUBMODULE


class UpdateTests(GitFixture):
    def test_normal_update_and_repeat_initializes_pinned_submodule(self):
        (self.seed / 'new-file').write_text('new', encoding='utf-8')
        self.commit(self.seed, 'advance parent')
        self.push_seed()
        self.script('update.sh')
        self.assertEqual((self.repo / 'new-file').read_text(), 'new')
        self.assertTrue(self.install_link().is_symlink())
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.repo / SUBMODULE).stdout.strip(),
                         self.git('rev-parse', f'HEAD:{SUBMODULE}', cwd=self.repo).stdout.strip())
        self.script('update.sh')

    def test_upstream_changes_only_submodule_reference(self):
        remote_work = self.directory / 'external-work'
        self.git('clone', str(self.external), str(remote_work))
        (remote_work / 'new-file').write_text('new', encoding='utf-8')
        self.commit(remote_work, 'advance external')
        self.git('push', 'origin', 'HEAD', cwd=remote_work)
        before = self.git('rev-parse', f'HEAD:{SUBMODULE}', cwd=self.repo).stdout.strip()
        result = self.script('update.sh', '--upstream')
        after = self.git('rev-parse', 'HEAD', cwd=self.repo / SUBMODULE).stdout.strip()
        self.assertNotEqual(before, after)
        self.assertEqual(after, self.git('rev-parse', 'HEAD', cwd=remote_work).stdout.strip())
        self.assertIn(before, result.stdout)
        self.assertIn(after, result.stdout)
        self.assertEqual(before, self.git('rev-parse', f'HEAD:{SUBMODULE}', cwd=self.repo).stdout.strip())

    def test_dirty_parent_and_submodule_are_preserved(self):
        dirty = self.repo / 'untracked'
        dirty.write_text('preserve', encoding='utf-8')
        self.script('update.sh', success=False)
        self.assertEqual(dirty.read_text(), 'preserve')
        dirty.unlink()
        self.git('submodule', 'update', '--init', '--recursive', cwd=self.repo)
        sub_dirty = self.repo / SUBMODULE / 'untracked'
        sub_dirty.write_text('preserve', encoding='utf-8')
        self.script('update.sh', success=False)
        self.assertEqual(sub_dirty.read_text(), 'preserve')

    def test_non_fast_forward_preserves_local_commit(self):
        (self.repo / 'local').write_text('local', encoding='utf-8')
        self.commit(self.repo, 'local')
        before = self.git('rev-parse', 'HEAD', cwd=self.repo).stdout.strip()
        (self.seed / 'remote').write_text('remote', encoding='utf-8')
        self.commit(self.seed, 'remote')
        self.push_seed()
        self.script('update.sh', success=False)
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.repo).stdout.strip(), before)
        self.assertEqual((self.repo / 'local').read_text(), 'local')

    def test_unreachable_parent_and_submodule(self):
        self.git('remote', 'set-url', 'origin', str(self.directory / 'absent.git'), cwd=self.repo)
        self.script('update.sh', success=False)
        self.assertFalse(self.install_link().exists())
        self.git('remote', 'set-url', 'origin', str(self.remote), cwd=self.repo)
        self.git('config', '-f', '.gitmodules',
                 'submodule.external/Should_Developers_wrtie_well.url',
                 str(self.directory / 'absent-submodule.git'), cwd=self.seed)
        self.commit(self.seed, 'broken submodule')
        self.push_seed()
        self.script('update.sh', success=False)
        self.assertFalse(self.install_link().exists())

    def test_unreachable_upstream_keeps_current_commit(self):
        self.git('submodule', 'update', '--init', '--recursive', cwd=self.repo)
        before = self.git('rev-parse', 'HEAD', cwd=self.repo / SUBMODULE).stdout.strip()
        self.external.rename(self.directory / 'moved-external.git')
        result = self.script('update.sh', '--upstream', success=False)
        self.assertIn('갱신에 실패', result.stdout)
        self.assertEqual(before, self.git('rev-parse', 'HEAD', cwd=self.repo / SUBMODULE).stdout.strip())
        self.assertFalse(self.install_link().exists())

    def test_remote_missing_file_and_install_conflict(self):
        (self.seed / 'references/style-guide.md').unlink()
        self.commit(self.seed, 'missing required file')
        self.push_seed()
        result = self.script('update.sh', success=False)
        self.assertIn('style-guide.md', result.stdout)
        self.assertFalse(self.install_link().exists())

    def test_install_path_conflict(self):
        link = self.install_link()
        link.parent.mkdir(parents=True)
        link.write_text('preserve', encoding='utf-8')
        self.script('update.sh', success=False)
        self.assertEqual(link.read_text(), 'preserve')
