#!/usr/bin/env python3
# Code by ~Xipzer
"""A read-only look at how this computer is set up. Changes nothing and prints no secret. It sends nothing about you
anywhere; on a Mac the system itself asks Apple which updates wait.

python3 check.py          a table
python3 check.py --json   the same for a program

Keep both private: they list what is open and the names of your keys. "unknown" means that it could not be read, not that
it is fine: look yourself, WALK.md says how.
"""
import json, os, platform, re, shutil, socket, stat, subprocess, sys
from pathlib import Path

HOME, rows = Path.home(), []

def ask(*cmd, both=False):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL, errors='replace')
    except (OSError, subprocess.TimeoutExpired):
        return None
    text = done.stdout + (done.stderr if both else '')
    return None if done.returncode and not text.strip() else text

def run(*cmd, both=False):
    return ask(*cmd, both=both) or ''

def say(step, what, state, now):
    rows.append(dict(step=step, what=what, state=state, now=now))

def read(path):
    try: return Path(path).read_text(errors='replace')
    except OSError: return ''

def listeners(lines, where='', only=''):
    """Ports others can reach, from (address, port, program). None: nobody could say."""
    what = where + 'Others on the network can reach'
    if lines is None: return say(5, what, 'unknown', 'not readable')
    found = {}
    for address, port, program in lines:
        address = address.strip('[]')
        if address.endswith('%lo0'): continue
        address = address.split('%')[0]
        if address.startswith('127.') or address in ('::1', 'localhost') or address.startswith('::ffff:127.'): continue
        found.setdefault(int(port), program or "another user's")
    text = ', '.join(f'{port} ({program})' for port, program in sorted(found.items()))
    say(5, what, 'look' if found else 'unknown' if only else 'good', (text or 'nothing') + (f'; {only}' if only else ''))

def linux():
    release = dict(re.findall(r'^(\w+)="?([^"\n]*)', read('/etc/os-release'), re.M))
    waits = os.path.exists('/var/run/reboot-required')
    tells = re.search(r'debian|ubuntu', release.get('ID', '') + ' ' + release.get('ID_LIKE', ''))
    say(2, 'System', 'better' if waits else 'good' if tells else 'unknown', release.get('PRETTY_NAME', 'Linux') + (', waits for a restart' if waits else ', no restart waits' if tells else ', does not say whether a restart waits'))
    wsl = 'microsoft' in platform.release().lower()
    root = run('findmnt', '-no', 'SOURCE', '/').strip().split('[')[0]
    kinds = ask('lsblk', '-srno', 'TYPE', root) if root.startswith('/dev/') else None
    if not wsl: say(3, 'Disk encryption of the system', 'unknown' if not kinds else 'good' if 'crypt' in kinds else 'hole', 'not readable' if not kinds else 'on' if 'crypt' in kinds else 'none found')
    answer = ask('ss', '-tlnpH')
    lines = None if answer is None else []
    for line in (answer or '').splitlines():
        part = line.split()
        if len(part) > 3:
            address, _, port = part[3].rpartition(':')
            name = re.search(r'\(\("([^"]+)"', line)
            lines.append((address, port, name.group(1) if name else ''))
    listeners(lines)
    on = lambda unit: run('systemctl', 'is-active', unit).strip() == 'active'
    wall = [name for name, there in (('ufw', 'ENABLED=yes' in read('/etc/ufw/ufw.conf')), ('firewalld', on('firewalld'))) if there]
    if not wsl: say(5, 'Firewall', 'good' if wall else 'look', ', '.join(wall) or ('nftables is on: read its rules' if on('nftables') else 'neither ufw nor firewalld is on'))
    if any(on(unit) for unit in ('ssh', 'sshd', 'ssh.socket')) or any(port == '22' for _, port, _ in lines or []): ssh_server()

def ssh_settings(path, seen=()):
    """The lines of an SSH server's settings in the order in which it reads them. None: one of the files is closed to us."""
    try: text = Path(path).read_text(errors='replace')
    except OSError: return None
    out = []
    for line in text.splitlines():
        word = line.split('#')[0].replace('=', ' ', 1).split()
        if not word: continue
        if word[0].lower() != 'include':
            out.append((word[0].lower(), ' '.join(word[1:]).strip('"').lower()))
            continue
        for pattern in word[1:]:
            pattern = Path('/etc/ssh') / pattern.strip('"')
            if pattern.parent.is_dir() and not os.access(pattern.parent, os.R_OK | os.X_OK): return None
            for one in sorted(pattern.parent.glob(pattern.name)):
                more = None if str(one) in seen else ssh_settings(one, (*seen, str(path)))
                if more is None: return None
                out += more
    return out

