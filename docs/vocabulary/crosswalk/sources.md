# Source check for the crosswalk

Checked 27 Dec 2026, so that the crosswalk neither misquotes nor miscites. Each field concept in `crosswalk.ttl` carries its full citation in `dct:source`. Scope notes are byoo's paraphrases, never quotations.

## How each source was checked

| Status | Sources | What was done |
|---|---|---|
| **Read** | Gruber 2009; Zargham and Ben-Meir 2025; Ostrom 2005 (chapters 1, 2 and 5); Sutton and Barto 2018 (chapters 1 and 3); the MCP specification, version 2026-07-28; the BlockScience post of 10 June 2025; OWL 2 overview; Leveson and Thomas, *STPA Handbook* 2018; Sontag 1998 (definitions 3.1.6 and 3.2.1); the Agent Skills specification (agentskills.io) | Paraphrases checked against the text |
| **Bibliography confirmed, text not read** | North 1990; Ostrom 1990; Ostrom, Gardner and Walker 1994; Crawford and Ostrom 1995; Jensen and Meckling 1976; Khalil 2002; Ljung 1999; Wiener 1948; Leveson 2011; Marden and Shamma 2018; Zargham and Shorish 2022 (abstract only); Clarke and Primo 2012; Gibbard 1973; Turing 1939; Barr et al. 2015; Kleene 1952 (title and year via Open Library) | Authors, year, title and publisher confirmed (Crossref, publisher pages, catalogues). Leveson's terms checked against the *STPA Handbook* instead. North's and Crawford and Ostrom's senses checked through the quotations in Zargham and Ben-Meir. |
| **Read** | SEBoK v2.14 (released 18 May 2026): the eleven glossary articles cited | Read in the v2.14 PDF export, because sebokwiki.org refuses automated browsers. Each paraphrase checked against the glossary definition and the standard it cites (ISO/IEC/IEEE 15288, 24765, ISO 9000, the INCOSE handbook, Ashby 1956). |
| **Read in previews and public pages** | ISO/IEC 24760-1:2025 (3rd ed.; the 2019 edition was withdrawn on 16 Sep 2025); ISO/IEC 29115:2013 (abstract); NIST SP 800-63-4 (2025); ToIP Main Glossary v1.0 PRD01 (2025) and Technology Architecture V1.0 PRD02 (2024, background); W3C DIDs v1.0 (2022, background) and Verifiable Credentials v2.0 (2025) | 24760-1 terms read in publisher previews of the 2025 edition and its FDIS (iso.org refused automated access); 29115's four levels confirmed from its abstract only; the rest read directly. Standards a component may meet, never dependencies. |
| **Bibliography confirmed, text not read** | Hart 1961; Buchanan and Tullock 1962; Mesarovic, Macko and Takahara 1970 (titles, authors and years via Open Library); Suchman 1995; Schneider, Nabben, Tamari and Zargham 2025 (via Crossref); Capano and Woo 2017; von Foerster 2003; Strathern 1997 (via Crossref; Goodhart 1975 is cited through her); Simon 1956; Monderer and Shapley 1996 (via Crossref); Ashby 1956; Beer 1972 | Constitutional theory and legitimacy, added light. Hart's secondary rules are standard; the chief engineer may point to further sources |
| **Read** | Zargham and Nabben 2023 and Alston 2022, MIT Computational Law Report (no DOIs shown) | Read in full; the governance surface, the constitutional archetype, ex-ante and ex-post governance, and systems within and alongside systems are taken from them |
| **Read** | SEBoK v2.14: Requirement and Acceptance Criteria (glossary), Measurement (on MOEs, MOPs and TPMs), Human Systems Integration (on MOEs), Enterprise Systems Engineering Background (note on satisficing); the SysML v2 release's VerificationCases library and training examples | Read in the PDF export and in the release files; requirements, verification cases and satisficing added to harden the envelope |
| **Bibliography confirmed, text not read** | von Neumann and Morgenstern 1944; Åström and Murray 2008 (titles, authors, years and publishers via Open Library, 27 Dec 2026) | Cited for strategy and the control law, which match byoo's *policy* closely |
| **Common usage** | public policy, turn, world model (AI), trace, alignment, glass-box testing, flight envelope, governance (institutional analysis), recognition (international law), permissionless (blockchain networks), memoryless (control and probability), oracle query, blockchain oracle, database query | No single source; not checked |

## What the check changed

- **Unsafe control action:** the four types corrected to the *STPA Handbook*'s list (not provided; provided; too early, too late or out of order; applied too long or stopped too soon).
- **MCP session:** MCP is stateless from version 2026-07-28, so a byoo session belongs to the game, not the protocol. The glossary's *session* entry no longer mentions MCP; this note lives in the crosswalk.
- **Agent:** the principal–agent framing is the BlockScience post's own; byoo takes the same view rather than adding it.
- **Participant (Ostrom):** an individual, or a team or organisation acting as one; not "human or not".
- **Rules-in-use (Ostrom):** rules people actually follow, not behaviour itself.
- **Controllability (Sontag):** any state can be steered to any other.
- **OWL:** written in OWL, with RDF/XML as its required exchange syntax, not "in RDF".
- **Governance:** no definition found in Ostrom 1990, so it is cited as common usage.
- **SEBoK:** enabling system ("not necessarily" contributing directly to operation), mission (a top-level function, not a purpose) and integration (combining elements into configurations) corrected. Configuration management is marked broader than byoo's revision. Validation regains "in the intended operational environment". Stakeholder becomes a close match, since byoo's sense, anyone the game affects, is Freeman's, one of SEBoK's four.
- Smaller refinements: hazard ("or set of conditions"), safety constraint ("system-level"), institution (Crawford and Ostrom's fuller sense).
