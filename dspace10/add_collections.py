"""Adds the collections for new harvest sources. Safe to run again: a collection that exists is left alone.
Afterwards run setup_roles.py so the new collections get the approval step too."""
import json, urllib.request as u
from setup_roles import Api

NEW = {  # parent community handle: collections
    'aksp/28': [('African Continental Free Trade Area (AfCFTA) Secretariat',
                 'Agreement, protocols, regulations, studies, country reports and statements of the AfCFTA Secretariat, Accra.'),
                ('Pan-African Parliament (PAP)',
                 'Resolutions, recommendations, communiqués, reports and publications of the Pan-African Parliament, Midrand.')],
    'aksp/47': [('University of Cape Town', 'Research from the University of Cape Town, linked from its OpenUCT repository.'),
                ('African Economic Research Consortium (AERC)', 'Research papers of the African Economic Research Consortium, Nairobi.')],
}

if __name__ == '__main__':
    api = Api()
    for h, cols in NEW.items():
        c = json.load(u.urlopen('http://127.0.0.1:8080/server/api/pid/find?id=hdl:' + h))
        have = {x['name']: x['handle'] for x in api('GET', f"/core/communities/{c['id']}/collections?size=100")['_embedded']['collections']}
        for name, about in cols:
            if name in have: print('exists', have[name], name); continue
            x = api('POST', f"/core/collections?parent={c['id']}", {'name': name, 'metadata': {
                'dc.title': [{'value': name}], 'dc.description.abstract': [{'value': about}]}})
            print('added', x['handle'], name)