def ssh_server():
    lines = ssh_settings('/etc/ssh/sshd_config')
    what, prove = 'SSH login with a password', '. Prove it: sudo sshd -T | grep -i -E "passwordauth|kbdinter"'
    if lines is None: return say(8, what, 'unknown', 'not all settings are readable' + prove)
    if any(key == 'match' for key, _ in lines): return say(8, what, 'unknown', 'a Match block decides' + prove.replace('sshd -T', 'sshd -T -C user=NAME,host=x,addr=203.0.113.7'))
    first = {}
    for key, value in lines: first.setdefault({'challengeresponseauthentication': 'kbdinteractiveauthentication'}.get(key, key), value)
    if first.get('passwordauthentication') != 'no': return say(8, what, 'better', 'allowed')
    if first.get('kbdinteractiveauthentication') != 'no': return say(8, what, 'better', 'may still work: PasswordAuthentication is no, KbdInteractiveAuthentication is not' + prove)
    say(8, what, 'good', 'off')

def answers(port):
    with socket.socket() as door:
        door.settimeout(1)
        return door.connect_ex(('127.0.0.1', port)) == 0

def mac():
    update = run('softwareupdate', '--list', both=True)
    waits = re.findall(r'^\* Label: (.+)', update, re.M)
    none = 'No new software available' in update
    say(2, 'System', 'better' if waits else 'good' if none else 'unknown', f'macOS {platform.mac_ver()[0]}' + (f', {len(waits)} updates wait' if waits else '' if none else ', Apple could not be asked for updates'))
    vault = run('fdesetup', 'status')
    say(3, 'Disk encryption (FileVault)', 'good' if 'FileVault is On' in vault else 'hole' if 'FileVault is Off' in vault else 'unknown', 'on' if 'FileVault is On' in vault else 'off' if 'FileVault is Off' in vault else 'not readable')
    lines = []
    for line in run('lsof', '+c0', '-nP', '-iTCP', '-sTCP:LISTEN').splitlines()[1:]:
        part = line.split()
        if len(part) > 8:
            address, _, port = part[8].rpartition(':')
            if port.isdigit(): lines.append((address, port, part[0].replace('\\x20', ' ')))
    listeners(lines, only='your own programs only, for all: sudo lsof -nP -iTCP -sTCP:LISTEN')
    shared = [name for port, name in ((22, 'Remote Login (SSH)'), (445, 'File Sharing'), (5900, 'Screen Sharing')) if answers(port)]
    say(5, 'Sharing by the system', 'look' if shared else 'good', ', '.join(shared) or 'no remote login, file or screen sharing answers')
    state = run('/usr/libexec/ApplicationFirewall/socketfilterfw', '--getglobalstate')
    say(5, 'Firewall', 'better' if 'disabled' in state else 'good' if 'enabled' in state else 'unknown', 'off' if 'disabled' in state else 'on' if 'enabled' in state else 'not readable')
    if answers(22): ssh_server()

WINDOWS = r'''
$ErrorActionPreference='SilentlyContinue'
"version=Windows " + (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').DisplayVersion
"restart=" + (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired')
"disk=" + (New-Object -ComObject Shell.Application).NameSpace($env:SystemDrive).Self.ExtendedProperty('System.Volume.BitLockerProtection')
"defender=" + (Get-MpComputerStatus).RealTimeProtectionEnabled
"firewall=" + ((Get-NetFirewallProfile | ? { $_.Enabled -eq 'True' } | measure).Count)
"desktop=" + (Get-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server').fDenyTSConnections
Get-Process | ? { $_.ProcessName -match '^(cloudflared|ngrok|anydesk|teamviewer.*|rustdesk|sunshine|parsecd|.*vnc.*)$' } | % { "remote=$($_.ProcessName.ToLower())" }
Get-NetTCPConnection -State Listen | % { "port=$($_.LocalAddress) $($_.LocalPort) $((Get-Process -Id $_.OwningProcess).ProcessName)" }
'''

