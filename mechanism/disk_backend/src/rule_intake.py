"""Check and store added reaction rules on the existing local-rule template.

The prose and the limits live in docs/rule-standard.md. This module does not
define a second reaction engine: a stored rule is the same SMARTS template
``user_rule_specs.generate`` already applies.
"""
import json
import os
import re
import time
from collections import Counter, deque
from pathlib import Path

from rdkit import Chem

_FENCE = re.compile(r"```standard\s*\n(.*?)\n```", re.DOTALL)
_USER_LABEL = "user-asserted, not literature-verified"
DISABLED_RULE_MESSAGE = "The user turned that rule off."


def standard_path():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "docs" / "rule-standard.md",
        here.parents[2] / "docs" / "rule-standard.md",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return candidates[0]


def standard_document():
    path = standard_path()
    if not path.is_file():
        raise ValueError(f"Rule standard not found at {path}")
    return path.read_text(encoding="utf-8")


def standard_limits():
    match = _FENCE.search(standard_document())
    if not match:
        raise ValueError("Rule standard is missing its standard block")
    data = json.loads(match.group(1))
    if data.get("provenance_label_user") != _USER_LABEL:
        raise ValueError("Rule standard user label does not match the required phrase")
    if int(data.get("max_transition_ring", 0)) != 7:
        raise ValueError("Rule standard must reject rings of 8 or more")
    return data


def standard_prompt():
    """Prose the model reads. The fenced limits stay with the checker."""
    return _FENCE.sub("", standard_document()).strip()


def rules_file(path=None):
    if path is not None:
        return Path(path)
    override = os.environ.get("POLYMER_UI_DATA")
    if override:
        return Path(override) / "added_rules.json"
    root = Path(__file__).resolve().parents[3]
    import sys
    kernel = root / "mechanism"
    if str(kernel) not in sys.path:
        sys.path.insert(0, str(kernel))
    from data_home import default_data_dir
    return default_data_dir(root) / "added_rules.json"


def load_records(path=None):
    file = rules_file(path)
    if not file.is_file():
        return []
    raw = json.loads(file.read_text(encoding="utf-8"))
    rows = raw.get("rules", raw) if isinstance(raw, dict) else raw
    if not isinstance(rows, list):
        raise ValueError("Added rules file must contain a list")
    return rows


