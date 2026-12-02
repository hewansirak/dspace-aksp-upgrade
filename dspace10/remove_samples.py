"""Removes the sample records listed in migration/saf/demo.map from AKSP. Nothing else is touched."""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
env = dict(l.strip().split('=', 1) for l in open(H + '/.env', encoding='utf8') if '=' in l)
subprocess.run(['docker', 'compose', 'exec', '-T', 'dspace', '/dspace/bin/dspace', 'import', '-d', '-e', env['ADMIN_EMAIL'], '-m', '/saf/demo.map'], cwd=H, check=True)
