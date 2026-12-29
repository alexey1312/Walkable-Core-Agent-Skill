data class Request(
    /** The server took the order. The app does not know it yet. */
    val isAccepted: Boolean = false,
    /** The app still waits. A cancel ends the wait, and it does not stop the server. */
    val isHeard: Boolean = true,
)

/**
 * The state of the screen and of the things around it: the requests and the server.
 * `update` is the real one. Only the answers of the opaque effects are written by hand.
 */
data class World(
    val state: State = State(),
    val requests: List<Request> = emptyList(),
    /** The app got an answer, or gave up, and did not tell the person about an accepted order. */
    val isSilent: Boolean = false,
    /** An answer to an old request changed the screen of a different order. */
    val isMixedUp: Boolean = false,
)

const val NO_LOST_ORDER = "no order is lost"
const val ONE_REQUEST = "one request at a time"
const val NO_MIX_UP = "a late answer changes nothing"

/** Set `deliversLateAnswers` when the runtime can deliver the answer of a cancelled effect. */
class CheckoutWalk(version: Version, private val deliversLateAnswers: Boolean = false) {
    private val checkout = Checkout(version)

    private val rules = mapOf<String, (World) -> Boolean>(
        NO_LOST_ORDER to { !it.isSilent && it.requests.none { request -> request.isAccepted && !request.isHeard } },
        ONE_REQUEST to { it.requests.count(Request::isHeard) <= 1 },
        NO_MIX_UP to { !it.isMixedUp },
    )

    fun walk(only: String? = null): Report<World> = Walker(
        moves = ::moves,
        rules = rules.filterKeys { only == null || it == only },
        goals = mapOf(
            "an order is sent" to { it.state.notice == Notice.SENT },
            "the person sees the warning" to { it.state.notice == Notice.UNKNOWN },
        ),
    ).walk(World())

    /** Each thing that can happen now. The order decides between traces of the same length. */
    private fun moves(world: World): List<Pair<String, World>> = buildList {
        world.requests.forEachIndexed { index, request ->
            if (!request.isAccepted) {
                val requests = world.requests.toMutableList().also { it[index] = request.copy(isAccepted = true) }
                add("server accepts" to world.copy(requests = requests.toList()))
            }
        }
        world.requests.forEachIndexed { index, request ->
            if (!request.isHeard && !deliversLateAnswers) return@forEachIndexed
            // The answer must agree with the server, but a lost connection is always possible.
            for (answer in listOf(if (request.isAccepted) Answer.ACCEPTED else Answer.REJECTED, Answer.NONE)) {
                val rest = world.copy(requests = world.requests.filterIndexed { at, _ -> at != index })
                val next = apply(rest, Message.Answered(answer))
                if (request.isHeard) {
                    val told = next.state.notice == Notice.SENT || next.state.notice == Notice.UNKNOWN
                    add("answer: ${answer.label}" to
                        next.copy(isSilent = next.isSilent || (request.isAccepted && !told)))
                } else {
                    add("late answer: ${answer.label}" to
                        next.copy(isMixedUp = next.isMixedUp || next.state != world.state))
                }
            }
        }
        for (order in Order.entries) add("open $order" to apply(world, Message.Open(order)))
        add("confirm" to apply(world, Action.CONFIRM))
        add("cancel" to apply(world, Action.CANCEL))
    }

    /** Calls the real `update` and notes the effects by their identifiers. */
    private fun apply(world: World, event: Event): World {
        val (state, effects) = checkout.update(world.state, event)
        val requests = effects.fold(world.requests) { requests, effect ->
            when (effect) {
                is Effect.Run -> requests + Request()
                is Effect.Cancel -> requests.map { it.copy(isHeard = false) }
            }
        }
        return world.copy(state = state, requests = requests)
    }
}
