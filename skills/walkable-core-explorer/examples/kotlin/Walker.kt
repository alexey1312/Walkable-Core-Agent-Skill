data class Report<Node>(
    val nodes: Int,
    val depth: Int,
    /** The rule that failed, or null. */
    val rule: String? = null,
    /** The labels of the moves from the start to the violation. */
    val trace: List<String> = emptyList(),
    /** The node after each move of the trace. */
    val path: List<Node> = emptyList(),
    /** The goals that no node reached. A rule about a thing that never happens proves nothing. */
    val missedGoals: List<String> = emptyList(),
    /** false when the walk stopped at the limit. Then "no violation" is not a result. */
    val isComplete: Boolean = false,
)

/**
 * Visits each node that the moves can reach, the nearest nodes first.
 * Thus the first violation has the shortest trace. Copy this file into the tests of a project.
 * A node must be a data class: the walk compares nodes with `equals`.
 */
class Walker<Node>(
    private val moves: (Node) -> List<Pair<String, Node>>,
    private val rules: Map<String, (Node) -> Boolean>,
    private val goals: Map<String, (Node) -> Boolean> = emptyMap(),
    private val limit: Int = 100_000,
) {
    private class Step(val parent: Int, val label: String)

    fun walk(start: Node): Report<Node> {
        val nodes = mutableListOf(start)
        val seen = hashSetOf(start)
        val origin = mutableListOf<Step?>(null)
        val depths = mutableListOf(0)
        val open = goals.toMutableMap()

        fun report(isComplete: Boolean = false) =
            Report<Node>(nodes.size, depths.max(), missedGoals = open.keys.toList(), isComplete = isComplete)

        fun violation(index: Int): Report<Node>? {
            val node = nodes[index]
            open.values.removeAll { it(node) }
            val broken = rules.entries.firstOrNull { !it.value(node) } ?: return null
            val trace = ArrayDeque<String>()
            val path = ArrayDeque<Node>()
            var current = index
            while (true) {
                val step = origin[current] ?: break
                trace.addFirst(step.label)
                path.addFirst(nodes[current])
                current = step.parent
            }
            return report().copy(rule = broken.key, trace = trace.toList(), path = path.toList())
        }

        violation(0)?.let { return it }
        var next = 0
        while (next < nodes.size) {
            for ((label, node) in moves(nodes[next])) {
                if (node in seen) continue
                if (nodes.size >= limit) return report()
                seen += node
                nodes += node
                origin += Step(next, label)
                depths += depths[next] + 1
                violation(nodes.lastIndex)?.let { return it }
            }
            next++
        }
        return report(isComplete = true)
    }
}
