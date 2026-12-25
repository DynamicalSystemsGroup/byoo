# The chief engineer's directions for the next mission (25 Dec 2026)

Said in chat on 25 Dec 2026, between about 09:00 and 13:43 (New York), and quoted verbatim, in order. They are the input to the next mission's scope: the refactor that brings the codebase into line with the core concepts and makes it generally applicable. The scope is drafted from them and stays a draft until he approves it.

## 1. AICC

> also a minimal process ontology we should have as an example is "ask, ingent, conform, confirm" (AICC) its a modular pattern designed to accomplish alignment between an actor who owns the substance of a record and an actor that owns the form.
>
> the *ask* represents the prompt, solicitation, or UI handling of the inputs of intents by a user (human or machine),
>
> the *ingest* step brings the content into a controlled runtime where it can be operated on
>
> the *conform* step operates on the input to produce candidate persistent records that provably satisfies a predefined set of admissibility criteria.
>
> the *confirm* step produces views from the conformed persisted data, this closes the loop back to ask where it prompts the "user" to accept or revise until they are ready to sign off
>
> this of this as a kind of semantics handshake. this loop is primitive process ontology based on a "model view controller" architecture that can be tailored and reused. any stage in a broader lifecycle can use an AICC loop to get content from a "user" and "project it" onto a domain ontology (or a narrow subset of a domain ontology).
>
> does this fit with what you built? because most of my actual workflows are lifecycle state machine determining what rules are in effect and what tools are allowed. then the actual work performed with in a stage is AICC shaped

## 2. Lifecycle and AICC as building blocks

> i want lifecycle and aicc to be process ontology building blocks supported in this package. i want the byoo codebase to support these two patterns directly and for our example content to use them. these state machine patterns should be easily instantiated with byoo. the similar "drill down" on the domain ontology uses sparql and shacl to limit what can be written or changed as a function of the lifecycle stage, and also as a function of the which step in the AICC loop. this gives us a general purpose way of building blocks for process ontologies and defining coupling rules.
>
> seems like we're getting there but not there yet.
>
> my gut is that we merge what we have but that we have to refactor the code to meet this BEFORE we move to docsite and pypi release.

## 3. The domain is not assumed to be RDF; GDS

> i also want my code to be wrapped in such away that the interface contracts do not assume the domain ontology is rdf based. our examples are RDF based but for example we could have a model that's written in SysML v2 for the domain model and the ingest conform steps operate on textual notation (*.sysml files). we'll need to build out set cases where the conformed representation is RDF, sysml v2, or a relational database, or records in nosql such as mongodb.
>
> the process ontologies should be pydantic should be thin in memory, and we should entirely focus on state and actor based permissions. (this is a GDS model).
>
> my current though remains that i will merge the current version. but your next mission, which we need to scope, is the refactor to bring the codebase into alignment with the core concepts and to ensure its generally applicable: the user brings their own process ontology which defines "the admissible action space" and the domain ontology holds the "statespace"

## 4. Simplicity, tools and dependencies

> we don't need to force it to be pydantic. that came to mind as a familiar tool but we can do research sprints to determine the right tools for this. we want byoo itself to be as simple as possible but no simpler. that means i want you to make sure the refactor isn't a source of bloat. being opinionated about building process ontologies using lifecycle state machines and AICC loops should make the whole thing simpler. use existing libraries where they are trusted dependencies but don't create dependency mess. maintainability, legibility, useability, expressiveness are all part of this. do tradespace studies if/when you need to

## 5. The domain interface and typed errors

> to relax the domain side away from requiring RDF we just need to factor our code so there is a clear interface contract that adds typing for error messages so we can distinguish conformance issues from bugs in the code.

## 6. Several persistence points, affordances, and control

Said at about 10:05 (New York), while reading the draft.

> a domain ontology needs to be able to support more than one persistence point. its possible a lifecycle model will include reading and writing from a git repository, a flexo MMS instance, and one or more databases. that doesn't mean over complicate it. just make sure that domain ontology wrapper encodes what exists. we're thinking in control theoretic terms so any particular surface we're interacting with has its own read, write and execute affordances our system doesn't assume unilateral control of the systems its reading and writing to. its essentially a gds wrapper so we can think of the process ontologies as a means of implementing a control (or coordination system), it allows us to do distributed control according to a specified strategy by exposing a context dependent set of admissible actions and guidance for their use. this means actions are predicated on the users permissions, the cycle stage, and affordances of the systems we're reading from, and writing to. it may be worth looking at more of our gds work on the blockscience blog, especially the content on MAIDs. i am expecting your first step to be a considerable research spike.

