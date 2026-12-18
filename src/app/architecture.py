"""Diagramme d'architecture généré à partir du code : `uv run architecture`.

Le script lit les modules de `src/app`, les range par couche d'après leur dossier,
relève les imports entre modules et écrit `docs/architecture.md` (diagramme Mermaid
et tableau des composants). Il signale aussi les dépendances interdites, par exemple
un module du domaine qui importe un framework.

Le test `tests/test_architecture.py` échoue si le diagramme n'est plus à jour :
le diagramme suit donc toujours le code.
"""

import ast
import sys
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = PROJECT_ROOT / "src" / "app"
OUTPUT = PROJECT_ROOT / "docs" / "architecture.md"

# Ordre d'affichage : de l'extérieur (entrées) vers le centre (domaine), puis les adaptateurs.
LAYERS = {
    "entrypoints": "Entrées (UI, API, scripts)",
    "assembly": "Assemblage",
    "use_cases": "Use cases",
    "ports": "Ports",
    "domain": "Domaine",
    "adapters": "Adaptateurs",
}

# Ce que chaque couche a le droit d'importer, en plus de la bibliothèque standard.
ALLOWED = {
    "domain": {"domain"},
    "ports": {"domain", "ports"},
    "use_cases": {"domain", "ports", "use_cases"},
}
THIRD_PARTY_ALLOWED = {"adapters", "entrypoints", "assembly"}
IGNORED = {"architecture"}  # ce script
# Utilisé presque partout : ses flèches cacheraient les autres.
HIDDEN_TARGETS = {"domain.exceptions"}


@dataclass
class Module:
    name: str  # ex. "application.use_cases.run_agent"
    layer: str
    components: list[str] = field(default_factory=list)
    app_imports: set[str] = field(default_factory=set)
    external_imports: set[str] = field(default_factory=set)
    methods: dict[str, set[str]] = field(default_factory=dict)  # classe → méthodes publiques
    protocols: set[str] = field(default_factory=set)  # classes qui héritent de Protocol


def layer_of(name: str) -> str:
    """La couche se lit dans le chemin du module."""
    parts = name.split(".")
    if parts[0] == "domain":
        return "domain"
    if parts[:2] == ["application", "ports"]:
        return "ports"
    if parts[0] == "application":
        return "use_cases"
    if parts[0] == "adapters":
        return "adapters"
    if parts[0] in {"bootstrap", "config"}:
        return "assembly"
    return "entrypoints"  # entrypoints/ et scripts à la racine (démos, mesures)


def read_module(path: Path, package_dir: Path) -> Module | None:
    relative = path.relative_to(package_dir).with_suffix("")
    if relative.name == "__init__" or relative.as_posix() in IGNORED:
        return None
    name = ".".join(relative.parts)
    tree = ast.parse(path.read_text(encoding="utf-8"))
    module = Module(name, layer_of(name))
    for node in tree.body:
        if isinstance(node, ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) and not node.name.startswith("_"):
            module.components.append(node.name)
        if isinstance(node, ast.ClassDef):
            module.methods[node.name] = {
                item.name for item in node.body
                if isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef) and not item.name.startswith("_")
            }
            if any(getattr(base, "id", getattr(base, "attr", "")) == "Protocol" for base in node.bases):
                module.protocols.add(node.name)
    # Imports à tous les niveaux : le bootstrap importe souvent dans ses fonctions.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            targets = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            targets = [node.module]
        else:
            continue
        for target in targets:
            if target.startswith("app."):
                module.app_imports.add(target.removeprefix("app."))
            elif target == "app":
                continue  # `from app import x` : rien à relier
            else:
                module.external_imports.add(target.split(".")[0])
    return module


def scan(package_dir: Path = PACKAGE_DIR) -> list[Module]:
    modules = [read_module(path, package_dir) for path in sorted(package_dir.rglob("*.py"))]
    return [module for module in modules if module is not None]


def resolve(target: str, names: set[str]) -> str | None:
    """`app.domain.agent` → module connu ; `from app.domain import x` → None (paquet)."""
    while target:
        if target in names:
            return target
        target = target.rpartition(".")[0]
    return None


def violations(modules: list[Module]) -> list[str]:
    names = {module.name for module in modules}
    by_name = {module.name: module for module in modules}
    problems = []
    for module in modules:
        if module.layer not in THIRD_PARTY_ALLOWED:
            for external in sorted(module.external_imports - set(sys.stdlib_module_names) - {"__future__"}):
                problems.append(f"`{module.name}` ({LAYERS[module.layer]}) importe `{external}`.")
        allowed = ALLOWED.get(module.layer)
        for target in sorted(module.app_imports):
            found = resolve(target, names)
            layer = by_name[found].layer if found else layer_of(target)
            if allowed is not None and layer not in allowed:
                problems.append(f"`{module.name}` ({LAYERS[module.layer]}) dépend de `{target}` ({LAYERS[layer]}).")
            if module.layer == "adapters" and layer == "entrypoints":
                problems.append(f"`{module.name}` (Adaptateurs) dépend d'une entrée : `{target}`.")
    return problems


