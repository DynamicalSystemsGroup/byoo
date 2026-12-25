# Mission amendment 4: delivered ready to use

Drafted by the ACE from the chief engineer's direction of Mon 21 Dec 2026, 19:27 (quoted in `MISSION-decisions.md`), **in force from that direction**: "scope comes from \"what will it take to accomplish this mission\" process, and the remaining is what has yet to be completed. when we hit 0 remaining i start trying to use the tool. that means you need to deliver it with onboarding materials and documentations. plus recommended future work. once i am able to use it confidently myself i will want to publish the package on pypi"

## The change

Zero remaining packages is the moment the chief engineer starts using byoo. So the mission delivers more than working code. It delivers what a first user needs:

- **Onboarding:**
  - a getting-started path for each process kind (heavy, light, agentic);
  - setting up an instance hosted or locally;
  - a first data product end to end;
  - bringing your own process or domain ontology.
- **Documentation:**
  - a user guide to the operating surface (MCP and command line);
  - a reference generated from the surface's declarations;
  - an author's guide to writing a process or domain ontology against the contracts;
  - an operator's guide to hosting and collective use.

  The architecture note (D-7) stays the account at the level of logic; these documents are for people using byoo.
- **Recommended future work:**
  - a ranked record of what the mission found but did not build: the routed candidates, the amendment candidates (AC-n), the needs raised by WP6 and WP6b, and the user-testing findings set aside;
  - for each, why it matters, a rough size, and what it depends on.
- **Release readiness, not release.** The package builds and installs cleanly, its metadata and licences are complete, and the steps to publish on PyPI are written down. **Publishing stays the chief engineer's act**, once he uses byoo confidently.

## What it changes in `MISSION.md`

| Where | Now | Amended |
|---|---|---|
| new G9 | none | **Ready to use.** byoo is delivered with onboarding, documentation for users, authors and operators, recommended future work, and a package ready to publish |
| new D-12 | none | **Onboarding and documentation**: the getting-started paths, the user guide, the generated reference, the author's guide and the operator's guide |
| new D-13 | none | **Recommended future work**: the ranked record above |
| new R-16 | none | A first user reaches a working data product by following the onboarding alone (checked in WP6e's user-testing loop, which gains this scenario); the documentation covers every operation of the surface and every contract element an author needs; the package builds, installs in a clean environment and passes its checks; every bundled licence is present |
| Non-goals | "Performance work and publishing packages ..." | Publishing stays out of the mission; release readiness is in |
| Good enough | R-1 to R-15; D-1 to D-11 | R-1 to R-16; D-1 to D-13 |

## Plan

- **A new package, WP8 (onboarding, documentation and release readiness).** It is drafted alongside WP6f. Its onboarding lands before WP6e's last pass, so that pass tests it, and WP8 finishes after WP6e, documenting the surface as user testing left it.
- **WP7's close gains D-13**, the recommended future work.
- **Scope rises from 19 to 20.** Under the ACE's mandate to add packages justified by mission fulfilment (`MISSION-decisions.md`), WP8 is justified by G9: without it, zero remaining would not mean ready to use.

## Points found while drafting (for the release, not now)

- The name `byoo` is free on PyPI (checked Mon 21 Dec 2026, 19:27).
- `packages/scat-tools/` has **no licence file**. scat-tools must carry a licence before byoo can ship SCAT's entry, or SCAT's entry must stay outside the published package. That is the chief engineer's call, as scat-tools' owner, before publishing.
- The ANT entry ships ant-rdf data under CC0 and CC-BY-4.0. Its notices must travel with the package.
