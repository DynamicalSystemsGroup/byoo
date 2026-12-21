# Planning

Stage: plan. Done by: organiser, participant liaison, event coordinator and facilitator.

!!! tip "Your next step"
    Cluster the people you expect into stakeholders that fit under your cap.

Planning settles who takes part, in which session, who writes the notes and what participants are told, before the first session. Save your event plan as `plan.txt` in your vault folder, outside the page folders. The check does not read it. See [Roles](roles.md).

A **concern** is something a stakeholder cares about. An **affordance** is something a tool or arrangement lets someone do. The [home page](index.md) defines these and the other two node types.

Have a rough list of who might come by role, and the nine choices answered ([Data, rights and consent](data-and-consent.md)). The organiser decides here whether a findings session is promised (choice 9), so the event coordinator can plan it.

## Two kinds of session

Scenarios hear people in a situation, doing things over time. Architectures hear how tools are assembled to give people something to do. Keep the two apart, in separate sessions or halves of one. Take actual and hypothetical apart too: see [Facilitating claim type](facilitate-claim-type.md). A narrative cannot be forced into either bucket. Keep one prompt for each stakeholder in `plan.txt`, in one line: "From where the tutors sit, ..." and a first question. In architecture sessions, stakeholders that pitch nothing still say what concerns a design needs to meet.

## Stakeholders and the cap

The organiser decides the caps and the attribution mode in planning. The setup person writes these settings into `scat.toml`. The caps are the most nodes the vault expects in each layer. The example vault sets 6 stakeholders and 12 of each other layer:

```text
[caps]
stakeholder = 6
concern = 12
affordance = 12
technology = 12
```

A cap is an upper bound, not a target: fewer nodes is better. The stakeholder cap keeps stakeholders large enough that nobody can be picked out. Cluster expected people to fit under it:

1. List who is likely to come, by role, never by name.
2. Group them by shared standpoint, what they look at the world from. Not by size or by who is loudest.
3. If more standpoints appear than the cap allows, widen a stakeholder's description so it holds them.
4. If one identifiable person fills a role, widen the stakeholder around it. A stakeholder of one is a person. Where it is unclear which stakeholder someone belongs to, ask them.

The test of a good stakeholder is a line a member would say of themselves: "From where operators sit, we keep the desk open and the tools safe." A stakeholder beyond the cap gets a warning, never a refusal: link an existing stakeholder, or have the cap raised if the plan allows. 

## Choose the attribution mode

The vault has one **attribution mode**: whether a narrative names the people it is attributed to. The template's line in `scat.toml` is the example's mode:

```text
attribution = "disallowed"
```

| Mode | A narrative | The vault holds |
|---|---|---|
| `required` | names its contributors before it is `done` | a contributor page for each person named |
| `optional` | names its contributors, or none | a contributor page for each person who chose to be named |
| `disallowed` | names no contributor; the Chatham House rule is this mode | no contributor page |

The mode is the same for everyone, and the tools enforce it ([Norms](norms.md#writing-together), [Coding](coding.md#contributor-pages-and-attributed_to)). Changing it later flags pages written under the old one, so choose before telling participants.

## A one-off online discussion

Stage: plan. Done by: event coordinator.

Fix the call link, a shared notes page and the note-taker before you invite. Pick one session kind and claim type. Say the terms as the call opens and paste them at the top of the notes page. A recording is a second set of notes: match its settings to what you said.

## A recurring discussion

Stage: plan. Done by: event coordinator.

The same people return, so set the terms and stakeholders once and restate them briefly each time. Keep one dated notes page per session; tell newcomers the terms first. The caps hold across the whole series, so plan the nodes for all of it.

## An in-person meetup

Stage: plan. Done by: event coordinator.

Plan the room: a table per stakeholder or one circle, a board for what comes up out of turn, and a seat for the note-taker beside the facilitator. Sign in by stakeholder, never by name, unless the mode is `required`. Turn the notes into one file per session within a day.

## A multi-day workshop

Stage: plan. Done by: event coordinator.

Give each kind of session its own block, and actual and hypothetical separate blocks within it. Give every stakeholder a turn in each block, in an order set in the plan. Name a note-taker for each block, so nobody writes through every session. At the end of each day, collect that day's notes, and bring each stakeholder its own accounts the next morning to add to or change.

## State the participation terms, aloud and on the page

Stage: plan. Done by: participant liaison.

Say the terms at the start of every session, and write them on the page the notes go on. They follow from the attribution mode and from your AI answer: if an assistant will read the notes, tell people so. For `disallowed`, the Chatham House rule, the script reads:

```text
Whatever is said here can be used. Nobody is named, and
nobody is quoted by name. The notes say which stakeholder an
account comes from, never who gave it. A stakeholder never
stands for one person.
```

In `required` mode, tell participants that each account is written down with the name of the person who gave it:

```text
Whatever is said here can be used. Each account is written
down with the name of the person who gave it, and the notes
also say which stakeholder it comes from. A stakeholder never
stands for one person.
```

In `optional` mode, tell them that a name goes with an account only if its giver wants it:

```text
Whatever is said here can be used. If you want your name
with what you say, tell the note-taker, and it is written
with the account. If you say nothing, the account has no
name, only the stakeholder it comes from. A stakeholder never
stands for one person.
```

Also tell participants: the notes become pages in a private vault, and each stakeholder gets its page to add to or change; anything can stay in the room; accounts can differ, and the differences are written down, not settled.

## Who takes field notes

Name a note-taker for every session, someone other than the facilitator. [Narratives](narratives.md#where-the-notes-live) says how the notes are kept.

## Where next

- [Capture](capture/index.md): [Narratives](narratives.md), [scenarios](facilitate-scenarios.md), [architectures](facilitate-architectures.md), [claim type](facilitate-claim-type.md).
- [Coding](coding.md), after the session.
