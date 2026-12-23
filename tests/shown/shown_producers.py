"""The base's text producers, registered (`byoo.shown_registry`): by module, the function or `Class.method` that
builds a text, the kind of text, and the driver of `shown_sites.py` that exercises it."""

from __future__ import annotations

from byoo.shown_registry import EXCEPTION, FINDING, REASON, REFUSAL, REGISTRY

# By module: (function or `Class.method`, kind of text, driver).
_BASE = {
    "byoo": (("__getattr__", EXCEPTION, "root"),),
    "byoo.assembly": (("assemble", EXCEPTION, "assembly-entry"),),
    "byoo.assembly.attributes": (("check_attributes", REASON, "assembly-sites"),),
    "byoo.assembly.domain": (("check_domain", REASON, "assembly-sites"),),
    "byoo.assembly.kinds": (("pair_kinds", REASON, "assembly-sites"),),
    "byoo.assembly.names": (("check_names", REASON, "assembly-sites"),),
    "byoo.assembly.pair": (
        ("_reason_of", REASON, "assembly-sites"),
        ("check_pair", REASON, "assembly-sites"),
    ),
    "byoo.assembly.reason": (("reason", REASON, "assembly-sites"),),
    "byoo.assembly.tiers": (("check_tiers", REASON, "assembly-sites"),),
    "byoo.coupling.aggregate": (("derive_status", EXCEPTION, "coupling-sites"),),
    "byoo.coupling.declaration": (("_position", EXCEPTION, "kinds-coupling"),),
    "byoo.coupling.evaluate": (
        ("Evaluator.__init__", EXCEPTION, "coupling-sites"),
        ("Evaluator._admit", EXCEPTION, "coupling-sites"),
        ("Evaluator._grade", EXCEPTION, "coupling-sites"),
        ("Evaluator._refusal", REASON, "coupling-sites"),
    ),
    "byoo.coupling.facts": (("facts_kinds", REASON, "coupling-facts"),),
    "byoo.coupling.hypothetical": (
        ("evaluate_as_if", EXCEPTION, "kinds-coupling"),
        ("overlay", EXCEPTION, "coupling-sites"),
    ),
    "byoo.coupling.kinds": (
        ("attrs", EXCEPTION, "kinds-coupling"),
        ("pairs", EXCEPTION, "kinds-tiers"),
        ("read", EXCEPTION, "kinds-coupling"),
        ("want", EXCEPTION, "kinds-coupling"),
    ),
    "byoo.coupling.validate": (
        ("_ladder", REASON, "coupling-sites"),
        ("check", EXCEPTION, "coupling-sites"),
        ("coupling_kinds", REASON, "coupling-sites"),
        ("verify_couplings", REASON, "assembly-sites"),
    ),
    "byoo.domain.conform": (
        ("_sense", EXCEPTION, "domain-registry"),
        ("conform", FINDING, "domain-registry"),
    ),
    "byoo.domain.guidance": (
        ("Guidance.deliver", EXCEPTION, "domain-registry"),
        ("Guidance.put", EXCEPTION, "domain-registry"),
    ),
    "byoo.domain.loader": (
        ("_list", EXCEPTION, "domain-registry"),
        ("load_domain", EXCEPTION, "kinds-domain"),
        ("_target", EXCEPTION, "domain-registry"),
    ),
    "byoo.domain.registry": (
        ("Registry.__post_init__", EXCEPTION, "kinds-domain"),
        ("_existence_left_to_no_rule", REFUSAL, "domain-registry"),
        ("_items", EXCEPTION, "kinds-domain"),
        ("_mapping", REFUSAL, "kinds-domain"),
        ("_refuse", REFUSAL, "kinds-domain"),
        ("_supplied", EXCEPTION, "kinds-domain"),
        ("_want", EXCEPTION, "kinds-domain"),
        ("load_registry", REFUSAL, "domain-registry"),
        ("parse_declarations", REFUSAL, "domain-registry"),
        ("run", FINDING, "domain-registry"),
    ),
    "byoo.process.admissibility": (("Admissibility._refuse", REFUSAL, "process-sites"),),
    "byoo.process.assembly": (
        ("assemble", EXCEPTION, "process-sites"),
        ("check_process", REASON, "assembly-entry"),
    ),
    "byoo.process.attachments": (
        ("check_attachments", REFUSAL, "process-sites"),
        ("check_trial_supported", REFUSAL, "process-sites"),
        ("check_writes", REFUSAL, "process-sites"),
    ),
    "byoo.process.detect": (
        ("DetectRegistry.evaluate", EXCEPTION, "process-sites"),
        ("DetectRegistry.register", EXCEPTION, "process-sites"),
    ),
    "byoo.process.guard": (
        ("GuardRegistry.register", EXCEPTION, "process-sites"),
        ("GuardRegistry.run", EXCEPTION, "process-sites"),
    ),
    "byoo.process.ontology": (
        ("Action.attachment", EXCEPTION, "process-sites"),
        ("ProcessOntology.action", EXCEPTION, "process-sites"),
        ("StatusScheme.rank", EXCEPTION, "process-sites"),
    ),
    "byoo.process.permission": (
        ("Permissions.check", REFUSAL, "process-sites"),
        ("Permissions.require_actor", REFUSAL, "process-sites"),
    ),
    "byoo.process.port": (("InMemoryPort.read_status", EXCEPTION, "process-sites"),),
    "byoo.process.refusal": (("status_kind_refusal", REFUSAL, "process-sites"),),
    "byoo.process.stage": (
        ("StageEngine.advise", EXCEPTION, "process-sites"),
        ("StageEngine.check_decider", REFUSAL, "process-sites"),
        ("StageEngine.resolve_move", REFUSAL, "process-sites"),
    ),
    "byoo.process.status": (
        ("StatusGate.decide", REFUSAL, "process-sites"),
        ("StatusGate.guard", REFUSAL, "process-sites"),
    ),
    "byoo.records.command": (
        ("_Parser._check_value", EXCEPTION, "records-sites"),
        ("_extract_store_at", EXCEPTION, "records-sites"),
        ("append_kind", EXCEPTION, "records-sites"),
        ("init_store", EXCEPTION, "records-sites"),
    ),
    "byoo.records.history": (("current_status", EXCEPTION, "records-sites"),),
    "byoo.records.kinds": (
        ("KindRegistry.__init__", EXCEPTION, "records-sites"),
        ("KindRegistry._key", EXCEPTION, "records-data"),
        ("KindRegistry._spec", EXCEPTION, "records-data"),
        ("Refused.refusal", REFUSAL, "records-sites"),
        ("_value", EXCEPTION, "records-data"),
        ("build", EXCEPTION, "records-data"),
        ("normalise_instant", EXCEPTION, "records-data"),
    ),
    "byoo.records.ledger": (("RecordLedger.append", EXCEPTION, "records-sites"),),
    "byoo.records.port": (("RecordStatusReader.read_status_marked", EXCEPTION, "records-sites"),),
    "byoo.records.reconcile": (
        ("fork_finding", FINDING, "records-sites"),
        ("reconcile_records", FINDING, "records-sites"),
    ),
    "byoo.records.serialize": (
        ("from_turtle", EXCEPTION, "step-sites"),
        ("to_turtle", EXCEPTION, "records-data"),
    ),
    "byoo.records.store": (
        ("RecordStore._attributed", EXCEPTION, "step-sites"),
        ("RecordStore._check_against_store", EXCEPTION, "step-sites"),
        ("RecordStore._check_from", EXCEPTION, "records-sites"),
        ("RecordStore._check_status_change", EXCEPTION, "records-sites"),
        ("RecordStore._load", EXCEPTION, "step-sites"),
        ("RecordStore._write", EXCEPTION, "step-sites"),
        ("RecordStore.append_record", EXCEPTION, "step-sites"),
        ("RecordStore.records", EXCEPTION, "step-sites"),
    ),
    "byoo.shown_registry": (
        ("Producer.__post_init__", EXCEPTION, "registry"),
        ("Registry.register", EXCEPTION, "registry"),
    ),
    "byoo.step.canonical": (
        ("_built", EXCEPTION, "step-data"),
        ("_copy", EXCEPTION, "step-data"),
        ("_scalar_subclass", EXCEPTION, "step-data"),
        ("canonical", EXCEPTION, "step-data"),
    ),
    "byoo.step.judge": (
        ("RegionJudge._grade", FINDING, "step-sites"),
        ("RegionJudge._graded", EXCEPTION, "step-sites"),
    ),
    "byoo.step.records_port": (
        ("RecordsTrialPort.__init__", EXCEPTION, "step-sites"),
        ("_entry", FINDING, "step-sites"),
        ("_read", EXCEPTION, "step-sites"),
        ("_untag", EXCEPTION, "step-sites"),
        ("_written", EXCEPTION, "step-data"),
    ),
    "byoo.step.scopes": (
        ("ScopeDeclaration.__post_init__", EXCEPTION, "step-sites"),
        ("ScopeDeclaration._refusal", REFUSAL, "step-sites"),
        ("ScopeDeclaration.restriction", EXCEPTION, "step-sites"),
        ("scope_pairs", EXCEPTION, "step-sites"),
    ),
    "byoo.step.step": (
        ("Step._admit", EXCEPTION, "step-sites"),
        ("Step._declaration", REFUSAL, "step-sites"),
        ("Step._second_act", REFUSAL, "step-sites"),
        ("Step._written", REFUSAL, "step-sites"),
        ("Step.land", REFUSAL, "step-sites"),
        ("_canonical_params", REFUSAL, "step-data"),
        ("_too_wide", REFUSAL, "step-data"),
        ("_canonical_request", REFUSAL, "step-data"),
        ("_plain_texts", REFUSAL, "step-data"),
        ("_refusal_of", REFUSAL, "step-state"),
        ("_unwritable", REFUSAL, "step-data"),
    ),
    "byoo.step.state": (
        ("_refuse", EXCEPTION, "step-state"),
        ("plain_records", EXCEPTION, "step-state"),
    ),
    "byoo.tiers.route": (
        ("WaiverRoute.check", REFUSAL, "tiers-sites"),
        ("WaiverRoute.ledger", EXCEPTION, "kinds-tiers"),
        ("WaiverRoute.match", REFUSAL, "tiers-sites"),
    ),
    "byoo.tiers.tierset": (
        ("Tier.__post_init__", EXCEPTION, "tiers-sites"),
        ("TierSet.__post_init__", EXCEPTION, "tiers-sites"),
        ("TierSet.tier", EXCEPTION, "tiers-sites"),
    ),
    "byoo.tiers.waiver": (
        ("Waiver.__post_init__", EXCEPTION, "tiers-sites"),
        ("WaiverDesk.__init__", EXCEPTION, "kinds-tiers"),
        ("WaiverDesk.waive", REFUSAL, "tiers-sites"),
        ("_moment", EXCEPTION, "tiers-sites"),
        ("apply_waivers", EXCEPTION, "kinds-tiers"),
        ("not_waivable", REFUSAL, "tiers-sites"),
        ("waiver_finding", FINDING, "tiers-sites"),
    ),
}

for _module, _rows in _BASE.items():
    REGISTRY.register_rows("byoo", _module, _rows)
