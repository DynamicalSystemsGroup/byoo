# The identity slot study

This folder is WP38's, a phase 3 research spike (`work-packages/WP38-scope-of-work.md`, from `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 12:21). Identity is a slot: the authority binding verifies a caller's credential (C-B4), the roles slot maps the claims it returns to the game's roles (C-P5), and the base takes the identification at entry and keeps none of it (C-B5.2, C-B5.29). The study reads the likely cases of identity against those clauses (`cases.md`), trades the choices the cases force, each with explicit pros and cons and scores, shows the cases and picks on stubs, and gathers proposed clause text for the chief engineer's sight. It imposes no identity model: what an identity is belongs to the ontology the user brings (glossary, *identity*), and every recommendation here says what the authority binding, the custodian or the game declares, never what every game must use. No contract, `spec/` file, test or glossary entry is changed here; a change is proposed text only.

## Pages

- `cases.md`: the eight cases read against the clauses, each with its verdict and the trade its gaps go to (I1).
- `t1-authorities.md`: T1, several authorities, linking one person's identities, and the stable subject, with proposed C-B4.3 text (I2).
- `t1b-authority-change.md`: a change of authority or of the subject's value during play (I2b).
- `t1c-claims-in-record.md`: T1c, what the record keeps of a verified identity's claims once mapped to roles, with proposed C-B3 and C-B4.4 text (I5c).
- `t2-evidence.md`: T2, what is kept as evidence, a signature over the call, revocation and expiry while a move is queued, and key rotation (I3).
- `t3-agent-principal.md`: T3, how an agent's principal reaches the role check (I4).
- `t4-actuation.md`: T4, the identity an actuation runs under (I4, with I4b's option Q).
- `synthesis.md`: D-4, each case and trade to its pick, the proposed clause text for his sight, the custodian's guide lines, what each pick declares, and the fresh packet's identity item, with the stubs' results and the base departures in section 4 (S).
- `proofs/`: the stubs, a file authority and a GitHub adapter running the picks through the base, with their README and tests; phase 3 proof, not the base (I5, I5b, I5d).
