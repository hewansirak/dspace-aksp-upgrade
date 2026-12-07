"""Removes the records listed in one import map from AKSP. Nothing else is touched.
Usage: remove_samples.py            (the 125 sample records, saf/demo.map)
       remove_samples.py harvest-more  (the second harvest round)"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
env = dict(l.strip().split('=', 1) for l in open(H + '/.env', encoding='utf8') if '=' in l)
subprocess.run(['docker', 'compose', 'exec', '-T', 'dspace', '/dspace/bin/dspace', 'import', '-d', '-e', env['ADMIN_EMAIL'], '-m', f'/saf/{(sys.argv[1:] or ["demo"])[0]}.map'], cwd=H, check=True)
