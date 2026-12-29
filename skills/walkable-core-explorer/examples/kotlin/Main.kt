import kotlin.system.exitProcess

private var failures = 0

private fun expect(name: String, actual: Any?, expected: Any?) {
    val isEqual = actual == expected
    if (!isEqual) failures++
    println("${if (isEqual) "pass" else "FAIL"}  $name${if (isEqual) "" else "\n      expected $expected\n      actual   $actual"}")
}

private fun tests() {
    val buggy = CheckoutWalk(Version.BUGGY).walk()
    expect("the walk finds the lost order in the buggy version", buggy.rule, NO_LOST_ORDER)
    expect("the trace is the shortest", buggy.trace, listOf("open A", "confirm", "server accepts", "open B"))
    for (late in listOf(false, true)) {
        val fixed = CheckoutWalk(Version.FIXED, deliversLateAnswers = late).walk()
        expect("the fixed version keeps all rules, late answers: $late", fixed.trace, emptyList<String>())
        expect("the walk is complete", fixed.isComplete, true)
        expect("the walk reaches all goals", fixed.missedGoals, emptyList<String>())
    }
    expect(
        "a late answer changes the screen of a different order",
        CheckoutWalk(Version.BUGGY, deliversLateAnswers = true).walk(only = NO_MIX_UP).trace,
        listOf("open A", "confirm", "open B", "late answer: rejected"),
    )
    // The trace of the walk as a usual test. It stays in the project after the fix.
    val checkout = Checkout(Version.FIXED)
    val events = listOf(Message.Open(Order.A), Action.CONFIRM, Message.Open(Order.B))
    val state = events.fold(State()) { state, event -> checkout.update(state, event).first }
    expect("a new order does not replace an order that the app sends", state, State(Order.A, isSending = true))
}

/** Usage: test | buggy | fixed */
fun main(arguments: Array<String>) {
    if (arguments.firstOrNull() == "test") {
        tests()
        exitProcess(if (failures == 0) 0 else 1)
    }
    val report = CheckoutWalk(if (arguments.firstOrNull() == "fixed") Version.FIXED else Version.BUGGY).walk()
    val rule = report.rule?.let { "\"$it\"" }
    val trace = report.trace.joinToString(", ") { "\"$it\"" }
    println("{\"states\": ${report.nodes}, \"complete\": ${report.isComplete}, \"rule\": $rule, \"trace\": [$trace]}")
}
