import Checkout
import Testing

@Test("The walk finds the lost order in the buggy version")
func findsTheBug() {
    let report = CheckoutWalk(.buggy).walker().walk(from: World())
    #expect(report.rule == CheckoutWalk.noLostOrder)
    #expect(report.trace == ["open A", "confirm", "server accepts", "open B"])
}

@Test("The fixed version keeps all rules in all states")
func fixed() {
    for deliversLateAnswers in [false, true] {
        let walk = CheckoutWalk(.fixed, deliversLateAnswers: deliversLateAnswers)
        let report = walk.walker().walk(from: World())
        #expect(report.rule == nil, "\(report.trace)")
        #expect(report.isComplete)
        #expect(report.missedGoals == [])
    }
}

@Test("A late answer changes the screen of a different order when the runtime delivers it")
func lateAnswer() {
    let walk = CheckoutWalk(.buggy, deliversLateAnswers: true)
    let report = walk.walker(only: CheckoutWalk.noMixUp).walk(from: World())
    #expect(report.trace == ["open A", "confirm", "open B", "late answer: rejected"])
}

/// The trace of the walk as a usual test. It stays in the project after the fix.
@Test("A new order does not replace an order that the app sends")
func replay() {
    var state = State()
    let checkout = Checkout(.fixed)
    _ = checkout.update(&state, .message(.open(.a)))
    _ = checkout.update(&state, .action(.confirm))
    _ = checkout.update(&state, .message(.open(.b)))
    #expect(state.order == .a)
    #expect(state.isSending)
}
