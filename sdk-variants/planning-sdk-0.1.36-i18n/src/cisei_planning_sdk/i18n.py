"""Independent presentation localization for the Planning SDK."""

from types import MappingProxyType


DEFAULT_LANGUAGE = "en"

SUPPORTED_LANGUAGES = MappingProxyType({
    "pt": "Português",
    "en": "English",
    "es": "Español",
})


def normalize_language(language):
    if not isinstance(language, str):
        raise ValueError("Language must be a string")

    value = language.strip().lower()

    if value not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language!r}")

    return value


_CATALOG = {
    'panel.profile': ('Link profile', 'Perfil do enlace', 'Perfil del enlace'),
    'panel.cover': ('Land cover map', 'Mapa de cobertura do solo', 'Mapa de cobertura del suelo'),
    'panel.terrain': ('Terrain map', 'Mapa do terreno', 'Mapa del terreno'),
    'panel.surface': ('Surface map', 'Mapa da superfície', 'Mapa de superficie'),
    'panel.lulc': ('Land cover along the link', 'Cobertura do solo ao longo do enlace', 'Cobertura del suelo a lo largo del enlace'),
    'panel.dem_profiles': ('Terrain and surface profiles', 'Perfis do terreno e da superfície', 'Perfiles del terreno y de la superficie'),
    'panel.buildings': ('Building footprints', 'Projeções das edificações', 'Huellas de edificios'),
    'panel.building_heights': ('Building heights', 'Alturas das edificações', 'Alturas de edificios'),
    'panel.features': ('Link features', 'Características do enlace', 'Características del enlace'),
    'panel.endpoint': ('Endpoint:', 'Ponto:', 'Punto:'),
    'panel.endpoint_placeholder': ('Type a site ID', 'Digite o ID do site', 'Introduzca el ID del sitio'),
    'panel.select': ('Select:', 'Selecionar:', 'Seleccionar:'),
    'panel.links': ('Links:', 'Enlaces:', 'Enlaces:'),
    'panel.show_label': ('Show:', 'Exibir:', 'Mostrar:'),
    'panel.show': ('Show', 'Exibir', 'Mostrar'),
    'panel.empty': ('No links available for inspection.', 'Nenhum enlace disponível para inspeção.', 'No hay enlaces disponibles para inspección.'),
    'panel.select_link': ('Select a link or press Show to inspect it.', 'Selecione um enlace ou pressione Exibir para inspecioná-lo.', 'Seleccione un enlace o pulse Mostrar para inspeccionarlo.'),
    'panel.no_matches': ('No links match this endpoint. Select a listed ID; clear the field for all links.', 'Nenhum enlace corresponde a este ponto. Selecione um ID da lista ou limpe o campo para exibir todos os enlaces.', 'Ningún enlace corresponde a este punto. Seleccione un ID de la lista o vacíe el campo para mostrar todos los enlaces.'),
    'panel.count': ('{visible} of {total} links · incoming and outgoing', '{visible} de {total} enlaces · entrada e saída', '{visible} de {total} enlaces · entrada y salida'),
    'panel.loading': ('Loading selected link…', 'Carregando o enlace selecionado…', 'Cargando el enlace seleccionado…'),
    'panel.error': ('Could not show the link: ', 'Não foi possível exibir o enlace: ', 'No se pudo mostrar el enlace: '),
    'report.title': ('Planning evaluation', 'Avaliação do planejamento', 'Evaluación de la planificación'),
    'report.evaluation_report': ('Planning evaluation report', 'Relatório de avaliação do planejamento', 'Informe de evaluación de la planificación'),
    'report.metrics_report': ('Link metrics report', 'Relatório de métricas dos enlaces', 'Informe de métricas de los enlaces'),
    'report.metrics_title': ('Link metrics', 'Métricas dos enlaces', 'Métricas de los enlaces'),
    'report.targets': ('Targets', 'Alvos', 'Objetivos'),
    'report.anchors': ('Preset interfaces', 'Interfaces previamente conectadas', 'Interfaces previamente conectadas'),
    'report.selected_links': ('Selected links', 'Enlaces selecionados', 'Enlaces seleccionados'),
    'report.computed_links': ('Computed links', 'Enlaces calculados', 'Enlaces calculados'),
    'report.radio_links': ('Radio links', 'Enlaces radioelétricos', 'Radioenlaces'),
    'report.internal_links': ('Internal links', 'Enlaces internos', 'Enlaces internos'),
    'report.good': ('Good', 'Boa', 'Buena'),
    'report.poor': ('Poor', 'Baixa', 'Baja'),
    'report.unserved': ('Unserved', 'Não atendido', 'No atendido'),
    'report.connected': ('Connected', 'Conectado', 'Conectado'),
    'report.unknown': ('Unknown', 'Desconhecido', 'Desconocido'),
    'report.sections': ('Report sections', 'Seções do relatório', 'Secciones del informe'),
    'report.search': ('Search site, device or interface', 'Pesquisar site, dispositivo ou interface', 'Buscar sitio, dispositivo o interfaz'),
    'report.search_records': ('Search records', 'Pesquisar registros', 'Buscar registros'),
    'report.technology': ('Technology', 'Tecnologia', 'Tecnología'),
    'report.quality': ('Quality', 'Qualidade', 'Calidad'),
    'report.sort': ('Sort', 'Ordenar', 'Ordenar'),
    'report.sort_site': ('Sort by site', 'Ordenar por site', 'Ordenar por sitio'),
    'report.sort_desc': ('Highest rank / cost first', 'Maior rank / custo primeiro', 'Mayor rank / coste primero'),
    'report.sort_asc': ('Lowest rank / cost first', 'Menor rank / custo primeiro', 'Menor rank / coste primero'),
    'report.page_size': ('Page size', 'Registros por página', 'Registros por página'),
    'report.include_internal': ('Include internal links', 'Incluir enlaces internos', 'Incluir enlaces internos'),
    'report.clear_filters': ('Clear filters', 'Limpar filtros', 'Limpiar filtros'),
    'report.selected_record': ('Selected record', 'Registro selecionado', 'Registro seleccionado'),
    'report.select_record': ('Select a record to inspect its details.', 'Selecione um registro para consultar seus detalhes.', 'Seleccione un registro para consultar sus detalles.'),
    'report.footer_evaluation': ('All filtering runs locally. Preset interfaces are initial connectivity assumptions, not links validated by this run. Counts refer to interfaces, not distinct physical sites. No geographic extraction or planning is triggered here.', 'Todos os filtros são locais. Interfaces previamente conectadas representam condições iniciais de conectividade, não enlaces validados nesta execução. As contagens referem-se a interfaces, não a sites físicos distintos. Nenhuma extração geográfica ou planejamento é executado aqui.', 'Todos los filtros son locales. Las interfaces previamente conectadas representan condiciones iniciales de conectividad, no enlaces validados en esta ejecución. Los recuentos corresponden a interfaces, no a sitios físicos distintos. Aquí no se ejecuta extracción geográfica ni planificación.'),
    'report.footer_metrics': ('Saved metric records only. Search, technology filters, sorting, pagination and record selection are local. This view does not recompute metrics, solve the network or extract geographic features.', 'Somente métricas salvas. Pesquisa, filtros de tecnologia, ordenação, paginação e seleção são locais. Esta visualização não recalcula métricas, resolve a rede ou extrai características geográficas.', 'Solo métricas guardadas. La búsqueda, los filtros tecnológicos, la ordenación, la paginación y la selección son locales. Esta vista no recalcula métricas, resuelve la red ni extrae características geográficas.'),
    'report.saved_costs': ('Saved link costs · lower is preferred · no quality threshold is inferred', 'Custos salvos dos enlaces · menor é preferível · nenhum limiar de qualidade é inferido', 'Costes guardados de los enlaces · se prefiere el menor · no se infiere ningún umbral de calidad'),
    'report.no_threshold': ('Saved evaluation — no rank threshold supplied', 'Avaliação salva — nenhum limiar de rank informado', 'Evaluación guardada — sin umbral de rank'),
    'report.threshold': ('Rank threshold: {threshold} · applied to accumulated route cost', 'Limiar de rank: {threshold} · aplicado ao custo acumulado da rota', 'Umbral de rank: {threshold} · aplicado al coste acumulado de la ruta'),
    'report.all_technologies': ('All technologies', 'Todas as tecnologias', 'Todas las tecnologías'),
    'report.all_qualities': ('All qualities', 'Todas as qualidades', 'Todas las calidades'),
    'report.preset': ('Preset / fixed', 'Predefinido / fixo', 'Predefinido / fijo'),
    'report.internal_forwarding': ('Internal forwarding', 'Encaminhamento interno', 'Reenvío interno'),
    'report.radio_link': ('Radio link', 'Enlace radioelétrico', 'Radioenlace'),
    'report.unknown_site': ('Unknown site', 'Site desconhecido', 'Sitio desconocido'),
    'report.unknown_technology': ('Unknown technology', 'Tecnologia desconhecida', 'Tecnología desconocida'),
    'report.cost': ('Cost', 'Custo', 'Coste'),
    'report.rank': ('Rank', 'Rank', 'Rank'),
    'report.unavailable': ('unavailable', 'indisponível', 'no disponible'),
    'report.unreachable': ('unreachable', 'inalcançável', 'inalcanzable'),
    'report.dependents': ('Direct dependents', 'Dependentes diretos', 'Dependientes directos'),
    'report.parent': ('Parent', 'Nó pai', 'Nodo padre'),
    'report.no_route': ('no route', 'sem rota', 'sin ruta'),
    'report.no_route_detail': ('No route', 'Sem rota', 'Sin ruta'),
    'report.not_available': ('Not available', 'Indisponível', 'No disponible'),
    'report.not_assigned': ('Not assigned — preset interface', 'Não atribuído — interface previamente conectada', 'No asignado — interfaz previamente conectada'),
    'report.explain_targets': ('Interfaces requiring a planned route, across all technologies.', 'Interfaces que necessitam de uma rota planejada, considerando todas as tecnologias.', 'Interfaces que necesitan una ruta planificada, considerando todas las tecnologías.'),
    'report.explain_anchors': ('Interfaces supplied as already connected. Direct dependents counts selected cross-site child connections; it does not prove upstream radio quality.', 'Interfaces fornecidas como previamente conectadas. Dependentes diretos contabilizam conexões filhas entre sites; isso não comprova a qualidade radioelétrica a montante.', 'Interfaces proporcionadas como previamente conectadas. Los dependientes directos contabilizan conexiones hijas entre sitios; esto no demuestra la calidad radioeléctrica aguas arriba.'),
    'report.explain_metrics': ('Computed candidate-link costs, not selected solution links. Internal same-device forwarding links are hidden by default.', 'Custos calculados dos enlaces candidatos, não dos enlaces selecionados na solução. Enlaces internos do mesmo dispositivo ficam ocultos por padrão.', 'Costes calculados de enlaces candidatos, no de enlaces seleccionados en la solución. Los enlaces internos del mismo dispositivo se ocultan por defecto.'),
    'report.explain_links': ('Connections selected by the solver. Internal same-device forwarding links are hidden by default.', 'Conexões selecionadas pelo planejador. Enlaces internos do mesmo dispositivo ficam ocultos por padrão.', 'Conexiones seleccionadas por el planificador. Los enlaces internos del mismo dispositivo se ocultan por defecto.'),
    'report.count': ('{matching} matching / {total} total · showing {start}–{end}', '{matching} correspondentes / {total} no total · exibindo {start}–{end}', '{matching} coincidentes / {total} en total · mostrando {start}–{end}'),
    'report.page': ('Page {page} of {pages}', 'Página {page} de {pages}', 'Página {page} de {pages}'),
    'report.no_matches': ('No records match these filters.', 'Nenhum registro corresponde aos filtros.', 'Ningún registro coincide con los filtros.'),
    'report.no_records': ('No records in this section.', 'Nenhum registro nesta seção.', 'No hay registros en esta sección.'),
    'network.solution': ('Solution network', 'Rede planejada', 'Red planificada'),
    'network.search_endpoint': ('Search / select endpoint', 'Pesquisar / selecionar ponto', 'Buscar / seleccionar punto'),
    'network.endpoint': ('Endpoint', 'Ponto', 'Punto'),
    'network.all_endpoints': ('All endpoints', 'Todos os pontos', 'Todos los puntos'),
    'network.reset_zoom': ('Reset zoom', 'Restaurar zoom', 'Restablecer zoom'),
    'network.links': ('Links', 'Enlaces', 'Enlaces'),
    'network.sector_guides': ('Sector guides', 'Guias setoriais', 'Guías sectoriales'),
    'network.all_labels': ('All labels', 'Todos os rótulos', 'Todas las etiquetas'),
    'network.diagram': ('Network diagram', 'Diagrama da rede', 'Diagrama de red'),
    'network.selection_details': ('Selection details', 'Detalhes da seleção', 'Detalles de la selección'),
    'network.instructions': ('Select an endpoint or link. Wheel to zoom; drag to pan. Coincident sites share a marker with all IDs listed.', 'Selecione um ponto ou enlace. Use a roda do mouse para ampliar e arraste para deslocar. Sites coincidentes compartilham um marcador com todos os IDs.', 'Seleccione un punto o enlace. Use la rueda del ratón para ampliar y arrastre para desplazar. Los sitios coincidentes comparten un marcador con todos los ID.'),
    'network.select': ('Select an endpoint or link.', 'Selecione um ponto ou enlace.', 'Seleccione un punto o enlace.'),
    'network.footer_candidate': ('Blue: connected tower · Teal: client · Red: unserved · Orange: colocated sites. North is up. Projected coordinates; no geographic basemap. Sector guides show orientation, not predicted coverage.', 'Azul: torre conectada · Verde-azulado: cliente · Vermelho: não atendido · Laranja: sites coincidentes. Norte para cima. Coordenadas projetadas; sem mapa-base geográfico. Guias setoriais indicam orientação, não cobertura prevista.', 'Azul: torre conectada · Verde azulado: cliente · Rojo: no atendido · Naranja: sitios coincidentes. Norte arriba. Coordenadas proyectadas; sin mapa base geográfico. Las guías sectoriales indican orientación, no cobertura prevista.'),
    'network.footer_final': ('Blue: connected tower · Teal: served client · Magenta + ring: poor quality · Red: unserved · Orange outline: colocated sites. A site is highlighted if any evaluated interface is poor. North is up; projected coordinates; no basemap.', 'Azul: torre conectada · Verde-azulado: cliente atendido · Magenta com anel: baixa qualidade · Vermelho: não atendido · Contorno laranja: sites coincidentes. Um site é destacado se alguma interface avaliada apresentar baixa qualidade. Norte para cima; coordenadas projetadas; sem mapa-base.', 'Azul: torre conectada · Verde azulado: cliente atendido · Magenta con anillo: baja calidad · Rojo: no atendido · Contorno naranja: sitios coincidentes. Se destaca un sitio si alguna interfaz evaluada presenta baja calidad. Norte arriba; coordenadas proyectadas; sin mapa base.'),
    'network.counts': ('{sites} sites · {edges} interface links · {positions} distinct positions', '{sites} sites · {edges} enlaces entre interfaces · {positions} posições distintas', '{sites} sitios · {edges} enlaces entre interfaces · {positions} posiciones distintas'),
    'network.no_sectors': ('Sector metadata unavailable in this export.', 'Metadados setoriais indisponíveis nesta exportação.', 'Metadatos sectoriales no disponibles en esta exportación.'),
    'network.poor_count': ('{count} sites with poor-quality interfaces', '{count} sites com interfaces de baixa qualidade', '{count} sitios con interfaces de baja calidad'),
    'network.no_quality': ('No saved quality evaluation; export with rank_threshold to highlight poor quality.', 'Nenhuma avaliação de qualidade salva; exporte com rank_threshold para destacar a baixa qualidade.', 'No hay evaluación de calidad guardada; exporte con rank_threshold para destacar la baja calidad.'),
    'network.orientation_only': ('Orientation only; not coverage', 'Somente orientação; não representa cobertura', 'Solo orientación; no representa cobertura'),
    'network.poor_quality': ('poor quality', 'baixa qualidade', 'baja calidad'),
    "network.candidate": (
        "Candidate network",
        "Rede candidata",
        "Red candidata",
    ),
    "network.final": (
        "Planned network",
        "Rede planejada",
        "Red planificada",
    ),
    "network.connected": (
        "Connected site / tower",
        "Site conectado / torre",
        "Sitio conectado / torre",
    ),
    "network.client": (
        "Client / relay",
        "Cliente / repetidor",
        "Cliente / repetidor",
    ),
    "network.served": (
        "Served client / relay",
        "Cliente / repetidor atendido",
        "Cliente / repetidor atendido",
    ),
    "network.unserved": (
        "Unserved client / relay",
        "Cliente / repetidor não atendido",
        "Cliente / repetidor no atendido",
    ),
    "network.easting": (
        "Projected easting (m)",
        "Coordenada leste projetada (m)",
        "Coordenada este proyectada (m)",
    ),
    "network.northing": (
        "Projected northing (m)",
        "Coordenada norte projetada (m)",
        "Coordenada norte proyectada (m)",
    ),
    "network.interactive": (
        "Interactive network",
        "Rede interativa",
        "Red interactiva",
    ),
    "common.yes": ("Yes", "Sim", "Sí"),
    "common.no": ("No", "Não", "No"),
    "common.unavailable": (
        "Unavailable",
        "Indisponível",
        "No disponible",
    ),
    "common.previous": (
        "Previous",
        "Anterior",
        "Anterior",
    ),
    "common.next": (
        "Next",
        "Próximo",
        "Siguiente",
    ),
    "common.close": (
        "Close",
        "Fechar",
        "Cerrar",
    ),
    "common.reset": (
        "Reset",
        "Restaurar",
        "Restablecer",
    ),
    "common.search": (
        "Search",
        "Pesquisar",
        "Buscar",
    ),
}

_LANGUAGE_INDEX = MappingProxyType({
    "en": 0,
    "pt": 1,
    "es": 2,
})


class Translator:
    """Language state belongs to each presentation instance."""

    def __init__(self, language=DEFAULT_LANGUAGE):
        self.set_language(language)

    @property
    def language(self):
        return self._language

    def set_language(self, language):
        self._language = normalize_language(language)

    def text(self, key, /, **values):
        template = _CATALOG[key][
            _LANGUAGE_INDEX[self._language]
        ]

        return template.format(**values) if values else template

    __call__ = text

    def catalog(self):
        return {
            key: self(key)
            for key in _CATALOG
        }
