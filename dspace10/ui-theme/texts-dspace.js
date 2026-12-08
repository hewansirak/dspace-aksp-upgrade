// DSpace's own texts that visitors see but DSpace 10.1 has not translated (they show in English).
// Drafts, like texts.js: for review by the AU translation service. patch.js merges this with texts.js.
const country = { fr: 'État membre', pt: 'Estado-Membro', es: 'Estado miembro', ar: 'الدولة العضو' };   // AU member states
const region = { fr: 'Région', pt: 'Região', es: 'Región', ar: 'المنطقة' };
const type = { fr: 'Type', pt: 'Tipo', es: 'Tipo', ar: 'النوع' };
const language = { fr: 'Langue', pt: 'Idioma', es: 'Idioma', ar: 'اللغة' };
const searchIn = { fr: 'Rechercher : ', pt: 'Pesquisar: ', es: 'Buscar: ', ar: 'بحث: ' };
const by = { fr: 'Par ', pt: 'Por ', es: 'Por ', ar: 'حسب ' };
const browseBy = { fr: 'Parcourir par ', pt: 'Navegar por ', es: 'Explorar por ', ar: 'تصفح حسب ' };

const lc = (s, l) => (l === 'ar' || Object.values(country).includes(s) ? s : s.toLowerCase());   // "État membre" keeps its capital

// Search filters and browse lists for member state (country field), region, type and language
const facets = (l) => {
  const t = {};
  for (const [key, word] of [['country', country], ['region', region], ['doctype', type], ['language', language]]) {
    t[`search.filters.filter.${key}.head`] = word[l];
    t[`search.filters.filter.${key}.placeholder`] = word[l];
    t[`search.filters.filter.${key}.label`] = searchIn[l] + lc(word[l], l);
    t[`search.filters.applied.f.${key}`] = word[l];
  }
  for (const [key, word] of [['country', country], ['doctype', type]]) {
    t[`browse.comcol.by.${key}`] = by[l] + lc(word[l], l);
    t[`menu.section.browse_global_by_${key}`] = by[l] + lc(word[l], l);
    t[`browse.metadata.${key}`] = word[l];
    t[`browse.metadata.${key}.breadcrumbs`] = browseBy[l] + lc(word[l], l);
  }
  return t;
};