## 7. One authority per fact; byoo's state is an observer

Said at about 10:15 (New York), on the draft's "*default: no synchronisation engine between persistence points*".

> we only ever have one authoritive source of truth for any "fact" in our domain ontology. since byoo coordinates across many sites, any synchronization process required needs to become part of the process ontology. where possible we use reference to the authoritive source for any record, as long as we are clear what the authority is for a record then byoo's own state is a cache, or maybe better understood as an observer. since this is a control theoretic system its fine that the concrete byoo model knows that it has an imperfect picture of the world.

## 8. Derived facts

Said between about 10:15 and 10:26, with a private sample case attached (not recorded here); he also asked for the mission to be rewritten fresh once the ACE's understanding is confirmed.

> we allow derived facts in our byoo estimate of the state of the world but in that case the concrete byoo model is the ASOT and its estimate is only as good as its data sources.

## 9. Both blocks loop; no absorbing state

Said between about 10:15 and 10:26, pointing to Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452).

> lifecycle and aicc are the two building blocks. both can be loopy. we are not trying to achieve a final absorbing state so lifecycle type models are not necessarily trying to get to done. you may also want to look at protocols and institutions.

## 10. Protocols over systems byoo does not own; mediation by agreement

Said at about 10:26.

> so you have adequately captured the fact that byoo is designed to create "protocols" in the protocols and institutions sense but it cannot assume the systems being acted on will not be modified by non-byoo mediated systems. we also allow multiple actors to coordinate by "agreeing" (or being forced by organizational policy) to interface with a system via a byoo mediated user interface.

## 11. Pattern test cases; thin byoo, many applications and surfaces

Said at about 10:32, with Hollek, Zargham and Kumar, *Ontology-Based Contextual AI Evaluations (OB-CAIE) Methodology* (arXiv:2610.00529) attached.

> other test cases should include mimicking patterns defined in Ontology based contextual ai evaluation, and my DEER framework and ca/cp paradigm
> https://dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/#framework
>
> as you rightly noted we do this kind of thing a lot. i want to keep byoo as thin as possible but then use it coordinate activities in a wide range of applications on a wide range of surfaces. you will also see how it fits the mission twin work if you look carefully enough

## 12. MCP as a dependency

Said at about 10:34.

> i am okay with byoo relying on model context protocol as a dependency though that's primarily to ensure compatibility with other agentic systems.

## 13. What byoo does not do

Said at about 10:36.

> we're getting there. i think now we should make sure we're clear that byoo doesn't handle the policy making, it provides an implementation of a policy, and it doesn't own the cloud infrastructure or simulations, or any other heavier processes, those vary widely by application and appear as tools that can be called, systems that can be read to our written from in a concrete byoo based application.

## 14. A machine-mediated standard operating procedure

Said at about 10:37.

> another way to think of a byoo model is as machine mediate standard operating procedure. its not just text it actually facilitates the enactment of that SOP

## 15. Metrics as loss functions (the Lyapunov-like value function)

Said at about 10:45.

> i think we're missing metrics that can fill the role of the lyapunov-like value function. we can use tradespaces approach to metrics but unlike tradespace where we need metrics to be normatively coded as bigger is better byoo needs to be able to map metrics to loss functions. these are not assume to be driven to zero permanently and we do expect tradeoffs to emerge. the metrics help us drive the system toward a desired state encoded as a vector of zeros without assuming that is acheivable. this will (like tradespace) require some conditions.

## 16. The metric vector as the third primary attribute

Said at about 10:51.

> i think the metrics vector function of the domain model needs to be a 3rd primary attribute of the concrete class byoo instantiates. it is allowed to be empty. but the key is that its a vector of functions from the statespace (defined by the domain model) to the positive reals. computing or updating that vector happens when the process ontology calls for it. it can also be read from to inform decisions, and probably most importantly a proposed actions consequence on that vectors value can be estimated. some process ontologies may require elementwise improvements or event directional improvement based on inner products. this is precisely how we get back to controls based stability and convergence results even though we support rich statespaces

## 17. Metrics as drop-in oracles, enforced by type

Said at about 11:02.

