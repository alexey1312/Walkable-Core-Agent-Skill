------------------------------- MODULE Outbox -------------------------------
(* One device, one server and a restart of the app. The person wants one order.
   The server drops a request with a key that it knows.
   Question: must the device save the key on the disk before it sends the request? *)
EXTENDS Naturals, FiniteSets

CONSTANTS
    SavesKey,     \* FALSE: the key is only in the memory of the app
    MaxRestarts,  \* a limit, because TLC needs a finite number of states
    MaxTries

VARIABLES
    phase,     \* "idle", "sending" or "done": the memory of the app
    key,       \* the key in the memory, 0 for none
    disk,      \* the key on the disk, 0 for none
    network,   \* the keys of the requests that are on the way
    orders,    \* the keys of the orders on the server
    tries, restarts
vars == <<phase, key, disk, network, orders, tries, restarts>>

Init ==
    /\ phase = "idle" /\ key = 0 /\ disk = 0
    /\ network = {} /\ orders = {}
    /\ tries = 0 /\ restarts = 0

(* The person presses the button. A known key is used again. *)
Confirm ==
    /\ phase = "idle"
    /\ tries < MaxTries
    /\ tries' = tries + 1
    /\ phase' = "sending"
    /\ key' = IF key # 0 THEN key ELSE IF disk # 0 THEN disk ELSE tries + 1
    /\ disk' = IF SavesKey THEN key' ELSE disk
    /\ network' = network \cup {key'}
    /\ UNCHANGED <<orders, restarts>>

ServerAccepts(k) ==
    /\ network' = network \ {k}
    /\ orders' = orders \cup {k}
    /\ UNCHANGED <<phase, key, disk, tries, restarts>>

AnswerArrives ==
    /\ phase = "sending"
    /\ key \in orders
    /\ phase' = "done"
    /\ disk' = 0
    /\ UNCHANGED <<key, network, orders, tries, restarts>>

(* A timeout. The request can still arrive at the server. *)
NoAnswer ==
    /\ phase = "sending"
    /\ phase' = "idle"
    /\ UNCHANGED <<key, disk, network, orders, tries, restarts>>

(* The system stops the app. The memory is empty, and the disk stays. *)
Restart ==
    /\ phase # "done"
    /\ restarts < MaxRestarts
    /\ restarts' = restarts + 1
    /\ phase' = "idle"
    /\ key' = 0
    /\ UNCHANGED <<disk, network, orders, tries>>

(* The end is not a deadlock. *)
Finished ==
    /\ phase = "done" \/ tries = MaxTries
    /\ UNCHANGED vars

Next ==
    \/ Confirm
    \/ \E k \in network : ServerAccepts(k)
    \/ AnswerArrives
    \/ NoAnswer
    \/ Restart
    \/ Finished

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
OneOrder == Cardinality(orders) <= 1

(* A goal: TLC must report a violation. *)
NeverDone == phase # "done"
=============================================================================
