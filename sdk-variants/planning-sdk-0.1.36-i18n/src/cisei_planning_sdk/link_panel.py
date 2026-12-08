"""Notebook controls for inspecting an explicit list of planning links."""
from html import escape

from .link_browser import LinkBrowser
from .i18n import Translator


class LinkInspectionPanel:
    """A caller-owned features session with a link selector and one output area.

    Every inspection prepares the selected link again, because other notebook
    cells or panels may have changed the shared features session.
    """

    VIEWS = (
        ("Link profile", "profile"),
        ("Land cover map", "cover"),
        ("Terrain map", "terrain"),
        ("Surface map", "surface"),
        ("Land cover along the link", "lulc"),
        ("Terrain and surface profiles", "dem_profiles"),
        ("Building footprints", "buildings"),
        ("Building heights", "building_heights"),
        ("Link features", "features"),
    )

    def __init__(self, scenario, geo, edges, *, language="en"):
        import ipywidgets as widgets

        # Use the underlying client to keep intermediate responses out of cells.
        self.browser = LinkBrowser(scenario, getattr(geo, "client", geo), edges)
        self._busy = False
        self._changing = False
        self.translator = Translator(language)
        self._status_key = None
        self._status_suffix = ''
        self._endpoints_by_edge = [self._endpoints(edge) for edge in self.browser.edges]
        endpoint_ids = sorted({node for pair in self._endpoints_by_edge for node in pair})
        initial_endpoint = self._endpoints_by_edge[0][0] if self.browser.edges else ""
        self.endpoint = widgets.Text(
            value=initial_endpoint, description=self.translator("panel.endpoint"),
            placeholder=self.translator("panel.endpoint_placeholder"), continuous_update=False,
            layout=widgets.Layout(width="320px", max_width="100%"),
        )
        self.endpoint_list = widgets.Dropdown(
            options=[(self.translator("network.all_endpoints"), "")] + [(node, node) for node in endpoint_ids],
            value=initial_endpoint, description=self.translator("panel.select"),
            layout=widgets.Layout(width="320px", max_width="100%"),
        )
        self._visible_indices = [i for i, pair in enumerate(self._endpoints_by_edge)
                                 if self.endpoint.value in pair]
        self.count = widgets.HTML()
        self.links = widgets.Select(
            options=[(self._label(i, self.browser.edges[i]), i) for i in self._visible_indices],
            rows=min(6, max(3, len(self.browser.edges))),
            description=self.translator("panel.links"), layout=widgets.Layout(width="760px", max_width="100%"),
        )
        self.view = widgets.Dropdown(options=self._view_options(), description=self.translator("panel.show_label"))
        self.previous = widgets.Button(description=self.translator("common.previous"), icon="arrow-left")
        self.next = widgets.Button(description=self.translator("common.next"), icon="arrow-right")
        self.refresh = widgets.Button(description=self.translator("panel.show"), icon="refresh")
        self.status = widgets.HTML()
        self.output = widgets.Output()
        self.widget = widgets.VBox([
            widgets.HBox([self.endpoint, self.endpoint_list],
                         layout=widgets.Layout(flex_flow="row wrap")),
            self.count, self.links, widgets.HBox([self.previous, self.next]),
            widgets.HBox([self.view, self.refresh]), self.status, self.output,
        ])
        self.endpoint.observe(self._endpoint_changed, names="value")
        self.endpoint_list.observe(self._endpoint_list_changed, names="value")
        self.links.observe(self._selection_changed, names="value")
        self.view.observe(self._selection_changed, names="value")
        self.previous.on_click(lambda _: self._move(-1))
        self.next.on_click(lambda _: self._move(1))
        self.refresh.on_click(lambda _: self._render())
        self._update_controls()
        if self.browser.edges:
            self._render()
        else:
            self._set_status("panel.empty")

    @property
    def language(self):
        return self.translator.language

    def _view_options(self):
        return [
            (self.translator("panel." + value), value)
            for _, value in self.VIEWS
        ]

    def _set_status(self, key, suffix=""):
        self._status_key = key
        self._status_suffix = suffix
        self._refresh_status()

    def _refresh_status(self):
        prefix = (
            self.translator(self._status_key)
            if self._status_key is not None
            else ""
        )
        self.status.value = escape(prefix + self._status_suffix)

    def set_language(self, language):
        """Refresh presentation without preparing or inspecting links."""
        self.translator.set_language(language)

        previous_changing = self._changing
        self._changing = True

        try:
            endpoint_value = self.endpoint_list.value
            view_value = self.view.value

            self.endpoint.description = self.translator("panel.endpoint")
            self.endpoint.placeholder = self.translator("panel.endpoint_placeholder")
            self.endpoint_list.description = self.translator("panel.select")

            self.endpoint_list.options = [
                (
                    self.translator("network.all_endpoints")
                    if value == "" else label,
                    value,
                )
                for label, value in self.endpoint_list.options
            ]

            self.endpoint_list.value = endpoint_value

            self.links.description = self.translator("panel.links")

            self.view.description = self.translator("panel.show_label")
            self.view.options = self._view_options()
            self.view.value = view_value

            self.previous.description = self.translator("common.previous")
            self.next.description = self.translator("common.next")
            self.refresh.description = self.translator("panel.show")

            self._refresh_status()
            self._update_controls()

        finally:
            self._changing = previous_changing

    @staticmethod
    def _endpoints(edge):
        return tuple(str(edge.get(f"{side}_site") or edge.get(f"{side}_site_id")
                         or edge[side].split(":")[0]) for side in ("src", "dst"))

    def _endpoint_list_changed(self, change):
        if not self._changing and not self._busy:
            self.endpoint.value = change["new"]

    def _endpoint_changed(self, change):
        if self._changing or self._busy:
            return
        endpoint = self.endpoint.value.strip()
        self._changing = True
        try:
            available = {value for _, value in self.endpoint_list.options}
            self.endpoint_list.value = endpoint if endpoint in available else None
        finally:
            self._changing = False
        self._visible_indices = [i for i, pair in enumerate(self._endpoints_by_edge)
                                 if not endpoint or endpoint in pair]
        self._changing = True
        try:
            previous = self.links.value
            self.links.options = [(self._label(i, self.browser.edges[i]), i)
                                  for i in self._visible_indices]
            self.links.value = (previous if previous in self._visible_indices else
                                self._visible_indices[0] if self._visible_indices else None)
        finally:
            self._changing = False
        self.output.clear_output()
        self._set_status(
            "panel.select_link" if self._visible_indices
            else "panel.no_matches"
        )
        self._update_controls()

    @staticmethod
    def _label(index, edge):
        src = edge.get("src_site") or edge.get("src_site_id") or edge["src"].split(":")[0]
        dst = edge.get("dst_site") or edge.get("dst_site_id") or edge["dst"].split(":")[0]
        return f"{index + 1}. {src} → {dst}  ({edge['src']} → {edge['dst']})"

    @property
    def current(self):
        """The successfully prepared link, or None before a successful selection."""
        return self.browser.current

    def show(self):
        from IPython.display import display
        display(self.widget)

    def _update_controls(self):
        empty = not self._visible_indices
        index = self.links.value
        position = self._visible_indices.index(index) if index in self._visible_indices else -1
        self.endpoint.disabled = self.endpoint_list.disabled = self._busy or not self.browser.edges
        self.count.value = self.translator(
            "panel.count",
            visible=len(self._visible_indices),
            total=len(self.browser.edges),
        )
        self.links.disabled = self.view.disabled = self.refresh.disabled = self._busy or empty
        self.previous.disabled = self._busy or empty or position <= 0
        self.next.disabled = self._busy or empty or position < 0 or position >= len(self._visible_indices) - 1

    def _selection_changed(self, change):
        if not self._changing and not self._busy:
            self._render()

    def _move(self, step):
        if self._busy or self.links.value is None:
            return
        position = self._visible_indices.index(self.links.value) + step
        if 0 <= position < len(self._visible_indices):
            self.links.value = self._visible_indices[position]

    def _inspect(self):
        geo = self.browser.geo
        view = self.view.value
        if view in {"cover", "terrain", "surface"}:
            return geo.link_area({"cover": "COVER", "terrain": "DTM", "surface": "DSM"}[view])
        if view in {"buildings", "building_heights"}:
            geo.bldg_prepare()
            return geo.bldg_fresnel() if view == "buildings" else geo.bldg_profile()
        return getattr(geo, {
            "profile": "link_profile", "lulc": "lulc_fresnel",
            "dem_profiles": "dem_profiles", "features": "link_features",
        }[view])()

    def _render(self):
        from IPython.display import JSON, display

        if self._busy or self.links.value is None:
            return
        self._busy = True
        self._update_controls()
        self._set_status("panel.loading")
        try:
            self.output.clear_output(wait=True)
            # Keep service errors outside Output's context: in a running kernel
            # Output can capture and suppress exceptions before our handler.
            self.browser.select(self.links.value)
            result = self._inspect()
            payload = getattr(result, "payload", result)
            with self.output:
                if payload is not None:
                    display(JSON(payload) if isinstance(payload, (dict, list)) else payload)
            self._set_status(None, self._label(self.browser.index, self.current))
        except Exception as exc:
            # Failed preparation keeps the previous position. A failed view
            # keeps the newly prepared link and can be retried with Show.
            self._changing = True
            self.links.value = self.browser.index if self.browser.index in self._visible_indices else None
            self._changing = False
            self.output.clear_output()
            self._set_status("panel.error", str(exc))
        finally:
            self._busy = False
            self._update_controls()
