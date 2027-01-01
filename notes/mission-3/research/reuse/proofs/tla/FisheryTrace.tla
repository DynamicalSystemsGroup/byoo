---------------------------- MODULE FisheryTrace ----------------------------
(***************************************************************************)
(* The base's run of the fixed sequence, checked against Fishery step by   *)
(* step (trace validation).  The lines are what                            *)
(* ../hypothesis/fishery_machine.py writes from spec/'s outcomes, which it *)
(* compares with this file: each receipt, each request, and each batch's   *)
(* close with its outcome (the decision, the reply's move state, the       *)
(* resolution index n and the catch).  A line no step of Fishery matches   *)
(* leaves TLC in a deadlock, reported with the lines matched before it.    *)
(***************************************************************************)
EXTENDS Fishery

VARIABLE matched   \* the lines matched

TReq(a, h, i) == [op |-> "req", act |-> a, haul |-> h, id |-> i, says |-> "-",
                  how |-> "-", dec |-> "-", ret |-> "-", n |-> 0, catch |-> 0]
TRcpt(i, s) == [op |-> "rcpt", act |-> "-", haul |-> 0, id |-> i, says |-> s,
                how |-> "-", dec |-> "-", ret |-> "-", n |-> 0, catch |-> 0]
TClose(w, d, r, n, c) == [op |-> "close", act |-> "-", haul |-> 0, id |-> "-", says |-> "-",
                          how |-> w, dec |-> d, ret |-> r, n |-> n, catch |-> c]

Trace == <<
  TReq("open", 0, "none"),
  TClose("applied", "admitted", "applied", 0, 0),
  TReq("harvest", 4, "h1"),
  TClose("queued", "admitted", "queued", 1, 0),
  TRcpt("h1", "deferred"),
  TReq("harvest", 4, "h1"),
  TClose("applied", "admitted", "queued", 2, 0),
  TRcpt("h1", "mismatch"),
  TReq("harvest", 3, "h2"),
  TClose("applied", "admitted", "applied", 3, 3),
  TReq("harvest", 4, "none"),
  TClose("stale", "admitted", "stale", 4, 3),
  TReq("harvest", 4, "none"),
  TClose("applied", "admitted", "applied", 5, 7),
  TReq("harvest", 4, "none"),
  TClose("applied", "refused", "-", 6, 7),
  TRcpt("h9", "done"),
  TReq("harvest", 3, "none"),
  TClose("applied", "admitted", "applied", 7, 10),
  TReq("harvest", 1, "none"),
  TClose("applied", "refused", "-", 8, 10),
  TReq("harvest", 4, "h1"),
  TClose("applied", "admitted", "queued", 9, 10)
>>

At(i) == IF i \in Ids THEN st.spent[i] ELSE 0   \* a receipt's key, as an index
Resolved(q) == Len(SelectSeq(q, IsReq)) - 1     \* the base's n: requests, not signals

Line(l) ==
  IF l.op = "req" THEN RecvReq(l.act, l.haul, l.id)
  ELSE IF l.op = "rcpt" THEN RecvRcpt(At(l.id), l.says)
  ELSE /\ CloseWith([p \in 1..Len(Batch) |-> l.how])
       /\ st'.dec[Len(st'.seq)] = l.dec
       /\ st'.ret[Len(st'.seq)] = l.ret
       /\ Resolved(st'.seq) = l.n
       /\ st'.catch = l.catch

TraceInit == Init /\ crit = "null" /\ matched = 0
TraceNext == \/ matched < Len(Trace) /\ Line(Trace[matched + 1]) /\ matched' = matched + 1
             \/ matched = Len(Trace) /\ UNCHANGED <<vars, matched>>
=============================================================================
