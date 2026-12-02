"""The fixed AKSP lists. Subjects are in D:/AKSP/metadata-test/subject-list.csv."""
REGIONS = ['Continental', 'Northern Africa', 'Western Africa', 'Central Africa', 'Eastern Africa', 'Southern Africa']
_R = {
    'Northern Africa': 'Algeria Egypt Libya Mauritania Morocco Tunisia Western_Sahara',
    'Western Africa': "Benin Burkina_Faso Cabo_Verde Côte_d'Ivoire Gambia Ghana Guinea Guinea-Bissau Liberia Mali Niger Nigeria Senegal Sierra_Leone Togo",
    'Central Africa': 'Burundi Cameroon Central_African_Republic Chad Congo DR_Congo Equatorial_Guinea Gabon Sao_Tome_and_Principe',
    'Eastern Africa': 'Comoros Djibouti Eritrea Ethiopia Kenya Madagascar Mauritius Rwanda Seychelles Somalia South_Sudan Sudan Tanzania Uganda',
    'Southern Africa': 'Angola Botswana Eswatini Lesotho Malawi Mozambique Namibia South_Africa Zambia Zimbabwe',
}
COUNTRY = {c.replace('_', ' '): r for r, s in _R.items() for c in s.split()}
LANGS = {'en': 'English', 'fr': 'French', 'ar': 'Arabic', 'pt': 'Portuguese', 'es': 'Spanish', 'sw': 'Swahili',
         'am': 'Amharic', 'de': 'German', 'it': 'Italian', 'nl': 'Dutch', 'sv': 'Swedish', 'da': 'Danish',
         'no': 'Norwegian', 'zh': 'Chinese', 'ru': 'Russian', 'mul': 'Multiple languages', 'other': 'Other'}
TYPES = ['Agreement or treaty', 'Annual report', 'Article', 'Audio or video', 'Book', 'Book chapter', 'Briefing note',
         'Communiqué', 'Concept note', 'Conference document', 'Dataset', 'Decision', 'Declaration', 'Image or map',
         'Journal or magazine', 'Newsletter or bulletin', 'Policy or strategy', 'Presentation',
         'Press release or statement', 'Programme of work', 'Recommendation', 'Report', 'Resolution',
         'Rules and procedures', 'Speech or statement', 'Thesis', 'Working paper', 'Other']
