from __future__ import annotations

import ast
from pathlib import Path

import pytest
import yaml

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_FUNCTIONS_DIR = _BACKEND_ROOT / "sls" / "functions"

_LAYER_BY_MODULE_PREFIX = {
    "src.infra.gateways.payments.stripe_provider": "PaymentsLambdaLayer",
}


class _IgnoreUnknownTagsLoader(yaml.SafeLoader):
    pass


def _ignore_unknown_tag(loader, tag_suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_mapping(node)


_IgnoreUnknownTagsLoader.add_multi_constructor("!", _ignore_unknown_tag)


def _load_lambda_definitions() -> dict[str, dict]:
    definitions: dict[str, dict] = {}
    for path in sorted(_FUNCTIONS_DIR.glob("*.yml")):
        content = yaml.load(path.read_text(encoding="utf-8"), Loader=_IgnoreUnknownTagsLoader)
        for name, definition in (content or {}).items():
            if isinstance(definition, dict) and "handler" in definition:
                definitions[name] = definition
    return definitions


def _module_to_path(module: str) -> Path | None:
    base = _BACKEND_ROOT / Path(*module.split("."))
    for candidate in (base.with_suffix(".py"), base / "__init__.py"):
        if candidate.is_file():
            return candidate
    return None


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.add(node.module)
            modules.update(f"{node.module}.{alias.name}" for alias in node.names)
    return {m for m in modules if m.startswith(("src.", "shared."))}


def _reachable_modules(handler: str) -> set[str]:
    entry = handler.rsplit(".", 1)[0].replace("/", ".")
    seen: set[str] = set()
    pending = [entry]
    while pending:
        module = pending.pop()
        if module in seen:
            continue
        seen.add(module)
        path = _module_to_path(module)
        if path is None:
            continue
        pending.extend(_imported_modules(path) - seen)
    return seen


_DEFINITIONS = _load_lambda_definitions()


class TestLambdaLayerCoverage:
    def test_discovers_every_lambda_definition(self):
        assert "onboardingApi" in _DEFINITIONS
        assert len(_DEFINITIONS) > 20

    @pytest.mark.parametrize("name", sorted(_DEFINITIONS))
    def test_declares_layer_for_every_reachable_sdk(self, name):
        definition = _DEFINITIONS[name]
        declared = set(definition.get("layers") or [])
        reachable = _reachable_modules(definition["handler"])

        required = {
            layer
            for prefix, layer in _LAYER_BY_MODULE_PREFIX.items()
            if any(module.startswith(prefix) for module in reachable)
        }

        assert required <= declared, (
            f"{name} alcanca um SDK sem declarar a layer correspondente: "
            f"faltando {sorted(required - declared)}"
        )
