// The screen that sends one order. This file is the code under test, not a model of it.
enum class Order { A, B }

/** What the app knows after a request. After NONE, the server can have the order. */
enum class Answer(val label: String) { ACCEPTED("accepted"), REJECTED("rejected"), NONE("no answer") }

/** UNKNOWN warns the person: the server can have the order. */
enum class Notice { SENT, REJECTED, UNKNOWN }

data class State(val order: Order? = null, val isSending: Boolean = false, val notice: Notice? = null)

sealed interface Event

/** What a person does. */
enum class Action : Event { CONFIRM, CANCEL }

/** What the app receives: an answer, or a request from a different screen or a link. */
sealed interface Message : Event {
    data class Open(val order: Order) : Message
    data class Answered(val answer: Answer) : Message
}

/** Work that the runtime does after the state change. The function is opaque: a test sees only the identifier. */
sealed interface Effect {
    class Run(val id: String, val work: suspend () -> Message) : Effect
    data class Cancel(val id: String) : Effect
}

enum class Version { BUGGY, FIXED }

class Checkout(private val version: Version, private val send: suspend (Order) -> Answer = { Answer.NONE }) {
    /** The only function that changes the state. */
    fun update(state: State, event: Event): Pair<State, List<Effect>> = when (event) {
        is Message.Open -> when {
            state.order == event.order -> state to emptyList()
            // The server can have the order already. A cancel stops only the wait for the answer.
            version == Version.FIXED && state.isSending -> state to emptyList()
            else -> State(order = event.order) to listOf(Effect.Cancel("send"))
        }
        Action.CONFIRM -> {
            val order = state.order
            if (order == null || state.isSending) state to emptyList()
            else state.copy(isSending = true, notice = null) to
                listOf(Effect.Run("send") { Message.Answered(send(order)) })
        }
        Action.CANCEL -> (if (state.isSending) state else State()) to emptyList()
        is Message.Answered -> when (event.answer) {
            Answer.ACCEPTED -> State(notice = Notice.SENT)
            Answer.REJECTED -> state.copy(isSending = false, notice = Notice.REJECTED)
            Answer.NONE -> state.copy(isSending = false, notice = Notice.UNKNOWN)
        } to emptyList()
    }
}
