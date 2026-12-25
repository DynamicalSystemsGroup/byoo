# RS3: Oracle interfaces

Question (verbatim from the scope's table): Oracle interfaces: data-science pipeline conventions (batch in, row of losses out), type checks, conditioning maps as tradespace declares them

## Findings

1. **A batch in, an array out, is the pipeline convention.** scikit-learn fixes `X` as `(n_samples, n_features)`; a transformer does not add or remove rows; a mismatch of `X.shape[0]` and `y.shape[0]` raises `ValueError` [1]. An oracle that takes a batch of states and returns `(n_states, n_losses)` is the same shape contract with no library needed.
2. **Names travel beside the array.** `n_features_in_` and `feature_names_in_` record the input schema, `validate_data(..., reset=False)` checks later batches against it, and `get_feature_names_out` names the output columns [1]. tradespace's `get_feature_names_out` returns names such as `ilr0, log_v` and raises if `input_features` differs in length or from the fitted names [5]. For byoo: names are a declared attribute of the oracle, checked against the metric vector's declaration, not read off an array.
3. **Scorers fix a sign convention and a multimetric form.** scikit-learn scorers are larger-is-better; losses are wrapped with `greater_is_better=False`, which negates [2]. A callable scorer may return a dict of named scores, and multimetric tools take a dict of name to scorer [2]. byoo's metric vector holds losses (smaller is better, non-negative) per MISSION-2.md G4 and R-7, so the sign convention is opposite to scikit-learn's and must be stated in the declaration, not left to a wrapper.
4. **Estimator discipline separates parameters from state.** The constructor stores hyperparameters unchanged and does no validation; fitted attributes end in `_`; validation happens in `fit` and in the call [1]. For an oracle: configuration (its version, its tolerances) at construction and checked at assembly; the batch checked per call.
5. **Runtime-checkable Protocols check presence only.** `@runtime_checkable` makes `isinstance` test that the named attributes exist and ignores signatures [3]. So a `typing.Protocol` alone refuses a missing member at assembly but cannot refuse a wrong signature, wrong declared names or a wrong declared length; those need explicit assembly checks (inspect the signature, compare declared names, call once on a probe batch) and static checking in development. `isinstance` on an undecorated protocol is a `TypeError`, and on an undecorated subclass of a runtime-checkable one it is deprecated in 3.15 (removal in 3.20) [3].
6. **The array API standard is a source of semantics, not a check.** It standardises names, dtypes, `nan` and `inf` semantics and `__array_namespace__()` for interchange, and excludes error handling [4]. A byoo oracle may return a NumPy `float64` array of shape `(n, k)`; accepting other array libraries would add a dependency for no stated need.
7. **tradespace declares its oracle as a structural Protocol with a batch form.** `experiments.oracle.Oracle` (runtime-checkable) carries `config_names`, `attribute_names` and `flag_names` and two methods: `__call__` for one configuration returning a mapping, and `evaluate` for a data frame returning the designs joined with outputs in `design_id` order; `evaluate_rows` is the reference batch built from the row call [6]. The Protocol itself carries no kind; the ledger records the evidence kind (`Experiment.evidence_kind`, drawn from the `EVIDENCE_KINDS` constant: `simulation`, `physical-test`, `human-assessment`), so the same boundary admits a simulator, a lookup of measurements or collected scores [6][7]. The oracle's input ranges and categorical levels are read from the model; an out-of-range or unknown value raises `ValueError` naming the variable [7]. This is tradespace's declared practice: names declared as class attributes, one row call, one batch call, a kind recorded outside the Protocol, refusal naming the offending variable.
8. **tradespace's conditioning map is a declared, invertible, per-column transform.** `LogAffinePreconditioner` is `log m_j = alpha_j log(a_j + s_j) + b_j` with `alpha_j = o_j / log_scale_j`; `o_j` is +1 for larger-is-better and -1 for smaller-is-better; `shift` and orientation are the analyst's decision, not derived [8]. It follows the estimator contract: parameters stored unchanged; `fit` learns `log_offset_`, `log_scale_`, `orientation_`, `shift_`; `transform` and an exact `inverse_transform`; `X + shift` must be non-negative (`check_non_negative`); a zero maps to a metric of 0 (an infinitely dominated row); orientation entries other than +-1, a non-finite shift and a wrong-length parameter raise `ValueError` [8]. `frontier_in_original_units` pulls a fit back to raw attributes in closed form and refuses unless the metric count matches the preconditioner's [8].
9. **What conditioning means for byoo.** tradespace conditions attributes into larger-is-better, strictly positive metrics so that a frontier can be fitted [8]. byoo's losses are non-negative and smaller-is-better; a conditioning map from an oracle's raw attributes to losses is therefore a separate, declared, versioned step, with orientation, shift and scale named, and it belongs inside the metric vector's declaration when command rescopes (G4). Its fitted constants (`log_offset_`, `log_scale_`) are learned from data, which byoo would have to pin and version or avoid; a fixed map with declared constants needs no fit.
10. **gds-core declares metrics structurally with the callable outside.** `StateMetric` (frozen model) holds `name`, `variables`, `metric_type` and `description` as the structural part and `distance: Callable[[Any, Any], float] | None` as the behavioural part, noted as lossy in serialisation [9]. It declares no batch contract, no names for outputs, no non-negativity or finiteness check, no tolerance and no version. This agrees with byoo's split of declaration (serialisable, versioned) from oracle (drops in).
11. **A failed evaluation has a pipeline convention, but an untyped one.** scikit-learn's `cross_validate` takes `error_score` (default `nan`; `'raise'` or a number): a failed fit gets that score, with `FitFailedWarning` for a number [10]. tradespace's oracle raises `ValueError` for out-of-range input and has no "cannot be determined" value in the code read [7]; its estimator maps a zero metric to `Z` nan and `log V` of `-inf`, documented in the docstring [5]. byoo's typed "cannot be determined" differs from `nan` by being distinct from malformed output and from a code failure (R-5), so it cannot be confused with a bad number; the convention is borrowed in kind, not in value.
12. **Domain rules for what to refuse.** What an oracle interface must refuse follows from G4 and R-7 and the evidence above:
    - At assembly: an object lacking the call, the declared loss names, the declared kind or its declared version; a signature not accepting a batch; declared names that are not unique or do not equal the metric vector's names (or a declared subset); a tolerance missing for a declared loss; an oracle whose probe call on a declared batch returns a wrong shape; an oracle that names another part (R-17).
    - At run time: output that is not an array of shape `(n_states, k)` with `k` the declared length and `n_states` the batch size in order; any `nan`, `inf` or negative entry not carried by the typed "cannot be determined" (kept distinct from a malformed output, R-5); an oracle exception (a code failure, R-5); output whose reported version differs from the vector's version; a row for a state outside the declared domain.
    - Improvement rules and tolerance are applied after these checks, to the oracle's validated output; V is not summed unless declared (R-7).

## Where sources disagree or are thin

- scikit-learn losses are negated into scores [2]; byoo's metric vector holds losses. Neither source says which sign a declaration should use; MISSION-2.md does (non-negative losses).
- tradespace's batch form returns a data frame and its row form a mapping [6]; the agent's default is an array plus names. Both carry names; the shapes differ.
- The typing documentation page was read only in part (the section on data protocols and `issubclass` fell in the unread tail) [3]; the scikit-learn scorer page was read to 100,000 of 175,660 characters [2]; the `cross_validate` page was read for `error_score` only [10].
- tradespace and gds-core were read through local clones, by file reads, at the commits named in the sources; their public pages were not read.
- No oracle or conditioning declaration was found in gds-core beyond `StateMetric` [9]; a search of its packages and docs for "oracle" and "conditioning" returned nothing there that declared one.

## What byoo takes, what it leaves

Takes:
- The batch shape `(n_states, k)` with order kept, names declared beside it and checked, as in scikit-learn [1][5] and tradespace [6].
- A structural `Protocol` for the oracle, plus explicit assembly checks the Protocol cannot make [3]: declared names, declared version, a signature accepting a batch, a probe call.
- tradespace's refusal practice: errors that name the variable, orientation and shift declared as data, `check_non_negative`-style input checks [7][8].
- The structural (declared, serialisable) and behavioural (callable) split of gds-core's `StateMetric` [9], extended with names, tolerance and version.
- A conditioning map, where an oracle needs one, as a declared fixed transform with orientation, shift and scale named (tradespace's form without the learned fit) [8].

Leaves:
- Any dependency on scikit-learn, pandas, the array API or tradespace: the interface is a Protocol and NumPy-shaped arrays, per the agent's default of no pipeline library.
- scikit-learn's higher-is-better sign convention and `neg_` wrapping [2].
- tradespace's fitted conditioning constants as part of a vector's version, and its row-call-plus-data-frame pair [6][8].
- A `nan` or exception as the sign of a failed evaluation (finding 11): byoo's typed "cannot be determined" is distinct and typed.

## Feeds

- G4 (the metric vector): declared names, loss orientation and tolerance, version, as findings 2, 3, 9, 12.
- R-7 (oracles refused at assembly, outputs refused at run time): finding 12 lists the refusals; findings 5 and 7 say how to build them.
- R-5 (typed refusals): findings 11 and 12 separate malformed output, cannot be determined and code failure.
- R-17 (parts do not name each other): an oracle names nothing, finding 12.
- D-2's oracle study: the Protocol-versus-explicit-check trade (5), the batch shape (1, 7), conditioning inside or outside the declaration (9).
- D-4's tool studies: no tool is needed for this interface (6, 10).

## Sources

1. scikit-learn 1.10.0, "Developing scikit-learn estimators", https://scikit-learn.org/stable/developers/develop.html (read 25 Dec 2026).
2. scikit-learn 1.10.0, "Metrics and scoring", https://scikit-learn.org/stable/modules/model_evaluation.html (read 25 Dec 2026; first 100,000 of 175,660 characters).
3. Python 3.15 documentation, `typing`, https://docs.python.org/3/library/typing.html (read 25 Dec 2026; first 100,000 characters).
4. Array API standard 2025.12, "Purpose and scope", https://data-apis.org/array-api/latest/purpose_and_scope.html (read 25 Dec 2026).
5. tradespace, `src/tradespace/estimator.py` (`get_feature_names_out`, `transform`, `_log_metrics`), https://github.com/DynamicalSystemsGroup/tradespace at `7609ee46` (18 Dec 2026).
6. tradespace, `examples/adcs/experiments/oracle.py` (the `Oracle` Protocol, `EVIDENCE_KINDS`, `evaluate_rows`), https://github.com/DynamicalSystemsGroup/tradespace at `7609ee46`.
7. tradespace, `examples/adcs/experiments/cubesat_oracle.py` (module docstring, `CubesatOracle` input checks), https://github.com/DynamicalSystemsGroup/tradespace at `7609ee46`.
8. tradespace, `src/tradespace/preconditioning.py` (`LogAffinePreconditioner`, `frontier_in_original_units`), https://github.com/DynamicalSystemsGroup/tradespace at `7609ee46`.
9. gds-core, `packages/gds-framework/gds/constraints.py` (`StateMetric`), https://github.com/DynamicalSystemsGroup/gds-core at `1285009` (9 Jul 2026).
10. scikit-learn 1.10.0, `cross_validate`, https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.cross_validate.html (read 25 Dec 2026).
11. byoo `MISSION-2.md`: G4, R-5, R-7, R-17 and the agent's defaults on oracles.