def realizations(modules: list[Module]) -> set[tuple[str, str]]:
    """Un adaptateur « réalise » un port s'il définit toutes ses méthodes (un Protocol ne s'importe pas)."""
    ports = [(m.name, m.methods[c]) for m in modules if m.layer == "ports" for c in m.protocols if m.methods[c]]
    found = set()
    for module in (m for m in modules if m.layer == "adapters"):
        for methods in module.methods.values():
            found.update((module.name, port) for port, required in ports if required <= methods)
    return found


def node_id(name: str) -> str:
    return "m_" + name.replace(".", "_")


def label(module: Module) -> str:
    short = module.name.split(".")[-1]
    shown = module.components[:3] + (["…"] if len(module.components) > 3 else [])
    return f"{short}" + (f"<br/>{', '.join(shown)}" if shown else "")


CORE = ("use_cases", "ports", "domain", "adapters")


def overview(modules: list[Module]) -> list[str]:
    """Vue d'ensemble : une boîte par couche, une flèche par couple de couches (nombre d'imports)."""
    names = {module.name for module in modules}
    layer = {module.name: module.layer for module in modules}
    counts: dict[tuple[str, str], int] = {}
    for module in modules:
        for found in {resolve(target, names) for target in module.app_imports} - {None, module.name}:
            if layer[found] != module.layer:
                key = (module.layer, layer[found])
                counts[key] = counts.get(key, 0) + 1
    lines = ["```mermaid", "flowchart LR"]
    for key, title in LAYERS.items():
        size = sum(module.layer == key for module in modules)
        if size:
            lines.append(f'  {key}["{title}<br/>{size} module{"s" if size > 1 else ""}"]')
    lines.extend(f"  {source} -->|{count}| {target}" for (source, target), count in sorted(counts.items()))
    realized = realizations(modules)
    if realized:
        lines.append(f"  adapters -.->|réalisent {len(realized)}| ports")
    return lines + ["```"]


def detail(modules: list[Module]) -> list[str]:
    """Le cœur de l'hexagone, module par module."""
    core = [module for module in modules if module.layer in CORE]
    names = {module.name for module in core}
    layer = {module.name: module.layer for module in core}
    lines = ["```mermaid", "flowchart LR"]
    for key in CORE:
        members = [module for module in core if module.layer == key]
        if members:
            lines.append(f'  subgraph {key}["{LAYERS[key]}"]')
            lines.extend(f'    {node_id(module.name)}["{label(module)}"]' for module in members)
            lines.append("  end")
    edges = set()
    for module in core:
        for found in {resolve(target, names) for target in module.app_imports} - {None, module.name}:
            if found in HIDDEN_TARGETS or (module.layer == "adapters" and layer[found] == "domain"):
                continue
            edges.add((module.name, found))
    lines.extend(f"  {node_id(source)} --> {node_id(target)}" for source, target in sorted(edges))
    lines.extend(f"  {node_id(a)} -.-> {node_id(p)}" for a, p in sorted(realizations(modules)))
    return lines + ["```"]


def render(modules: list[Module]) -> str:
    lines = [
        "# Architecture du code",
        "",
        "> Fichier généré par `uv run architecture` à partir de `src/app`. Ne pas le modifier à la main :",
        "> modifier le code, puis relancer la commande. `uv run pytest` échoue s'il n'est plus à jour.",
        "",
        "## Vue d'ensemble",
        "",
        "Une boîte par couche ; le nombre sur une flèche A → B compte les imports d'un module de A vers un module de B.",
        "Les dépendances vont vers le centre : le domaine n'importe rien.",
        "",
        *overview(modules),
        "",
        "## Le cœur de l'hexagone",
        "",
        "Une boîte par module, avec ses composants publics. Flèche pleine : « importe ». Flèche pointillée : l'adaptateur",
        "« réalise » le port dont il définit toutes les méthodes. Pour rester lisible, ne sont pas",
        "dessinés : les entrées et le bootstrap (vue d'ensemble), les imports des adaptateurs vers le domaine",
        "et ceux vers `domain.exceptions`.",
        "",
        *detail(modules),
        "",
        "## Composants par couche",
        "",
        "| Couche | Module | Composants publics |",
        "|---|---|---|",
    ]
    for key, title in LAYERS.items():
        for module in (m for m in modules if m.layer == key):
            components = ", ".join(f"`{c}`" for c in module.components) or "—"
            lines.append(f"| {title} | `{module.name}` | {components} |")
    problems = violations(modules)
    lines += ["", "## Dépendances interdites", ""]
    lines += [f"- ⚠️ {problem}" for problem in problems] or ["Aucune : le domaine et l'application ne dépendent d'aucune technologie."]
    return "\n".join(lines) + "\n"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    modules = scan()
    OUTPUT.write_text(render(modules), encoding="utf-8")
    problems = violations(modules)
    print(f"Diagramme écrit : {OUTPUT.relative_to(PROJECT_ROOT)}")
    for problem in problems:
        print(f"⚠️  {problem}")


if __name__ == "__main__":
    main()