> zero may be attainable; and is considered desireable but we're not expecting convergence to be sticky. i am not sure how much of the tradespace machinery is reusable its possible we may need to build an adapter if we want to use it. my preferrence is not to encode a direct dependency but rather to develop the statespace to nonnegative real valued vector as typing enforcement. these are still essentially oracles. they can be built with datascience/ML pipeline style interfaces so we don't need to be responsible for how and where they are authored just ensure they can be dropped in

## 18. Prior art surveyed, not depended on; a tool, not a theory paper

Said at about 11:08.

> make sure the past work on ebike and koi are surveyed. also look at the gds foundations paper and the gds-core code. i don't want any of these things to be dependencies but i want to make sure you have an adequate index for prior art and an understanding of the core concepts. this project exists to make all this theory into a thin actionable tool for declaring and enacting SOPs to deliver coordination mechanisms and policies in situ. this is protocols and institutions but not a theory paper

## 19. Additional prior art

Said at about the time of 18.

> why is there data and data mesh architecture: interoperability, cooperation and coregulation also belong in your survey

## 20. Three documents to approve

Said at about 11:09.

> the prior art index should be a seperate document from the mission. and i think you also get a summary of the protocols and institutions / GDS. so we need 3 docs to be approved before we can start mission 2

## 21. The ad hoc instances

Said at about 11:13.

> you can also look through my github and find a ton of ad hoc attempts to do this across lots of domains from social media surfaces to TRL level documentation, to glossaries. you should see the pattern develop in an ad hoc manner constantly. i want all of these to be potentially refactorable as byoo instances. you don't need to do all that refactoring but the more you see that these systems were build then struggled because they were too bespoke, didn't have the legibility, familiarity, ease of use they need

## 22. The operator first

Said at about 11:18. One word, the name of a private proposal, is replaced by a bracket to keep that source private.

> if you look at this through the lens in the digital twin of the organization [proposal] then our focus is on meeting the needs of the operator: command sets objectives to measured and provides authorities, the custodian hosts and secures the system. the operator is focused on generating real world outcomes which this system only represents.

## 23. Three documents, the paradigm and the plan

Said at about 11:23.

> we get 3 documents:
>
> * mission needs to directly address our intents, stakeholders, and what success looks like; per or existing patterns for scopes of work but just large enough that it can be broken down
> * the theory primer
> * the prior art index (redacted as needed)
>
> keep in mind that we will be using our own ai coding paradigm which requires the ACE, the rotating PMs and the task specific performer agents. we will also need a high level plan that starts with appropriate research and design spikes before we start doing heavy refactoring.

## 24. The history, a fourth part

Said at about 11:28. One word naming private proposals is replaced by a bracket.

> last thing which draws on the [proposals]; we need a place to persist event logs so they don't bloat the context of the byoo model.
>
> i would make this a fourth attribute of the base class but since byoo has well defined process ontology, domain ontology and metrics; and its derived from controls the event logs are the persisted trajectory information we just need to express what gets stored and where it gets stored. the "history" it could get huge so we should treat it with existing best practices for big data.

## 25. The history is a logging policy

Said at about 11:29.

> we should not assume we're persisting the full state. this 4th attribute is where a policy about what needs to get logged, how and where is asserted

## 26. A consistency pass; the repository's front doors; the organisation

Said at about 11:32.

> let's doing a consistency, conciseness, correctness pass across the 3 documents. they should cross reference each other. let's also scope a fresh claude.md and readme.md file for the byoo repo to make sure we're on track. and make sure not to lose the coding-agent swarm architecture (though its really more of traditional org with me as product owner, you as product management, the PMs filling a scrumaster like role and the performer agents as specialized hired; everything is built around WP with explicit scopes of work per our skills)

## 27. byoo is the SOP part of a twin

Said at about 11:34.

> byoo is not itself a mission twin it could be a peice of one. its the SOP part

## 28. The SOP is not the log

Said at about 11:35.

> an SOP tells you what to log, when to log, where to log and how to log; but it is not itself the log. make sense?

## 29. The picture: the action arena, guards and guidance, MCP servers, scope

Said at about 11:44.