const more = {
  fr: {
    'item.page.extended-file-section': 'Fichiers',
    'item.page.license.title': 'Droits et licences',
    'item.preview.organization.address.addressLocality': 'Ville',
    'item.preview.organization.alternateName': 'Autre nom',
    'browse.taxonomy.show_next_results': 'Afficher les résultats suivants',
    'browse.taxonomy.show_previous_results': 'Afficher les résultats précédents',
    'item.page.relationships.RELATION.Person.researchoutputs': 'Publications',
    'item.page.relationships.RELATION.Person.projects': 'Projets',
    'item.page.relationships.RELATION.OrgUnit.people': 'Personnes',
    'item.page.relationships.RELATION.OrgUnit.organizations': 'Organisations',
    'item.page.relationships.RELATION.OrgUnit.projects': 'Projets',
  },
  pt: {
    'item.page.extended-file-section': 'Ficheiros',
    'item.page.license.title': 'Direitos e licenças',
    'item.preview.organization.address.addressLocality': 'Cidade',
    'item.preview.organization.alternateName': 'Nome alternativo',
    'browse.taxonomy.show_next_results': 'Mostrar resultados seguintes',
    'browse.taxonomy.show_previous_results': 'Mostrar resultados anteriores',
    'item.preview.dc.rights': 'Direitos',
    'item.preview.dc.relation.ispartofseries': 'Faz parte da série',
    'item.preview.dc.relation.hasversion': 'Tem versão',
    'item.page.author': 'Autor',
    'item.page.article': 'Artigo',
    'item.page.publication': 'Publicações',
    'item.page.journals': 'Revistas',
    'footer.link.accessibility': 'Definições de acessibilidade',
    'info.accessibility-settings.title': 'Definições de acessibilidade',
    'info.accessibility-settings.breadcrumbs': 'Definições de acessibilidade',
    'info.accessibility-settings.submit': 'Guardar definições de acessibilidade',
    'info.accessibility-settings.reset': 'Repor definições de acessibilidade',
    'info.accessibility-settings.notificationTimeOut.label': 'Tempo até fechar notificações (em segundos)',
    'info.accessibility-settings.notificationTimeOut.hint': 'Tempo após o qual uma notificação desaparece.',
    'info.accessibility-settings.notificationTimeOut.invalid': 'O tempo tem de ser maior do que 0',
    'info.accessibility-settings.disableNotificationTimeOut.label': 'Fechar notificações automaticamente',
    'info.accessibility-settings.disableNotificationTimeOut.hint': 'Se ativado, as notificações fecham-se sozinhas após o tempo definido. Se desativado, ficam abertas até serem fechadas.',
    'info.accessibility-settings.liveRegionTimeOut.label': 'Tempo da região ARIA live (em segundos)',
    'info.accessibility-settings.liveRegionTimeOut.hint': 'Tempo após o qual uma mensagem da região ARIA live desaparece. Estas regiões não são visíveis, mas anunciam notificações aos leitores de ecrã.',
    'info.accessibility-settings.liveRegionTimeOut.invalid': 'O tempo tem de ser maior do que 0',
    'info.accessibility-settings.save-notification.cookie': 'Definições guardadas neste dispositivo.',
    'info.accessibility-settings.save-notification.metadata': 'Definições guardadas no seu perfil.',
    'info.accessibility-settings.failed-notification': 'Não foi possível guardar as definições de acessibilidade',
    'info.accessibility-settings.invalid-form-notification': 'Não guardado. O formulário tem valores inválidos.',
    'info.accessibility-settings.reset-notification': 'Definições repostas.',
    'info.accessibility-settings.reset-failed': 'Não foi possível repor. Inicie sessão ou aceite o cookie "Definições de acessibilidade".',
    'info.accessibility-settings.cookie-warning': 'De momento não é possível guardar as definições de acessibilidade. Inicie sessão para as guardar no seu perfil, ou aceite o cookie "Definições de acessibilidade" no menu "Definições de cookies", no fundo da página, e depois recarregue a página.',
    'cookies.consent.app.title.accessibility': 'Definições de acessibilidade',
    'cookies.consent.app.description.accessibility': 'Necessário para guardar as suas definições de acessibilidade neste dispositivo',
    'cookies.consent.app.title.correlation-id': 'ID de correlação',
    'cookies.consent.app.description.correlation-id': 'Permite-nos seguir a sua sessão nos registos do servidor, para apoio técnico',
  },
  es: {
    'item.page.extended-file-section': 'Archivos',
    'item.page.license.title': 'Derechos y licencias',
    'item.preview.organization.address.addressLocality': 'Ciudad',
    'item.preview.organization.alternateName': 'Nombre alternativo',
    'browse.taxonomy.show_next_results': 'Mostrar resultados siguientes',
    'browse.taxonomy.show_previous_results': 'Mostrar resultados anteriores',
    'item.preview.dc.rights': 'Derechos',
    'item.preview.dc.relation.ispartofseries': 'Forma parte de la serie',
    'item.preview.dc.relation.hasversion': 'Tiene versión',
    'item.page.authors': 'Autores',
    'item.page.article': 'Artículo',
    'item.page.articles': 'Artículos',
    'item.page.publication': 'Publicaciones',
    'item.page.publications': 'Publicaciones',
    'item.page.journal': 'Revista',
    'item.page.journals': 'Revistas',
    'error.default': 'Error',
    'footer.link.accessibility': 'Ajustes de accesibilidad',
    'info.accessibility-settings.title': 'Ajustes de accesibilidad',
    'info.accessibility-settings.breadcrumbs': 'Ajustes de accesibilidad',
    'info.accessibility-settings.submit': 'Guardar ajustes de accesibilidad',
    'info.accessibility-settings.reset': 'Restablecer ajustes de accesibilidad',
    'info.accessibility-settings.notificationTimeOut.label': 'Tiempo de cierre de notificaciones (en segundos)',
    'info.accessibility-settings.notificationTimeOut.hint': 'Tiempo tras el cual desaparece una notificación.',
    'info.accessibility-settings.notificationTimeOut.invalid': 'El tiempo debe ser mayor que 0',
    'info.accessibility-settings.disableNotificationTimeOut.label': 'Cerrar las notificaciones automáticamente',
    'info.accessibility-settings.disableNotificationTimeOut.hint': 'Si está activado, las notificaciones se cierran solas al pasar el tiempo. Si no, permanecen abiertas hasta que se cierren.',
    'info.accessibility-settings.liveRegionTimeOut.label': 'Tiempo de la región ARIA live (en segundos)',
    'info.accessibility-settings.liveRegionTimeOut.hint': 'Tiempo tras el cual desaparece un mensaje de la región ARIA live. Estas regiones no se ven en la página, pero anuncian las notificaciones a los lectores de pantalla.',
    'info.accessibility-settings.liveRegionTimeOut.invalid': 'El tiempo debe ser mayor que 0',
    'info.accessibility-settings.save-notification.cookie': 'Ajustes guardados en este dispositivo.',
    'info.accessibility-settings.save-notification.metadata': 'Ajustes guardados en su perfil.',
    'info.accessibility-settings.failed-notification': 'No se pudieron guardar los ajustes de accesibilidad',
    'info.accessibility-settings.invalid-form-notification': 'No guardado. El formulario tiene valores no válidos.',
    'info.accessibility-settings.reset-notification': 'Ajustes restablecidos.',
    'info.accessibility-settings.reset-failed': 'No se pudo restablecer. Inicie sesión o acepte la cookie "Ajustes de accesibilidad".',
    'info.accessibility-settings.cookie-warning': 'Ahora no es posible guardar los ajustes de accesibilidad. Inicie sesión para guardarlos en su perfil, o acepte la cookie "Ajustes de accesibilidad" en el menú "Ajustes de cookies", al pie de la página, y luego recargue la página.',
    'cookies.consent.app.title.accessibility': 'Ajustes de accesibilidad',
    'cookies.consent.app.description.accessibility': 'Necesaria para guardar sus ajustes de accesibilidad en este dispositivo',
    'cookies.consent.app.title.correlation-id': 'ID de correlación',
    'cookies.consent.app.description.correlation-id': 'Nos permite seguir su sesión en los registros del servidor, para soporte técnico',
  },
  ar: {
    'item.page.extended-file-section': 'الملفات',
    'item.page.license.title': 'الحقوق والتراخيص',
    'item.preview.organization.address.addressLocality': 'المدينة',
    'item.preview.organization.alternateName': 'اسم بديل',
    'browse.taxonomy.show_next_results': 'عرض النتائج التالية',
    'browse.taxonomy.show_previous_results': 'عرض النتائج السابقة',
    'cookies.consent.app.description.google-analytics': 'يتيح لنا جمع بيانات إحصائية',
    'item.page.relationships.RELATION.Person.researchoutputs': 'المنشورات',
    'item.page.relationships.RELATION.Person.projects': 'المشاريع',
    'item.page.relationships.RELATION.OrgUnit.people': 'الأشخاص',
    'item.page.relationships.RELATION.OrgUnit.organizations': 'المنظمات',
    'item.page.relationships.RELATION.OrgUnit.projects': 'المشاريع',
  },
};

module.exports = Object.fromEntries(['fr', 'pt', 'es', 'ar'].map((l) => [l, { ...facets(l), ...more[l] }]));