def write_records(rows, path=None):
    file = rules_file(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({"rules": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return rows


def _bare_smiles(value):
    if not isinstance(value, str) or not value.strip():
        return None
    mol = Chem.MolFromSmiles(value)
    if mol is None:
        return None
    copy = Chem.Mol(mol)
    for atom in copy.GetAtoms():
        atom.SetAtomMapNum(0)
    Chem.RemoveStereochemistry(copy)
    return Chem.MolToSmiles(Chem.RemoveHs(copy))


def _citations(value):
    if value in (None, ""):
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        raise ValueError("Citations must be a list of DOIs or full references")
    found = []
    for item in value:
        if isinstance(item, str) and item.strip():
            found.append({"citation": " ".join(item.split())})
        elif isinstance(item, dict):
            text = item.get("citation") or item.get("doi") or ""
            if isinstance(text, str) and text.strip():
                row = {"citation": " ".join(text.split())}
                doi = item.get("doi")
                if isinstance(doi, str) and doi.strip():
                    row["doi"] = doi.strip()
                found.append(row)
    return found


def _as_int(value, label):
    if type(value) is not int:
        raise ValueError(f"{label} must be an integer")
    return value


def normalize_proposal(payload):
    """Turn a tool or API body into one template plus its test."""
    if not isinstance(payload, dict):
        raise ValueError("A rule proposal must be an object")
    limits = standard_limits()
    template = payload.get("template") if isinstance(payload.get("template"), dict) else payload
    identifier = payload.get("id") or template.get("id")
    if not isinstance(identifier, str) or not re.fullmatch(limits["id_pattern"], identifier):
        raise ValueError("The rule id must look like user.short_name")
    description = payload.get("description") or template.get("description") or ""
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Write a short plain-English description of the step")
    description = " ".join(description.split())
    condition = template.get("condition")
    if condition not in limits["conditions"] and condition != "ionic":
        raise ValueError("condition must be thermal")
    patterns = template.get("reactant_smarts")
    if not isinstance(patterns, list) or not limits["reactant_pattern_min"] <= len(patterns) <= limits["reactant_pattern_max"]:
        raise ValueError("Give one or two reactant SMARTS patterns")
    name = template.get("name") or description[:80]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Give the template a name")
    bond_edits = template.get("bond_edits") or []
    atom_edits = template.get("atom_edits") or []
    if not isinstance(bond_edits, list) or not isinstance(atom_edits, list):
        raise ValueError("Bond edits and atom edits must be lists")
    test = payload.get("test") if isinstance(payload.get("test"), dict) else {}
    reactants = payload.get("test_reactants") or test.get("reactants")
    products = payload.get("expected_products") or test.get("products")
    if reactants is None or products is None:
        for case in template.get("tests") or []:
            if isinstance(case, dict) and case.get("reactants") and case.get("products"):
                reactants, products = case["reactants"], case["products"]
                break
    if not isinstance(reactants, list) or not reactants or not all(isinstance(item, str) for item in reactants):
        raise ValueError("Give a small test reactant as SMILES")
    if not isinstance(products, list) or not products or not all(isinstance(item, str) for item in products):
        raise ValueError("Give the expected product SMILES")
    cleaned_bonds = []
    for edit in bond_edits:
        if not isinstance(edit, dict):
            raise ValueError("A bond edit must say which labels change and the bond orders before and after")
        labels = edit.get("labels")
        if not isinstance(labels, list) or len(labels) != 2:
            raise ValueError("Each bond edit needs two atom labels")
        before, after = _as_int(edit.get("before"), "bond before"), _as_int(edit.get("after"), "bond after")
        if before not in limits["bond_orders"] or after not in limits["bond_orders"]:
            raise ValueError("Bond orders must be 0, 1, 2, or 3")
        cleaned_bonds.append({"labels": [int(labels[0]), int(labels[1])], "before": before, "after": after})
    cleaned_atoms = []
    for edit in atom_edits:
        if not isinstance(edit, dict):
            raise ValueError("An atom edit must name a label, charge or radicals, and the before and after values")
        field = edit.get("field")
        if field not in limits["atom_fields"]:
            raise ValueError("An atom edit field must be charge or radicals")
        cleaned_atoms.append({
            "label": _as_int(edit.get("label"), "atom label"),
            "field": field,
            "before": _as_int(edit.get("before"), "atom before"),
            "after": _as_int(edit.get("after"), "atom after"),
        })
    if not cleaned_bonds and not cleaned_atoms:
        raise ValueError("A rule has to change a bond or an atom")
    oxygen_edits = template.get("oxygen_edits") or []
    if not isinstance(oxygen_edits, list):
        raise ValueError("Oxygen edits must be a list")
    cleaned_oxygen = []
    for edit in oxygen_edits:
        if not isinstance(edit, dict):
            raise ValueError("An oxygen edit must name a label and the O2 term before, after, or both")
        before, after = edit.get("before"), edit.get("after")
        if (before is not None and before not in limits["oxygen_terms"]) or (after is not None and after not in limits["oxygen_terms"]):
            raise ValueError("An O2 term must be one of " + ", ".join(limits["oxygen_terms"]))
        if before is None and after is None:
            raise ValueError("An oxygen edit needs the O2 term before, after, or both")
        cleaned_oxygen.append({"label": _as_int(edit.get("label"), "oxygen label"), "before": before, "after": after})
    if cleaned_oxygen:
        queries = [Chem.MolFromSmarts(text) if isinstance(text, str) else None for text in patterns]
        oxygen = {atom.GetAtomMapNum() for query in queries if query is not None
                  for atom in query.GetAtoms() if atom.GetAtomicNum() == 8}
        if any(edit["label"] not in oxygen for edit in cleaned_oxygen):
            raise ValueError("An oxygen edit must name an oxygen atom of the template")
    citations = _citations(payload.get("citations", template.get("citations", template.get("references"))))
    template_out = {
        "name": " ".join(name.split()),
        "condition": condition,
        "reactant_smarts": patterns,
        "bond_edits": cleaned_bonds,
        "atom_edits": cleaned_atoms,
    }
    if cleaned_oxygen:
        template_out["oxygen_edits"] = cleaned_oxygen
    return {
        "id": identifier,
        "description": description,
        "template": template_out,
        "citations": citations,
        "test_reactants": reactants,
        "expected_products": products,
    }


def _pattern_graph(patterns, bond_edits):
    """Mapped reactant graph plus any bond the template forms."""
    limits = standard_limits()
    queries = []
    labels = []
    for text in patterns:
        if not isinstance(text, str) or any(marker in text for marker in limits["forbidden_smarts_markers"]):
            raise ValueError("A pattern must be one connected piece, with no dummy atom and no polymer port")
        query = Chem.MolFromSmarts(text)
        if query is None or len(Chem.GetMolFrags(query)) != 1:
            raise ValueError("The reactant SMARTS did not parse as one connected piece")
        if any(atom.GetAtomicNum() == 0 for atom in query.GetAtoms()):
            raise ValueError("A dummy atom or polymer port cannot be a reaction site")
        maps = [atom.GetAtomMapNum() for atom in query.GetAtoms()]
        if not maps or not all(maps):
            raise ValueError("Every pattern atom needs its own positive map number")
        labels.extend(maps)
        queries.append(query)
    if len(labels) != len(set(labels)):
        raise ValueError("Map numbers must be unique across the template")
    known = set(labels)
    adjacency = {label: set() for label in labels}
    for query in queries:
        for bond in query.GetBonds():
            left = bond.GetBeginAtom().GetAtomMapNum()
            right = bond.GetEndAtom().GetAtomMapNum()
            if left and right:
                adjacency.setdefault(left, set()).add(right)
                adjacency.setdefault(right, set()).add(left)
    for edit in bond_edits:
        pair = edit["labels"]
        if not set(pair) <= known:
            raise ValueError("A bond edit uses a label that is not in the template")
        if edit["after"]:
            adjacency.setdefault(pair[0], set()).add(pair[1])
            adjacency.setdefault(pair[1], set()).add(pair[0])
        if not edit["before"] and not edit["after"]:
            raise ValueError("A bond edit has to change or name a real bond")
    return adjacency


def _components(edges):
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    nodes = set()
    for left, right in edges:
        nodes.add(left)
        nodes.add(right)
        parent.setdefault(left, left)
        parent.setdefault(right, right)
        parent[find(right)] = find(left)
    return len({find(node) for node in nodes}) if nodes else 0


def _cycles_upto(adjacency, limit):
    cycles = []
    for start in sorted(adjacency):
        def walk(node, path, seen):
            if len(path) > limit:
                return
            for nxt in sorted(adjacency[node]):
                if nxt == start and len(path) >= 3:
                    cycles.append(list(path))
                elif nxt not in seen and nxt > start:
                    seen.add(nxt)
                    path.append(nxt)
                    walk(nxt, path, seen)
                    path.pop()
                    seen.remove(nxt)
        walk(start, [start], {start})
    return cycles


def _cycle_covers(adjacency, edges, limit):
    needed = {frozenset(edge) for edge in edges}
    if not needed:
        return False
    for cycle in _cycles_upto(adjacency, limit):
        present = set()
        size = len(cycle)
        for index in range(size):
            present.add(frozenset((cycle[index], cycle[(index + 1) % size])))
        if needed <= present:
            return True
    return False


def _formed_ring_sizes(adjacency, formed):
    sizes = []
    for left, right in formed:
        banned = frozenset((left, right))
        seen = {left}
        queue = deque([(left, 0)])
        found = None
        while queue:
            node, distance = queue.popleft()
            if node == right and distance:
                found = distance + 1
                break
            for nxt in adjacency[node]:
                if frozenset((node, nxt)) == banned or nxt in seen:
                    continue
                seen.add(nxt)
                queue.append((nxt, distance + 1))
        if found:
            sizes.append(found)
    return sizes


def elementary_issues(proposal):
    """Reasons this template is not one elementary step. Empty means it is."""
    limits = standard_limits()
    template = proposal["template"]
    try:
        adjacency = _pattern_graph(template["reactant_smarts"], template["bond_edits"])
    except ValueError as exc:
        return [str(exc)]
    max_ring = int(limits["max_transition_ring"])
    max_acyclic = int(limits["max_acyclic_bond_changes"])
    issues = []
    changed = [(edit["labels"][0], edit["labels"][1]) for edit in template["bond_edits"] if edit["before"] != edit["after"]]
    cleavages = [(edit["labels"][0], edit["labels"][1]) for edit in template["bond_edits"] if edit["before"] and not edit["after"]]
    formed = [(edit["labels"][0], edit["labels"][1]) for edit in template["bond_edits"] if edit["after"] and not edit["before"]]
    for size in _formed_ring_sizes(adjacency, formed):
        if size > max_ring:
            issues.append(f"the transition-state ring has {size} atoms, and rings of 8 or more are not one elementary step")
    if len(cleavages) >= 2 and not _cycle_covers(adjacency, cleavages, max_ring):
        issues.append("two or more bonds break without sharing one ring of 7 atoms or fewer, so this lumps separate steps")
    if _components(changed) > 1 and not _cycle_covers(adjacency, changed, max_ring):
        issues.append("the bond changes do not belong to one reaction")
    if len(changed) > max_acyclic and not _cycle_covers(adjacency, changed, max_ring):
        issues.append(f"{len(changed)} bond changes are more than one open elementary step can carry")
    labels = set(adjacency)
    charge = 0
    for edit in template["atom_edits"]:
        if edit["label"] not in labels:
            issues.append("an atom edit uses a label that is not in the template")
        if edit["field"] == "charge":
            charge += edit["after"] - edit["before"]
        if edit["field"] == "radicals" and not 0 <= edit["after"] <= 2:
            issues.append("a radical count must stay between 0 and 2")
    if charge:
        issues.append("the template changes the total charge")
    return list(dict.fromkeys(issues))


def _engine_rule(proposal, kind):
    citations = proposal["citations"]
    references = [{"citation": item["citation"], "status": "user_provided", **({"doi": item["doi"]} if item.get("doi") else {})} for item in citations]
    rule = {
        "id": proposal["id"],
        "version": 1,
        "name": proposal["template"]["name"],
        "condition": proposal["template"]["condition"],
        "reactant_smarts": proposal["template"]["reactant_smarts"],
        "bond_edits": proposal["template"]["bond_edits"],
        "atom_edits": proposal["template"]["atom_edits"],
        **({"oxygen_edits": proposal["template"]["oxygen_edits"]} if proposal["template"].get("oxygen_edits") else {}),
        "kind": kind,
        "description": proposal["description"],
        "citations": citations,
        "references": references,
        "tests": [{"reactants": proposal["test_reactants"], "products": proposal["expected_products"], "expected": "match"}],
        "test_reactants": proposal["test_reactants"],
        "expected_products": proposal["expected_products"],
        "scope": proposal["description"],
        "status": "enabled",
    }
    if kind == "user":
        rule["provenance_label"] = standard_limits()["provenance_label_user"]
    return rule


def fire_check(rule):
    """Run the template on its test reactant and compare the product."""
    from .chemical_state import parse_molecule
    from .event_policy import validate_event
    from .reaction_engine import UnifiedReactionNetwork
    from .user_rule_specs import generate
    network = UnifiedReactionNetwork(96, 192, policy="restricted_ions", allow_thermal=True, enable_ionic=True)
    parsed = []
    tokens = []
    offset = 1
    for smiles in rule["test_reactants"]:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {"parsed": False, "balanced": False, "fired": False, "product_match": False,
                    "message": f"The test reactant {smiles} is not valid SMILES"}
        mol = Chem.AddHs(mol)
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(offset)
            offset += 1
        parsed.append(mol)
        tokens.append(network.ordinary(Chem.MolToSmiles(mol)))
    tokens = tuple(tokens)
    molecules = [parse_molecule(network.graph(token)) for token in tokens]
    seen = []
    balance_error = None
    for spec in generate(molecules, [rule], allow_thermal=True, enable_ionic=True):
        edge = network._local_chemical_event(tokens, spec)
        if edge is None:
            continue
        try:
            validate_event(edge, policy="restricted_ions")
        except ValueError as exc:
            balance_error = str(exc)
            continue
        products = [_bare_smiles(value) for value in edge.get("products") or []]
        if None in products:
            continue
        seen.append(products)
    expected = [_bare_smiles(value) for value in rule["expected_products"]]
    if None in expected:
        return {"parsed": True, "balanced": balance_error is None, "fired": bool(seen), "product_match": False,
                "message": "An expected product is not valid SMILES", "products": seen[:3]}
    matched = any(Counter(products) == Counter(expected) for products in seen)
    message = None
    if balance_error and not matched:
        message = "The step is not atom- and charge-balanced: " + balance_error
    elif not seen:
        message = "The rule did not fire on the test reactant"
    elif not matched:
        message = "The rule fired, but the product was not the expected product"
    return {"parsed": True, "balanced": matched or not balance_error, "fired": bool(seen),
            "product_match": matched, "message": message, "products": seen[:3],
            "bond_change_count": sum(1 for edit in rule["bond_edits"] if edit["before"] != edit["after"])}


def assess(payload, mode="auto"):
    """Check a proposal. mode is literature, user, or auto. Nothing is written."""
    if mode not in ("literature", "user", "auto"):
        raise ValueError("mode must be literature, user, or auto")
    try:
        proposal = normalize_proposal(payload)
    except ValueError as exc:
        return {"ok": False, "errors": [str(exc)], "warnings": [], "record": None}
    errors = []
    warnings = []
    try:
        elementary = [item for item in elementary_issues(proposal) if item]
    except ValueError as exc:
        return {"ok": False, "errors": [str(exc)], "warnings": [], "record": None}
    rule = _engine_rule(proposal, "user" if mode == "user" else "literature")
    try:
        fired = fire_check(rule)
    except ValueError as exc:
        return {"ok": False, "errors": [str(exc)], "warnings": [], "record": None}
    if not fired["parsed"] or not fired["balanced"] or not fired["fired"] or not fired["product_match"]:
        errors.append(fired["message"] or "The template did not pass the test reactant")
    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings, "record": None,
                "validation": _validation(fired, elementary, False)}
    has_citation = bool(proposal["citations"])
    elementary_text = "This is not one elementary step: " + "; ".join(elementary) if elementary else ""
    if mode == "literature":
        if elementary_text:
            errors.append(elementary_text)
        if not has_citation:
            errors.append("A literature rule needs at least one DOI or full reference")
        if errors:
            return {"ok": False, "errors": errors, "warnings": [], "record": None,
                    "validation": _validation(fired, elementary, False)}
        kind = "literature"
    elif mode == "user":
        kind = "user"
        if elementary_text:
            warnings.append(elementary_text)
    else:
        if not elementary and has_citation:
            kind = "literature"
        else:
            kind = "user"
            if elementary_text:
                warnings.append(elementary_text)
            if not has_citation:
                warnings.append("No citation was given, so this rule is user-asserted, not literature-verified")
    record = _record(proposal, kind, _validation(fired, elementary, True), warnings)
    return {"ok": True, "errors": [], "warnings": warnings, "record": record}


def _validation(fired, elementary, accepted):
    return {
        "status": "passed" if accepted and not elementary else "passed_with_warning" if accepted else "rejected",
        "parsed": bool(fired.get("parsed")),
        "balanced": bool(fired.get("balanced")),
        "fired": bool(fired.get("fired")),
        "product_match": bool(fired.get("product_match")),
        "elementary": not elementary,
        "elementary_issues": list(elementary),
        "bond_change_count": fired.get("bond_change_count"),
        "message": fired.get("message"),
    }


def _record(proposal, kind, validation, warnings):
    return {
        "id": proposal["id"],
        "kind": kind,
        "template": proposal["template"],
        "description": proposal["description"],
        "citations": proposal["citations"],
        "validation": {**validation, "warnings": list(warnings)},
        "created": time.time(),
        "enabled": True,
        "test_reactants": proposal["test_reactants"],
        "expected_products": proposal["expected_products"],
    }


def engine_rule(record):
    """The dict the existing generator and search already understand."""
    proposal = {
        "id": record["id"],
        "description": record.get("description") or record["template"].get("name") or record["id"],
        "template": record["template"],
        "citations": record.get("citations") or [],
        "test_reactants": record.get("test_reactants") or record["template"].get("test_reactants"),
        "expected_products": record.get("expected_products") or record["template"].get("expected_products"),
    }
    if not proposal["test_reactants"] or not proposal["expected_products"]:
        raise ValueError("A stored rule is missing its test reactant or expected product")
    rule = _engine_rule(proposal, record["kind"])
    rule["status"] = "enabled" if record.get("enabled", True) else "draft"
    return rule


def validate_engine_rule(rule):
    """Re-check a rule that a search is about to use. User rules may warn."""
    payload = {
        "id": rule.get("id"),
        "description": rule.get("description") or rule.get("name"),
        "template": rule,
        "citations": rule.get("citations") or rule.get("references") or [],
        "test_reactants": rule.get("test_reactants"),
        "expected_products": rule.get("expected_products"),
    }
    mode = "literature" if rule.get("kind") == "literature" else "user"
    result = assess(payload, mode)
    if not result["ok"]:
        raise ValueError("; ".join(result["errors"]))
    rule["validation"] = result["record"]["validation"]
    return rule


def _jsonable(value):
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    return value


def _canonical_signature(nodes, edges):
    """Label a small reaction graph so map numbers and input order drop out."""
    count = len(nodes)
    if not count or count > 48:
        return None
    adjacent = [[] for _ in range(count)]
    for left, right, kind in edges:
        adjacent[left].append((right, kind))
        adjacent[right].append((left, kind))

    def refine(colors):
        colors = list(colors)
        for _ in range(count + 1):
            grouped = []
            for index in range(count):
                neighbours = tuple(sorted((colors[other], kind) for other, kind in adjacent[index]))
                grouped.append((colors[index], neighbours))
            ranks = {item: rank for rank, item in enumerate(sorted(set(grouped)))}
            nxt = [ranks[item] for item in grouped]
            if nxt == colors:
                return nxt
            colors = nxt
        return colors

    distinct = {node: index for index, node in enumerate(sorted(set(nodes)))}
    best = {"signature": None, "steps": 0}

    def pack(colors):
        if len(set(colors)) != count:
            return None
        order = sorted(range(count), key=lambda index: colors[index])
        renumber = {old: new for new, old in enumerate(order)}
        atoms = tuple(nodes[old] for old in order)
        seen = set()
        bonds = []
        for left, right, kind in edges:
            a, b = renumber[left], renumber[right]
            if a > b:
                a, b = b, a
            item = (a, b, kind)
            if item not in seen:
                seen.add(item)
                bonds.append(item)
        return (atoms, tuple(sorted(bonds)))

    def search(colors):
        if best["steps"] > 30000:
            return
        best["steps"] += 1
        colors = refine(colors)
        packed = pack(colors)
        if packed is not None:
            if best["signature"] is None or packed < best["signature"]:
                best["signature"] = packed
            return
        counts = {}
        for color in colors:
            counts[color] = counts.get(color, 0) + 1
        tied = min(color for color, size in counts.items() if size > 1)
        fresh = max(colors) + 1
        for member in [index for index, color in enumerate(colors) if color == tied]:
            trial = list(colors)
            trial[member] = fresh
            search(trial)

    search(refine([distinct[node] for node in nodes]))
    return best["signature"]


def template_key(template):
    """Canonical identity of a reaction template. None when it cannot be read."""
    if not isinstance(template, dict):
        return None
    try:
        patterns = template.get("reactant_smarts") or []
        mols = []
        for text in patterns:
            if not isinstance(text, str):
                return None
            mol = Chem.MolFromSmarts(text)
            if mol is None:
                return None
            mols.append(mol)
        if not mols:
            return None
        atom_edits = {}
        for edit in template.get("atom_edits") or []:
            atom_edits.setdefault(int(edit["label"]), []).append(
                (edit.get("field"), int(edit["before"]), int(edit["after"])))
        oxygen_edits = {}
        for edit in template.get("oxygen_edits") or []:
            oxygen_edits.setdefault(int(edit["label"]), []).append((str(edit.get("before")), str(edit.get("after"))))
        nodes = []
        edges = []
        label_to_node = {}
        for mol in mols:
            hub = len(nodes)
            nodes.append(("hub",))
            for atom in mol.GetAtoms():
                node = len(nodes)
                label = int(atom.GetAtomMapNum())
                if label <= 0 or label in label_to_node:
                    return None
                label_to_node[label] = node
                smarts = re.sub(r":\d+", "", atom.GetSmarts())
                nodes.append((
                    "atom", smarts, int(atom.GetFormalCharge()), int(atom.GetIsotope()),
                    int(atom.GetIsAromatic()), tuple(sorted(atom_edits.get(label, []))),
                ) + ((tuple(sorted(oxygen_edits[label])),) if label in oxygen_edits else ()))
                edges.append((hub, node, ("member",)))
            for bond in mol.GetBonds():
                left = label_to_node[int(bond.GetBeginAtom().GetAtomMapNum())]
                right = label_to_node[int(bond.GetEndAtom().GetAtomMapNum())]
                edges.append((left, right, ("bond", str(bond.GetBondType()))))
        if any(label not in label_to_node for label in atom_edits):
            return None
        for edit in template.get("bond_edits") or []:
            labels = edit.get("labels") or []
            if len(labels) != 2:
                return None
            left, right = int(labels[0]), int(labels[1])
            if left not in label_to_node or right not in label_to_node:
                return None
            edges.append((label_to_node[left], label_to_node[right], (
                "edit", int(edit["before"]), int(edit["after"]))))
        signature = _canonical_signature(nodes, edges)
        if signature is None:
            return None
        return json.dumps({
            "condition": template.get("condition"),
            "atoms": _jsonable(signature[0]),
            "bonds": _jsonable(signature[1]),
        }, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    except (TypeError, ValueError, AttributeError):
        return None


def disabled_equivalent(template, path=None):
    """A stored rule the user switched off with this same canonical template."""
    key = template_key(template)
    if not key:
        return None
    for record in load_records(path):
        if record.get("enabled", True) is not False:
            continue
        if template_key(record.get("template")) == key:
            return record
    return None


def _disabled_template_keys(path=None):
    keys = set()
    for record in load_records(path):
        if record.get("enabled", True) is False:
            key = template_key(record.get("template"))
            if key:
                keys.add(key)
    return keys


def store_record(record, path=None):
    if disabled_equivalent(record.get("template"), path):
        raise ValueError(DISABLED_RULE_MESSAGE)
    rows = load_records(path)
    if any(row.get("id") == record["id"] for row in rows):
        raise ValueError("A rule with this id is already stored. Use a new id")
    rows.append(record)
    write_records(rows, path)
    return record


def delete_record(identifier, path=None):
    rows = load_records(path)
    kept = [row for row in rows if row.get("id") != identifier]
    if len(kept) == len(rows):
        raise ValueError("No added rule with that id")
    write_records(kept, path)
    return {"deleted": identifier}


def set_enabled(identifier, enabled, path=None):
    if type(enabled) is not bool:
        raise ValueError("enabled must be true or false")
    rows = load_records(path)
    found = None
    for row in rows:
        if row.get("id") == identifier:
            row["enabled"] = enabled
            found = row
    if found is None:
        raise ValueError("No added rule with that id")
    write_records(rows, path)
    return found


def enabled_engine_rules(path=None, ids=None):
    chosen = []
    blocked = _disabled_template_keys(path)
    for record in load_records(path):
        if not record.get("enabled", True):
            continue
        key = template_key(record.get("template"))
        if key and key in blocked:
            continue
        if ids is not None and record.get("id") not in ids:
            continue
        if record.get("kind") not in ("literature", "user"):
            continue
        chosen.append(engine_rule(record))
    return chosen


def engine_rules_for_ids(ids, path=None):
    """Load added rules by id, including ones switched off after a task started."""
    rows = {row.get("id"): row for row in load_records(path)}
    chosen = []
    seen = set()
    for identifier in ids or ():
        if identifier in seen or not isinstance(identifier, str):
            continue
        seen.add(identifier)
        record = rows.get(identifier)
        if not isinstance(record, dict) or record.get("kind") not in ("literature", "user"):
            continue
        try:
            chosen.append(engine_rule({**record, "enabled": True}))
        except (TypeError, ValueError, KeyError):
            continue
    return chosen


def added_rule_snapshot(session=None, job=None):
    """Ids of added rules a task should keep using.

    A list already stored on the session wins. Otherwise a saved job that
    recorded added rules supplies them. A task with neither freezes whatever
    is enabled in the library right now.
    """
    session = session or {}
    stored = session.get("enabled_added_rule_ids")
    if isinstance(stored, list):
        return [item for item in stored if isinstance(item, str)]
    if job is None and isinstance(session.get("job_path"), str):
        try:
            job = json.loads(Path(session["job_path"]).read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            job = None
    if isinstance(job, dict):
        recorded = [rule.get("id") for rule in job.get("custom_rules") or ()
                    if isinstance(rule, dict) and rule.get("kind") in ("literature", "user")
                    and isinstance(rule.get("id"), str)]
        if recorded or job.get("include_added_rules") is True:
            return recorded
    return [item["id"] for item in enabled_engine_rules()]