def windows(shell):
    lines = [line.partition('=') for line in run(shell, '-NoProfile', '-Command', WINDOWS).replace('\r', '').splitlines()]
    one = {k: v.strip() for k, _, v in lines if k not in ('port', 'remote')}
    if not one.get('version'): return say(2, 'Windows', 'unknown', 'PowerShell gave no answer')
    waits = one.get('restart') == 'True'
    say(2, 'Windows', 'better' if waits else 'good', one['version'] + (', waits for a restart' if waits else ', no restart waits'))
    disk = {'1': ('good', 'on'), '3': ('look', 'being encrypted'), '5': ('better', 'paused'), '2': ('hole', 'off')}
    say(3, 'Windows: disk encryption (BitLocker)', *disk.get(one.get('disk'), ('unknown', 'not readable: Settings, Device encryption')))
    guard = {'True': ('good', 'Defender is on'), 'False': ('look', 'Defender is off (another program may do it)')}
    say(5, 'Windows: virus protection', *guard.get(one.get('defender'), ('unknown', 'not readable')))
    wall = one.get('firewall') or ''
    say(5, 'Windows: firewall', *(('unknown', 'not readable') if not wall.isdigit() else ('good', 'on') if wall == '3' else ('hole', 'off for at least one kind of network')))
    desktop = {'1': ('good', 'off'), '0': ('look', 'on')}
    say(7, 'Windows: Remote Desktop', *desktop.get(one.get('desktop'), ('unknown', 'not readable')))
    remote = sorted({v.strip() for k, _, v in lines if k == 'remote'})
    say(6, 'Windows: tunnels and remote control running', 'look' if remote else 'good', ', '.join(remote) or 'none known')
    ports = [(p[0], p[1], ' '.join(p[2:])) for p in (v.split() for k, _, v in lines if k == 'port') if len(p) > 1]
    listeners([p for p in ports if int(p[1]) < 49152] if ports else None, 'Windows: ')

def version(program):
    found = re.search(r'(\d+)\.(\d+)\.(\d+)', run(shutil.which(program), '--version'))
    return tuple(int(n) for n in found.groups()) if found else (0, 0, 0)

def key_state(path):
    """Whether a private key opens without a passphrase: ssh-keygen says so, and prints the public half only."""
    if os.name != 'nt' and stat.S_IMODE(path.stat().st_mode) & 0o077: return 'open'
    try: done = subprocess.run(['ssh-keygen', '-y', '-P', '', '-f', str(path)], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL, errors='replace')
    except (OSError, subprocess.TimeoutExpired): return 'unsure'
    return 'bare' if done.returncode == 0 else 'locked' if 'incorrect passphrase' in done.stderr else 'unsure'

