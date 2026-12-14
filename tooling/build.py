#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare pinned inputs and build a native CowType package on the target system."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {
    'arch': 'arch', 'debian': 'deb', 'ubuntu': 'deb', 'deepin': 'deb',
    'openkylin': 'deb', 'fedora': 'rpm', 'opensusetumbleweed': 'rpm',
    'opensuseleap': 'rpm',
}
OS_IDS = {'opensuse-tumbleweed': 'opensusetumbleweed', 'opensuse-leap': 'opensuseleap'}


def run(*command, **kwargs):
    return subprocess.run([str(arg) for arg in command], cwd=ROOT, check=True, **kwargs)


def system_distribution():
    values = {}
    for line in Path('/etc/os-release').read_text().splitlines():
        if '=' in line and not line.startswith('#'):
            key, value = line.split('=', 1)
            parts = shlex.split(value)
            values[key] = parts[0] if parts else ''
    identity = values.get('ID', '').lower()
    family = OS_IDS.get(identity, identity)
    # Rolling releases and openKylin use the same labels as the CI matrix.
    suffix = '' if family in ('arch', 'opensusetumbleweed', 'openkylin') else values.get('VERSION_ID', '')
    if family == 'debian' and not suffix:
        suffix = 'unstable'
    return family, (family or 'unknown') + suffix


def distribution_family(target):
    for family in FAMILIES:
        if re.fullmatch(re.escape(family) + r'(?:[0-9][0-9.]*|unstable)?', target):
            return family
    raise ValueError('Unsupported distribution identifier: ' + target)


def require_tools(names):
    missing = [name for name in names if shutil.which(name) is None]
    if missing:
        raise ValueError('Missing build tools: ' + ', '.join(missing)
                         + '. Install native build dependencies listed in docs/BUILD.md.')


def check_environment(family):
    require_tools(['cargo', 'rustc', 'tar'])
    run('cargo', '--version')
    version = subprocess.check_output(['rustc', '--version'], text=True).strip()
    print(version, flush=True)
    match = re.match(r'rustc (\d+)\.(\d+)\.(\d+)', version)
    if not match or tuple(map(int, match.groups())) < (1, 88, 0):
        raise ValueError('Rust >= 1.88 is required. Update your toolchain first.')
    if family == 'source':
        return
    require_tools(['cmake', 'ninja', 'pkg-config', 'c++', 'strip', 'rsvg-convert'])
    for dependency in ('Fcitx5Core >= 5.1.11', 'openssl'):
        run('pkg-config', '--print-errors', '--exists', dependency)
    if family == 'arch':
        if os.geteuid() == 0:
            raise ValueError('Run as a regular user; makepkg cannot run as root.')
        if platform.machine() != 'x86_64':
            raise ValueError('The Arch PKGBUILD supports x86_64 only.')
        require_tools(['pacman', 'makepkg'])
        run('bash', '-c', 'source "$1"; pacman -T base-devel "${depends[@]}" "${makedepends[@]}"',
            'cowtype-dependencies', ROOT / 'packaging/arch/PKGBUILD.in')
    elif FAMILIES[family] == 'deb':
        require_tools(['dpkg', 'dpkg-deb', 'dpkg-shlibdeps'])
    else:
        require_tools(['rpmbuild'])


def prepare(work):
    print('Preparing pinned dictionaries and locked Rust dependencies. '
          'First use requires network access.', flush=True)
    run(sys.executable, ROOT / 'src-data-tools/dictionaries/manage.py', 'build-default',
        '--source-cache', ROOT / 'build/review', '--output', work / 'data')
    run('cargo', 'vendor', '--locked', '--versioned-dirs', '--manifest-path',
        ROOT / 'src-voice/Cargo.toml', work / 'voice-vendor')
    run(sys.executable, ROOT / 'tooling/package_arch.py',
        '--dictionary-dir', work / 'data', '--vendor-dir', work / 'voice-vendor')


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog='Examples: ./build.sh; ./build.sh arch; ./build.sh deb --check; '
               './build.sh source. Packages are written to dist/. Dependencies must be '
               'installed beforehand. Builds do not install packages or run tests.')
    parser.add_argument('target', nargs='?', choices=('arch', 'deb', 'rpm', 'source'),
                        help='Native package format, or source for the shared offline archive')
    parser.add_argument('--distro', help='Distribution label for CI (default: current system)')
    parser.add_argument('--check', action='store_true', help='Check prerequisites and source manifest without downloading or building')
    parser.add_argument('--prepared', action='store_true', help='Use already prepared dictionaries/vendor inputs without downloads')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist', help='Native package output directory (default: dist/)')
    args = parser.parse_args()
    stage = 'environment checks'
    try:
        host_family, host_target = system_distribution()
        target = args.target or FAMILIES.get(host_family)
        if target is None:
            raise ValueError('Unsupported distribution: ' + host_target)
        family = 'source' if target == 'source' else host_family
        if target != 'source' and FAMILIES.get(host_family) != target:
            raise ValueError(f'This system is {host_target}; package format {target} is incompatible.')
        distro = args.distro or host_target
        if args.distro and (target == 'source' or distribution_family(distro) != host_family):
            raise ValueError('--distro must identify the current distribution family.')
        check_environment(family)
        run(sys.executable, ROOT / 'tooling/development.py')
        if args.check:
            print('Build prerequisite and source checks passed.')
            return 0
        with ExitStack() as cleanup:
            source = ROOT
            if args.prepared:
                for directory in ('build/data/ice', 'build/data/wubi', 'build/voice-vendor'):
                    if not (ROOT / directory).is_dir():
                        raise ValueError('Missing prepared input: ' + directory
                                         + '. Run without --prepared to prepare it.')
            else:
                stage = 'input preparation'
                (ROOT / 'build').mkdir(exist_ok=True)
                work = Path(cleanup.enter_context(tempfile.TemporaryDirectory(
                    prefix='package-inputs-', dir=ROOT / 'build')))
                prepare(work)
                if family not in ('source', 'arch'):
                    version = tomllib.loads((ROOT / 'Cargo.toml').read_text())['package']['version']
                    run('tar', '-xf', ROOT / f'dist/cowtype-{version}-source.tar.gz', '-C', work)
                    source = work / f'cowtype-{version}'
            if family == 'source':
                if args.prepared:
                    run(sys.executable, ROOT / 'tooling/package_arch.py')
                return 0
            output = args.output.resolve()
            output.mkdir(parents=True, exist_ok=True)
            stage = 'native production package build'
            if family == 'arch':
                package_dir = ROOT / 'build/arch'
                if args.prepared:
                    run(sys.executable, ROOT / 'tooling/package_arch.py')
                subprocess.run(['makepkg', '--cleanbuild', '--force', '--noconfirm'],
                               cwd=package_dir, env=dict(os.environ, PKGDEST=str(output)), check=True)
            else:
                libdir = subprocess.check_output(
                    ['pkg-config', '--variable=libdir', 'Fcitx5Core'], text=True).strip()
                if not libdir.startswith('/usr/'):
                    raise ValueError('Expected Fcitx5 library directory under /usr/, got ' + libdir)
                run(sys.executable, source / 'tooling/package_linux.py', '--source', source,
                    '--format', target, '--distro', distro, '--libdir', libdir[5:],
                    '--output', output)
        print('Package build completed. Output: ' + str(output))
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f'Build failed during {stage}: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