> give me a picture to contextualize this:
>
> there is a broader action area or theater; within that action arena there are machine systems which you can read from, write to, call tools, etc. a byoo model helps one or more actors adhere to an SOP within that landscape. we assume the SOP itself is a protocol in the protocols and institutions sense, and its provided in order to drive the system into a small error ball in the vector space defined by the metrics (once they are conditioned). the model of the world is incoded in the domain model (statespace), the process ontology uses statemachines to and subsets the admissible actions based on state, and also provides normative guidance for how one should exercise those affordances. MUST and MUST not are admissibility level guards, should, should not, may and may not also appear within in the normative guidance. should and should not through warnings not errors.
>
> byoo models are intended to be concretely instantiated as MCP servers.
>
> command and custodian are named as abstract stakeholders which address the higher level goal setting and policymaking, as well as the provision and security of the relevant software and its production deployment.
>
> we need to make sure we're very clear about what is and is not in scope

## 30. The real world in the picture

Said at about 11:46, on the picture of direction 29.

> the operators have bidirectional arrow with the real world, and the software systems can read and write to the real world insofar as sensors and actuators are provided.

## 31. Sensors and actuators as points of integration

Said at about 11:49, on the redrawn picture.

> close but i think sensors and actuators should be explicit boxes. they can be grey but they are the points of integration. i think they go on the right with the operators and then the real world is tall on the right rather than wide on the bottom

## 32. Sensors and actuators are mediated by the MCP server

Said at about 11:50, on the redrawn picture.

> the sensors and actuators don't write directly to the log they are mediated by the MCP server.

## 33. Outcomes inform command

Said at about 11:51, on the redrawn picture.

> i want a dashed arrow from the real world back to command

## 34. The runtime

Said at about 11:53, on the redrawn picture.

> getting close, the last thing we're missing is the runtime (could be cloud or local but we need a docker image and the hardware it runs on) probably belongs in the left column

## 35. Operators are the primary beneficiaries

Said at about 11:56, on the redrawn picture.

> great now let's give the operators box its own color to ensure it reads as the primary beneficiary. yes the custodian needs to provide and secure the system and command needs to provide the objectives and SOPs but those are backgrounded. here our focus is on making the right way the easy way for an operator, they use the byoo MCP server (collectively) to coordinate on performing "control loop" that regulates the real world

## 36. Abstraction levels

Said at about 12:10, after the review and breakdown were committed.

> abstraction levels:
> byoo (abstract base class for a family of MCP servers that serve the SOP role within an organization)
> a concrete byoo class which is equipped with process ontology, domain ontology, logging rules, and metrics
>
> a concrete instance of a byoo model is a working mcp server which is embedded in a concrete action situation its a data product that can be used to interpret the situation and coordinate operators in furtherance of the goals.
>
> i think we may want another diagram to capture this

## 37. Glossary views upstream, CA/CP reporting downstream: future scope

Said at about 12:18, on the abstraction-levels figure.

> i am not sure the CA/CP and glossary term stuff belongs in this diagram. glossaries insofar as they exist would live in the domain ontology since they serve the same purpose as a data dictionary, they provided a stable view of what the data in the model "means", reducing confusion by saying what these words, concepts, etc mean in this case of this service rather than asserting universal definitions. that is a useful "view" of the system but its not strictly in scope to build views to extract and surface the glossary view; its worth acknowledging and likely future quality of life feature. the reason we cannot do it now is that what kind of model the concrete domain model is. the ca/cp concept is similarly a future quality of life component. its essentially an automated reporting stream that feeds another data product; we should assume we need this system to have to write to another or to be queriable by another. this like the glossary view is out of scope for now but should stay as future scope focused on how other systems get information about the state of the byoo service. in a sense the glossary concepts are "upstream" since the byoo service conditions on them, and the CA/CP process is downstream, its how other systems get briefed info about the byoo service

## 38. The abstraction figure, simplified

Said at about 12:20, with a crop of the figure that leaves out the sibling classes and the second instance.

> i think we just keep this part. the other stuff introduces more complexity to the diagram and i dont think it earns its place.

## 39. Metrics are surrogates; command rescopes them

Said at about 12:32, after the second review was applied.

> let's make sure we understand that the metrics are surrogates for goals in the real world and command has the authority to rescope them

## 40. The custodian level as governed compute; specific SOPs as test cases

Said at about 12:36.

> how we think about the custodian level is described in the governed compute work. there is plenty of material on that spread across writings and git repos. they are expressly out of scope but its still good to be aware of how we think about it. similarly specific SOPs are out of scope for the byoo repo but still provides us test cases and examples.
>
> see this in browser: https://docs.dynamicalsystemsgroup.com/governed-compute/