def everywhere():
    names = ('cloudflared', 'ngrok', 'localtunnel', 'anydesk', 'teamviewer', 'rustdesk', 'sunshine', 'parsec', 'x11vnc', 'vino-server')
    if os.name != 'nt':
        running = {Path(line.strip()).name.lower() for line in run('ps', '-axo', 'comm=').splitlines() if line.strip() and 'CoreParsec' not in line}
        found = sorted(n for n in names if any(r.startswith(n) for r in running))
        say(6, 'Tunnels and remote control running', 'look' if found else 'good' if running else 'unknown', ', '.join(found) or ('none known' if running else 'not readable'))
    keys = [line for line in read(HOME / '.ssh/authorized_keys').splitlines() if line.strip() and not line.startswith('#')]
    free = [line for line in keys if re.match(r'(ssh-|sk-|ecdsa-)', line)]
    if keys: say(8, 'Keys that may log in here', 'look', f'{len(keys)}, {len(free)} of them without any limit: ' + ', '.join(sorted({(line.split() + ["", "", "no name"])[2] if len(line.split()) > 2 else 'no name' for line in free})))
    private = [p for p in sorted((HOME / '.ssh').glob('*')) if p.is_file() and 'PRIVATE KEY' in read(p)[:200]]
    states = {path.name: key_state(path) for path in private}
    has = lambda state: [name for name, one in states.items() if one == state]
    if has('open'): say(8, 'Private SSH keys other users here can read', 'hole', ', '.join(has('open')))
    if private: say(8, 'Private keys in .ssh without a passphrase', 'better' if has('bare') else 'unknown' if has('unsure') or has('open') else 'good', ', '.join(has('bare')) or ('could not be tried: ' + ', '.join(has('open') + has('unsure')) if has('open') or has('unsure') else 'none'))
    if os.name != 'nt':
        known = ['.npmrc', '.netrc', '.pypirc', '.git-credentials', '.aws/credentials', '.config/gh/hosts.yml', '.docker/config.json', '.kube/config']
        found = [HOME / name for name in known if (HOME / name).is_file()]
        skip = {'node_modules', '.cache', '.cargo', '.git', 'Library', '.npm', '.rustup', '.venv'}
        for folder, folders, files in os.walk(HOME):
            deep = len(Path(folder).relative_to(HOME).parts)
            folders[:] = [f for f in folders if f not in skip and not os.path.ismount(os.path.join(folder, f))] if deep < 4 else []
            found += [Path(folder) / f for f in files if re.fullmatch(r'\.env(?!.*(example|sample|template))(\.[\w.-]+)?', f)]
        def shared(path):
            try: return bool(stat.S_IMODE(path.stat().st_mode) & 0o077)
            except OSError: return False
        loose = [str(p.relative_to(HOME)) for p in found if shared(p)]
        say(9, 'Key files other users here can read', 'hole' if loose else 'good', (', '.join(loose[:12]) + (f' and {len(loose) - 12} more' if len(loose) > 12 else '')) or 'none found, four folders deep')
    inherited = sorted(k for k in os.environ if re.search(r'TOKEN|SECRET|PASSWORD|API_?KEY|PRIVATE', k, re.I))
    say(9, 'Secrets every program started here inherits', 'better' if inherited else 'good', ', '.join(inherited) or 'none by its name')
    rules = {
        'npm': (HOME / '.npmrc', r'^\s*min-release-age\s*=\s*"?[1-9]', (11, 10, 0)),
        'bun': (HOME / '.bunfig.toml', r'^\s*minimumReleaseAge\s*=\s*[1-9]', (1, 3, 0)),
        'uv': (Path(os.environ.get('APPDATA') or HOME / '.config') / 'uv/uv.toml', r'^\s*exclude-newer\s*=\s*"\S', (0, 9, 17)),
    }
    have = {name: version(name) for name in rules if shutil.which(name)}
    without = [name for name in have if not re.search(rules[name][1], read(rules[name][0]), re.M)]
    old = [name for name in have if name not in without and have[name] < rules[name][2]]
    text = [*(['not for ' + ', '.join(without)] if without else []), *(['set, but too old to know it: ' + ', '.join(old)] if old else []), *(['pnpm: ask it, pnpm config get minimumReleaseAge'] if shutil.which('pnpm') else [])]
    if have or text: say(11, 'New packages wait before they are used', 'better' if without or old else 'look' if text else 'good', '; '.join(text) or 'yes')
    if shutil.which('tailscale'):
        locked, funnel = run('tailscale', 'lock', 'status').lower(), run('tailscale', 'funnel', 'status').lower()
        on, off = 'lock is enabled' in locked, 'lock is not enabled' in locked
        say(13, 'Tailscale: a second yes for new devices', 'good' if on else 'better' if off else 'unknown', 'on' if on else 'off' if off else 'not readable')
        public = 'funnel on' in funnel
        say(6, 'Tailscale: published to the internet', 'look' if public else 'good' if funnel.strip() else 'unknown', 'yes (Funnel)' if public else 'no' if funnel.strip() else 'not readable')

{'Linux': linux, 'Darwin': mac}.get(platform.system(), lambda: None)()
inside = '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
if os.name == 'nt' or os.path.exists(inside): windows('powershell' if os.name == 'nt' else inside)
everywhere()
rows.sort(key=lambda r: r['step'])
if '--json' in sys.argv: print(json.dumps(dict(computer=platform.node(), rows=rows), indent=1))
else:
    print(f'{platform.node()}: {sum(r["state"] == "hole" for r in rows)} holes, {sum(r["state"] in ("better", "look") for r in rows)} to look at, {sum(r["state"] == "unknown" for r in rows)} unknown. "step" is the step in WALK.md.\n')
    print('| Step | What | State | Now |\n|---|---|---|---|')
    for r in rows: print(f'| {r["step"]} | {r["what"]} | {"**hole**" if r["state"] == "hole" else r["state"]} | {r["now"].replace(chr(124), chr(92) + chr(124))} |')
