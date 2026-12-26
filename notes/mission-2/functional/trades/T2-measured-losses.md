# T2: Where the measured losses live

| | |
|---|---|
| **Status** | WP14c, deliverable D-9. Settles the open choice in `spec.md` section 1.2 |
| **Question** | The measurement is an action whose landing writes to the shared state (rulings on OD4, 26 Dec 10:26 and 10:27). Where is what it writes held? |
| **Choice** | A: in byoo's own state, held by the instance beside the case positions |

## Alternatives

- **A. byoo's own state.** $X$ gains a component $y$: the last measured loss values and the index at which they landed, or none. The instance holds it, as it holds $\sigma$. Only the measurement action writes it.
- **B. A domain variable.** The class declares a variable for the losses, with an authority and a declared write; the measurement is an ordinary action writing it to an outside system.
- **C. The log only.** The measurement's landing is an event, and its values live only in the record.

## Criteria

Each criterion traces to the conceptual architecture or a ruling.

| Id | Criterion | Traces to |
|---|---|---|
| K1 | The landing writes to the shared state, which later checks and the process's rules can read | CON-16; 10:26 |
| K2 | A class with no metric part needs nothing extra, and a metric part forces no declaration on another part | CON-22, CON-23; 10:43 |
| K3 | The model is not taken for the world: byoo's surrogates are not placed among the world's facts | CON-6, CON-15 |
| K4 | The log stays the system's record of its own behaviour, never read by a check | CON-18; C-P4.6 |
| K5 | The measured change of a game can be read from the state at two times | CON-17 |

## Assessment

| | K1 | K2 | K3 | K4 | K5 |
|---|---|---|---|---|---|
| A | yes | yes: with no metric part the component is the one-point set | yes | yes | yes |
| B | yes | no: every class with metrics must declare a variable, an authority and a write, joining domain and metric | no: losses become facts of the world, with a second authority | yes | yes, through an observation, which may be stale |
| C | no: the log is not state | yes | yes | no: a guard that read it would make the record an input to the checks | only from the record, and only when logged |

A meets every criterion. B fails K2 and K3, and C fails K1 and K4.

## Consequence

An instance that wants the measured losses in an outside system, for a common operating picture, gets them by logging the measurement's landing (a base event kind) to a store, without making them part of the domain.