## 41. Example classes, bring your own, instances in duplicate; families in ML terms; show how to use it

Said at about 12:41.

> there should be a few example concrete classes in this repo but they are examples. people should be able to instantiate them but this is bring your own ontology precisely because users should be able to make their own. concrete classes are instanceable in duplicate. we want to think of this in ML terms as abstract family, concrete families and instances of data products in production.
>
> we're building this software to define the abstract pattern and make it is to define concret classes and then to instantiate and use the services in real life. we need to be able to show how to use it.

## 42. An abstract base class

Said at about 12:47, on the rewritten documents.

> i think we can say its an abstract base class.

## 43. Pattern, not family

Said at about 12:48.

> the word family doesn't seem to add much. maybe say pattern

## 44. No "in machine-learning terms"

Said at about 12:50.

> i don't think we can say "in machine-learning terms" since i don't know if they would say it that way. i am drawing on experience build ML systems in production so i know this abstraction hierarchy works but i tend to be idiosyncratic in my phrasing

## 45. Built for generated documentation, to scientific Python practice

Said at about 12:57.

> i want this to be built in such away that autodocs or make docs type tools would work. that means doc strings and factoring codebase. i prefer to organize my code structure and documentation based on the best practices from the scientific python ecosystem

## 46. MkDocs, as a DSG house style

Said at about 12:59.

> i think i used MkDocs for knowledgecomplex and tradespace. i need to start to establish a house style across DSG repos. if they both use MkDocs use MkDocs

## 47. A phase for architecture and interface contracts

Said at about 13:11.

> i want a phase for pinning down the architecture and interface concracts after research before detailed design

## 48. Role-based access control, a fifth part

Said at about 13:18.

> let's hold a space for role based access control, it sits orthogonal to state based access control. this is a 5th slot in byoo, this allows admissible actions to also depend on the role of the actor. but we'll keep that super simple for now. role based access control is a standard concept and we only need it resolve who can do what. this along with the source of identity for the actor is kept minimalist. future scope expands to support a richer identity and role policy. for now let's look at conforming to standards/interface contracts from existing paradigms. reuse do not invent.

## 49. Identity and roles from an upstream authority, like an oracle

Said at about 13:18.

> this is also oracle based. we dont expect to build first class support for identity and roles, that also needs to come from an upstream authority. however our system needs to be able to check that system for a credential and bind the identity to a role

## 50. Separate checks, loose coupling, a coupling analysis

Said at about 13:29.

> are we clear that state based and role based access control can be evaluated separately and we can enforce that both must permit. we want to avoid strong coupling. i am interested in a coupling analysis across the 5 attributes of the abstract base class that give us a concrete class, and then eventually an instance.

## 51. Less domain coupling; couplings as their own policies

Said at about 13:34.

> can you draw a figure of the dependency structure. i want to minimize the explicit dependence on the domain ontology, my feeling is you over coupled it. there is likely to be some coupling but we want to factor out the coupling into its own policies

## 52. Logging depends on process and domain events

Said at about 13:38.

> logging policy needs to depend on the kinds of events process ontology and domain ontology define so we can say what needs to be logged in terms of what triggers a log and what gets logged when the trigger fires

## 53. Domain–metric, not metric–domain

Said at about 13:43, on the dependency figure.

> i think this should be Domain-metric

## 54. Revisit the mission package after iterations

Said at about 13:43.

> you need to do another broad consistency and drift check. we always need to revisit our mission package after iterations to make sure the whole thing is ready.

## 55. The name, and a minimum viable product

Said at about 16:59, after the ACE explained that `byoo-surface` was the agents' name for the operating surface of the first mission's amendment 3.

> i do not like the name so don't keep it. i think even if we accept it as part of what was delivered in mission-1 the scope of mission-2 reorients towards a minimum viable product i can use to instantiate MCP servers to serve as executable SOPs

## 56. Mission 2 supersedes Mission 1

Said at about 17:01, in answer to whether Mission 2 keeps the first mission's carry-overs (WP6e's runs and the rest of WP7, the four representations, SCAT's behaviour preserved) or cuts them to what the minimum viable product needs.

> mission-2 supercedes mission-1

## 57. A small core; examples that do double duty

Said at about 17:02.

> the core byoo package should be as small and simple as we can make it. the examples serve as double duty: test fixtures and as ways of show how to use byoo
