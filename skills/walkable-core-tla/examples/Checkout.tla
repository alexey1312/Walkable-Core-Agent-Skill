------------------------------ MODULE Checkout ------------------------------
(* The screen that sends one order: the same bug as in the code examples.
   This is a model. TLC does not read the application code.

   Action            Code
   Open(o)           update, message "open"
   Confirm           update, action "confirm"
   Cancel            update, action "cancel"
   Answer(r, a)      update, message "answer"
   ServerAccepts(r)  no code of the app: the server takes the order *)
EXTENDS Naturals, Sequences

CONSTANT Fixed  \* FALSE: a new order replaces an order that the app sends

VARIABLES order, isSending, notice, requests, isSilent
vars == <<order, isSending, notice, requests, isSilent>>

Orders == {"A", "B"}
None == "none"

Init ==
    /\ order = None
    /\ isSending = FALSE
    /\ notice = None
    /\ requests = <<>>  \* each request: isAccepted by the server, isHeard by the app
    /\ isSilent = FALSE

ServerAccepts(r) ==
    /\ ~requests[r].isAccepted
    /\ requests' = [requests EXCEPT ![r].isAccepted = TRUE]
    /\ UNCHANGED <<order, isSending, notice, isSilent>>

Without(r) == SubSeq(requests, 1, r - 1) \o SubSeq(requests, r + 1, Len(requests))

Answer(r, a) ==
    /\ requests[r].isHeard
    /\ a = "accepted" => requests[r].isAccepted
    /\ a = "rejected" => ~requests[r].isAccepted
    /\ requests' = Without(r)
    /\ order' = IF a = "accepted" THEN None ELSE order
    /\ isSending' = FALSE
    /\ notice' = CASE a = "accepted" -> "sent"
                   [] a = "rejected" -> "rejected"
                   [] OTHER -> "unknown"
    /\ isSilent' = (isSilent \/ (requests[r].isAccepted /\ notice' = "rejected"))

Open(o) ==
    /\ order # o
    /\ ~(Fixed /\ isSending)
    /\ order' = o
    /\ isSending' = FALSE
    /\ notice' = None
    \* A cancel ends the wait of the app. It does not stop the server.
    /\ requests' = [r \in DOMAIN requests |-> [requests[r] EXCEPT !.isHeard = FALSE]]
    /\ UNCHANGED isSilent

Confirm ==
    /\ order # None
    /\ ~isSending
    /\ isSending' = TRUE
    /\ notice' = None
    /\ requests' = Append(requests, [isAccepted |-> FALSE, isHeard |-> TRUE])
    /\ UNCHANGED <<order, isSilent>>

Cancel ==
    /\ ~isSending
    /\ order' = None
    /\ notice' = None
    /\ UNCHANGED <<isSending, requests, isSilent>>

Next ==
    \/ \E r \in DOMAIN requests : ServerAccepts(r)
    \/ \E r \in DOMAIN requests, a \in {"accepted", "rejected", "no answer"} : Answer(r, a)
    \/ \E o \in Orders : Open(o)
    \/ Confirm
    \/ Cancel

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
NoLostOrder ==
    /\ ~isSilent
    /\ \A r \in DOMAIN requests : requests[r].isAccepted => requests[r].isHeard

HeardRequests == {r \in DOMAIN requests : requests[r].isHeard}
OneRequest == \A r, s \in HeardRequests : r = s

(* Goals. Check each one as an invariant: TLC must report a violation.
   If it does not, no state reaches the goal, and the rules above prove nothing. *)
NeverSent == notice # "sent"
NeverWarned == notice # "unknown"
=============================================================================
