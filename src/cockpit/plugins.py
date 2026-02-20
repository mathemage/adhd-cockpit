from dataclasses import dataclass

@dataclass
class ModulePlugin:
    id: str
    title: str
    icon: str
    nav_order: int
    url_name: str
    description: str = ""

_registry: list[ModulePlugin] = []

def register(plugin: ModulePlugin):
    _registry.append(plugin)
    _registry.sort(key=lambda p: p.nav_order)

def get_all() -> list[ModulePlugin]:
    return list(_registry)

register(ModulePlugin(id="estimation", title="Estimation Calibrator", icon="⏱️", nav_order=1, url_name="estimation:index"))
register(ModulePlugin(id="sleep", title="Sleep Phase Shifter", icon="🌙", nav_order=2, url_name="sleep:index"))
register(ModulePlugin(id="intentions", title="Intentions", icon="🎯", nav_order=3, url_name="intentions:index"))
register(ModulePlugin(id="storm", title="Storm Mode", icon="⛈️", nav_order=4, url_name="storm:index"))
register(ModulePlugin(id="runway", title="Runway", icon="📅", nav_order=5, url_name="runway:index"))
