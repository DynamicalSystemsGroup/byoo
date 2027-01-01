------------------------------ MODULE Fishery ------------------------------
(***************************************************************************)
(* The fishery on the sequencing engine, bounded for TLC.  One case, the   *)
(* bay, and one actor, the warden.  It states the decision and             *)
(* move machines (C-B5.25), identities (C-B5.26, E-9), the pool, batches,  *)
(* sequence indices and chains (E-2 to E-7, C-B5.29, C-B5.31 to C-B5.34,  *)
(* C-B3.8; C-P4.8's null and its time criterion), and an execute's bound   *)
(* (C-B2.6).  The fishery declares no execute: "survey" is this            *)
(* specification's own, to state the bound.  The stock is left out: both  *)
(* gauges always sight fish.  As in spec/'s emulated world, a queued       *)
(* harvest's done receipt settles its move and writes no catch.            *)
(***************************************************************************)
EXTENDS Integers, Sequences, FiniteSets

CONSTANTS Quota, Hauls, Ids, NoId, Criteria, BatchWait, JobBound,
          MaxItems, ArriveBy

ClockMax == ArriveBy + 2 * BatchWait + JobBound
Outcomes == {"applied", "queued", "stale"}   \* a write's path at actuation
Says == {"done", "mismatch", "deferred"}
Chains == {"bay", "none"}                    \* the case's chain; no case's

VARIABLES crit,   \* the ledger slot's batch criterion: "null" or "time"
          pool,   \* items received and waiting, in arrival order (E-3)
          st,     \* the engine's state: the sequence and what it fixed
          clock,  \* the base's clock
          first,  \* the clock at the open batch's first item; -1 if none
          rcvd    \* items received from callers, to bound the state space
vars == <<crit, pool, st, clock, first, rcvd>>

Item(k, a, h, i, x, s) ==
  [kind |-> k, act |-> a, haul |-> h, id |-> i, at |-> x, says |-> s]
IsReq(it) == it.kind = "req"
IsSig(it) == it.kind # "req"
Max(S) == CHOOSE m \in S : \A y \in S : y <= m
Min(S) == CHOOSE m \in S : \A y \in S : m <= y
RECURSIVE SeqOf(_)
SeqOf(S) == IF S = {} THEN << >>
            ELSE LET x == CHOOSE y \in S : TRUE IN <<x>> \o SeqOf(S \ {x})

Init ==
  /\ crit \in Criteria
  /\ pool = << >> /\ clock = 0 /\ first = -1 /\ rcvd = 0
  /\ st = [seq |-> << >>, bat |-> << >>, dec |-> << >>, mst |-> << >>,
           ret |-> << >>, nb |-> 0, catch |-> 0, opened |-> FALSE,
           spent |-> [i \in Ids |-> 0], taken |-> [i \in Ids |-> -1],
           answered |-> [i \in Ids |-> FALSE], held |-> [i \in Ids |-> "none"],
           head |-> [c \in Chains |-> 0], links |-> << >>]

(* An entry in chain c, linked from the chain's head (C-B3.8). *)
Link(s, c) == [s EXCEPT !.links = Append(@, [chain |-> c, pred |-> s.head[c]]),
                        !.head[c] = Len(s.links) + 1]

(* An item fixed at the next index, in the open batch, with its decision,  *)
(* its move's state and the reply's move state (E-6, C-B5.33).             *)
Fix(s, it, d, m, r) ==
  Link([s EXCEPT !.seq = Append(@, it), !.bat = Append(@, s.nb),
                 !.dec = Append(@, d), !.mst = Append(@, m),
                 !.ret = Append(@, r)], "bay")

(* A request at its index (E-8 to E-10): a repeat makes no move and       *)
(* replies with the first move's state; otherwise it is decided against   *)
(* the state the previous index left (the null, C-P4.13).                 *)
Decide(s, it, how) ==
  IF it.id # NoId /\ s.spent[it.id] > 0
  THEN Fix(s, it, "admitted", "-", s.mst[s.spent[it.id]])
  ELSE LET ix == Len(s.seq) + 1
           ok == IF it.act = "open" THEN ~s.opened
                 ELSE IF it.act = "harvest"
                      THEN s.opened /\ s.catch + it.haul <= Quota
                      ELSE s.opened
           m  == IF it.act = "survey" THEN "applied" ELSE how
           s1 == IF m = "applied" /\ it.act = "harvest"
                 THEN [s EXCEPT !.catch = @ + it.haul]
                 ELSE IF m = "applied" /\ it.act = "open"
                      THEN [s EXCEPT !.opened = TRUE] ELSE s
           s2 == IF it.id # NoId THEN [s1 EXCEPT !.spent[it.id] = ix] ELSE s1
           s3 == IF it.act = "survey" /\ it.id # NoId
                 THEN [s2 EXCEPT !.taken[it.id] = clock] ELSE s2
       IN IF ok THEN Fix(s3, it, "admitted", m, m)
          ELSE Fix(s, it, "refused", "-", "-")

(* One item at its index: a receipt settles the queued move it names       *)
(* (C-B5.27); an answer or a cannot be determined is held under its        *)
(* identity, unless one is held already (C-B5.34); a request is decided.   *)
Step(s, it, how) ==
  IF it.kind = "rcpt"
  THEN IF it.at \in 1..Len(s.seq) /\ s.mst[it.at] = "queued"
       THEN Fix([s EXCEPT
                 !.mst[it.at] = IF it.says = "done" THEN "applied"
                                ELSE IF it.says = "mismatch" THEN "stale"
                                ELSE "queued",
                 !.opened = @ \/ (it.says = "done" /\ s.seq[it.at].act = "open")],
                it, "-", "-", "-")
       ELSE Fix(s, it, "-", "-", "-")
  ELSE IF IsSig(it)
  THEN Fix(IF s.held[it.id] = "none" THEN [s EXCEPT !.held[it.id] = it.kind]
           ELSE s, it, "-", "-", "-")
  ELSE Decide(s, it, how)

RECURSIVE Run(_, _, _)
Run(s, b, f) == IF b = << >> THEN s
                ELSE Run(Step(s, Head(b), Head(f)), Tail(b), Tail(f))

(* E-4, E-5: the null closes a batch at each request, with the signals     *)
(* before it; the time criterion closes the whole pool BatchWait after its *)
(* first item.  Signals come before requests, each in arrival order.       *)
Batch == IF crit = "null"
         THEN SubSeq(pool, 1, Min({p \in 1..Len(pool) : IsReq(pool[p])}))
         ELSE pool
CanClose == /\ pool # << >>
            /\ IF crit = "null" THEN \E p \in 1..Len(pool) : IsReq(pool[p])
               ELSE clock - first >= BatchWait
Ordered(b) == SelectSeq(b, IsSig) \o SelectSeq(b, IsReq)

CloseWith(f) ==
  /\ CanClose
  /\ st' = Run([st EXCEPT !.nb = @ + 1], Ordered(Batch), f)
  /\ pool' = SubSeq(pool, Len(Batch) + 1, Len(pool))
  /\ first' = IF Len(pool) = Len(Batch) THEN -1 ELSE clock
  /\ UNCHANGED <<crit, clock, rcvd>>
Close == CanClose /\ \E f \in [1..Len(Batch) -> Outcomes] : CloseWith(f)

Arrive(it) == /\ pool' = Append(pool, it)
              /\ first' = IF pool = << >> THEN clock ELSE first

(* E-1, E-2: a harvest asking no fish fails intake's form and is refused  *)
(* at entry: no index, its event linked in the chain of no case (C-B5.29). *)
RecvReq(a, h, i) ==
  /\ rcvd < MaxItems /\ clock <= ArriveBy /\ rcvd' = rcvd + 1
  /\ IF a = "harvest" /\ h = 0
     THEN st' = Link(st, "none") /\ UNCHANGED <<pool, first>>
     ELSE Arrive(Item("req", a, h, i, 0, "-")) /\ UNCHANGED st
  /\ UNCHANGED <<crit, clock>>

RecvRcpt(x, s) ==
  /\ rcvd < MaxItems /\ clock <= ArriveBy /\ rcvd' = rcvd + 1
  /\ Arrive(Item("rcpt", "-", 0, NoId, x, s))
  /\ UNCHANGED <<crit, clock, st>>

(* The oracle answers a survey taken, before or after its bound.          *)
Answer(i) ==
  /\ st.taken[i] >= 0 /\ ~st.answered[i] /\ clock + BatchWait <= ClockMax
  /\ st' = [st EXCEPT !.answered[i] = TRUE]
  /\ Arrive(Item("answer", "-", 0, i, 0, "-"))
  /\ UNCHANGED <<crit, clock, rcvd>>

(* The clock moves only once no batch is due to close (C-B5.31).  At a    *)
(* survey's bound, with no answer given, the base enters cannot be        *)
(* determined, a signal that passes no entry check (C-B2.6, C-B5.34).     *)
Due(i) == ~st.answered[i] /\ st.taken[i] >= 0 /\ st.taken[i] + JobBound = clock + 1
Tick ==
  /\ clock < ClockMax /\ ~CanClose
  /\ clock' = clock + 1
  /\ LET due == {i \in Ids : Due(i)}
         cbd == [p \in 1..Cardinality(due) |-> Item("cbd", "-", 0, SeqOf(due)[p], 0, "-")]
     IN /\ pool' = IF due = {} THEN pool ELSE pool \o cbd
        /\ first' = IF pool = << >> /\ due # {} THEN clock + 1 ELSE first
  /\ UNCHANGED <<crit, st, rcvd>>

Next ==
  \/ Close \/ Tick
  \/ RecvReq("open", 0, NoId)
  \/ \E i \in Ids : RecvReq("survey", 0, i) \/ Answer(i)
  \/ \E h \in Hauls, i \in Ids \cup {NoId} : RecvReq("harvest", h, i)
  \/ RecvRcpt(0, "done")
  \/ \E x \in 1..Len(st.seq), s \in Says : st.mst[x] = "queued" /\ RecvRcpt(x, s)

Spec == Init /\ [][Next]_vars /\ WF_vars(Close) /\ WF_vars(Tick)

---------------------------------------------------------------------------
(* Safety: invariants.                                                     *)
Idx == 1..Len(st.seq)
Prev(e, c) == LET b == {d \in 1..(e - 1) : st.links[d].chain = c}
              IN IF b = {} THEN 0 ELSE Max(b)
ChainLinks ==   \* C-B3.8: each entry links to the one before in its chain
  /\ \A e \in 1..Len(st.links) : st.links[e].pred = Prev(e, st.links[e].chain)
  /\ \A c \in Chains : st.head[c] = Prev(Len(st.links) + 1, c)
SignalsFirst ==   \* C-B5.32: in each batch every signal precedes every request
  \A x, y \in Idx : (st.bat[x] = st.bat[y] /\ IsReq(st.seq[x]) /\ IsSig(st.seq[y])) => y < x
NullBatch ==   \* C-B5.31's null: one request per batch, after its signals
  crit = "null" => \A x, y \in Idx : (st.bat[x] = st.bat[y] /\ IsReq(st.seq[x]) /\ y # x) => y < x
BatchesGrow == \A x \in 1..(Len(st.seq) - 1) : st.bat[x] <= st.bat[x + 1]
RefusedNoMove == \A x \in Idx : st.dec[x] = "refused" => st.mst[x] = "-"
Admitted(i) == {x \in Idx : IsReq(st.seq[x]) /\ st.seq[x].id = i /\ st.dec[x] = "admitted"}
SpentByFirst ==   \* C-B5.26, E-9: the first admitted move spends; a repeat makes no move
  \A i \in Ids : st.spent[i] > 0 =>
     /\ st.dec[st.spent[i]] = "admitted" /\ st.mst[st.spent[i]] # "-"
     /\ \A x \in Admitted(i) \ {st.spent[i]} : x > st.spent[i] /\ st.mst[x] = "-"
(* Not checked: overcatch through a queued harvest later settled done.   *)
(* The emulated world writes no catch for it and this specification      *)
(* follows it, so the quota holds on that path by construction.          *)
QuotaKept == st.catch <= Quota   \* the metric overcatch in its range
Entered(i) == \/ \E x \in Idx : st.seq[x].kind = "cbd" /\ st.seq[x].id = i
              \/ \E p \in 1..Len(pool) : pool[p].kind = "cbd" /\ pool[p].id = i
BoundKept ==   \* C-B2.6, over the clock: at the bound an answer or cannot be determined
  \A i \in Ids : (st.taken[i] >= 0 /\ clock >= st.taken[i] + JobBound)
                   => (st.answered[i] \/ Entered(i))

(* Safety: properties of steps.                                            *)
IndicesGrow ==   \* E-6, C-B5.33: never undone, moved or given again
  [][/\ Len(st'.seq) >= Len(st.seq)
     /\ SubSeq(st'.seq, 1, Len(st.seq)) = st.seq
     /\ SubSeq(st'.bat, 1, Len(st.seq)) = st.bat]_vars
MovesFinal ==   \* C-B5.25: only a queued move changes, to applied or stale
  [][\A x \in Idx : st'.mst[x] # st.mst[x] =>
       (st.mst[x] = "queued" /\ st'.mst[x] \in {"applied", "stale"})]_vars
HeldOnce ==   \* C-B5.34: a later answer is recorded and held for no one
  [][\A i \in Ids : st.held[i] # "none" => st'.held[i] = st.held[i]]_vars

(* Liveness, under fair batch closing: under the time criterion each      *)
(* survey taken is answered or cannot be determined.  Under the null a    *)
(* signal waits for the next request (C-B5.31), so it is not claimed.     *)
AnswerHeld == \A i \in Ids : (crit = "time" /\ st.taken[i] >= 0) ~> (st.held[i] # "none")
=============================================================================
