"""Build-entry routing checks with isolated inputs and no native builds or network."""
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stdout, redirect_stderr
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tooling'))
import build as builder


class BuildEntryTests(unittest.TestCase):
    def invoke(self, arguments, host=('debian', 'debian13')):
        with patch.object(sys, 'argv', ['build.sh', *arguments]), \
                patch.object(builder, 'system_distribution', return_value=host), \
                patch.object(builder, 'check_environment'), \
                patch.object(builder, 'run') as command, \
                patch.object(builder, 'prepare') as prepare, \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            result = builder.main()
        return result, command, prepare

    def test_check_never_downloads_or_builds(self):
        result, command, prepare = self.invoke(['deb', '--check'])
        self.assertEqual(result, 0)
        prepare.assert_not_called()
        self.assertEqual(len(command.call_args_list), 1)
        self.assertIn('development.py', str(command.call_args.args[1]))

    def test_foreign_target_is_rejected_before_any_command(self):
        result, command, prepare = self.invoke(['rpm'])
        self.assertEqual(result, 1)
        command.assert_not_called()
        prepare.assert_not_called()

    def test_explicit_format_preserves_each_distribution_label(self):
        for family, label, form in [('ubuntu', 'ubuntu26.04', 'deb'),
                                    ('deepin', 'deepin25', 'deb'),
                                    ('openkylin', 'openkylin', 'deb'),
                                    ('fedora', 'fedora45', 'rpm'),
                                    ('opensusetumbleweed', 'opensusetumbleweed', 'rpm')]:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for relative in ('build/data/ice', 'build/data/wubi', 'build/voice-vendor'):
                    (root / relative).mkdir(parents=True)
                with patch.object(builder, 'ROOT', root), \
                        patch.object(builder.subprocess, 'check_output', return_value='/usr/lib64\n'):
                    result, command, prepare = self.invoke(
                        [form, '--prepared', '--output', str(root / 'output')], host=(family, label))
                self.assertEqual(result, 0)
                prepare.assert_not_called()
                self.assertIn(label, command.call_args.args)
                self.assertIn(form, command.call_args.args)

    def test_all_ci_distribution_labels_are_recognized(self):
        for label, family in [('arch', 'arch'), ('fedora45', 'fedora'),
                              ('debianunstable', 'debian'), ('ubuntu26.04', 'ubuntu'),
                              ('deepin23', 'deepin'), ('deepin25', 'deepin'),
                              ('openkylin', 'openkylin'),
                              ('opensusetumbleweed', 'opensusetumbleweed'),
                              ('opensuseleap16.0', 'opensuseleap')]:
            self.assertEqual(builder.distribution_family(label), family)
        with self.assertRaises(ValueError):
            builder.distribution_family('debian;echo unsafe')

    def test_os_release_case_and_versions(self):
        for content, expected in [
            ('ID=Deepin\nVERSION_ID="25"\n', ('deepin', 'deepin25')),
            ('ID=opensuse-leap\nVERSION_ID="16.0"\n', ('opensuseleap', 'opensuseleap16.0')),
            ('ID=debian\n', ('debian', 'debianunstable')),
        ]:
            with patch.object(Path, 'read_text', return_value=content):
                self.assertEqual(builder.system_distribution(), expected)

    def test_prepared_deb_uses_native_multiarch_libdir_without_preparing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ('build/data/ice', 'build/data/wubi', 'build/voice-vendor'):
                (root / relative).mkdir(parents=True)
            with patch.object(builder, 'ROOT', root), \
                    patch.object(builder.subprocess, 'check_output', return_value='/usr/lib/aarch64-linux-gnu\n'):
                result, command, prepare = self.invoke(['--prepared', '--output', str(root / 'output')])
            self.assertEqual(result, 0)
            prepare.assert_not_called()
            package = command.call_args.args
            self.assertIn('deb', package)
            self.assertIn('debian13', package)
            self.assertIn('lib/aarch64-linux-gnu', package)

    def test_prepared_rpm_keeps_distribution_and_lib64(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ('build/data/ice', 'build/data/wubi', 'build/voice-vendor'):
                (root / relative).mkdir(parents=True)
            with patch.object(builder, 'ROOT', root), \
                    patch.object(builder.subprocess, 'check_output', return_value='/usr/lib64\n'):
                result, command, prepare = self.invoke(
                    ['rpm', '--distro', 'opensuseleap16.0', '--prepared', '--output', str(root / 'output')],
                    host=('opensuseleap', 'opensuseleap16.0'))
            self.assertEqual(result, 0)
            prepare.assert_not_called()
            package = command.call_args.args
            self.assertIn('rpm', package)
            self.assertIn('opensuseleap16.0', package)
            self.assertIn('lib64', package)

    def test_prepared_arch_refreshes_archive_before_makepkg(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ('build/data/ice', 'build/data/wubi', 'build/voice-vendor', 'build/arch'):
                (root / relative).mkdir(parents=True)
            # A stale PKGBUILD must not bypass archive generation.
            (root / 'build/arch/PKGBUILD').write_text('stale synthetic recipe')
            with patch.object(builder, 'ROOT', root), patch.object(builder.subprocess, 'run') as native:
                result, command, prepare = self.invoke(
                    ['arch', '--prepared', '--output', str(root / 'output')], host=('arch', 'arch'))
            self.assertEqual(result, 0)
            prepare.assert_not_called()
            self.assertEqual(command.call_args.args[1], root / 'tooling/package_arch.py')
            self.assertEqual(native.call_args.args[0][0], 'makepkg')
            self.assertEqual(native.call_args.kwargs['env']['PKGDEST'], str(root / 'output'))

    def test_missing_prepared_inputs_fail_without_downloads(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(builder, 'ROOT', Path(directory)):
            result, command, prepare = self.invoke(['--prepared'])
            self.assertEqual(result, 1)
            prepare.assert_not_called()
            self.assertEqual(len(command.call_args_list), 1)

    def test_input_preparation_uses_fresh_directory_and_cleans_it(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(builder, 'ROOT', Path(directory)):
            workspaces = []
            for _ in range(2):
                result, _, prepare = self.invoke(['source'])
                self.assertEqual(result, 0)
                workspace = prepare.call_args.args[0]
                workspaces.append(workspace)
                self.assertFalse(workspace.exists())
            self.assertNotEqual(*workspaces)

    def test_old_rust_is_reported_before_native_tools(self):
        with patch.object(builder, 'require_tools'), patch.object(builder, 'run'), \
                patch.object(builder.subprocess, 'check_output', return_value='rustc 1.81.0 (synthetic)'), \
                redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'Rust >= 1.88'):
                builder.check_environment('source')


if __name__ == '__main__':
    unittest.main()
