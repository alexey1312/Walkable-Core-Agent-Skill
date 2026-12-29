/// The state of the screen and of the things around it: the requests and the server.
/// `update` is the real one. Only the answers of the opaque effects are written by hand.
public struct World: Hashable {
    public struct Request: Hashable {
        /// The server took the order. The app does not know it yet.
        public var isAccepted = false
        /// The app still waits. A cancel ends the wait, and it does not stop the server.
        public var isHeard = true
    }

    public var state = State()
    public var requests: [Request] = []
    /// The app got an answer, or gave up, and did not tell the person about an accepted order.
    public var isSilent = false
    /// An answer to an old request changed the screen of a different order.
    public var isMixedUp = false

    public init() {}
}

public struct CheckoutWalk {
    public var checkout: Checkout
    /// Set this to true when the runtime can deliver the answer of a cancelled effect.
    public var deliversLateAnswers: Bool

    public init(_ version: Checkout.Version, deliversLateAnswers: Bool = false) {
        checkout = Checkout(version)
        self.deliversLateAnswers = deliversLateAnswers
    }

    public static let noLostOrder = "no order is lost"
    public static let oneRequest = "one request at a time"
    public static let noMixUp = "a late answer changes nothing"

    public func walker(only rule: String? = nil) -> Walker<World> {
        let rules: [(name: String, holds: (World) -> Bool)] = [
            (Self.noLostOrder, { !$0.isSilent && !$0.requests.contains { $0.isAccepted && !$0.isHeard } }),
            (Self.oneRequest, { $0.requests.filter(\.isHeard).count <= 1 }),
            (Self.noMixUp, { !$0.isMixedUp }),
        ]
        return Walker(
            moves: moves,
            rules: rules.filter { rule == nil || $0.name == rule },
            goals: [
                ("an order is sent", { $0.state.notice == .sent }),
                ("the person sees the warning", { $0.state.notice == .unknown }),
            ]
        )
    }

    /// Each thing that can happen now. The order decides between traces of the same length.
    public func moves(_ world: World) -> [(label: String, node: World)] {
        var result: [(label: String, node: World)] = []
        for index in world.requests.indices where !world.requests[index].isAccepted {
            var next = world
            next.requests[index].isAccepted = true
            result.append(("server accepts", next))
        }
        for (index, request) in world.requests.enumerated() where request.isHeard || deliversLateAnswers {
            // The answer must agree with the server, but a lost connection is always possible.
            for answer in [request.isAccepted ? Answer.accepted : .rejected, .none] {
                var next = world
                next.requests.remove(at: index)
                apply(.message(.answer(answer)), to: &next)
                if request.isHeard {
                    let told = next.state.notice == .sent || next.state.notice == .unknown
                    next.isSilent = next.isSilent || (request.isAccepted && !told)
                } else {
                    next.isMixedUp = next.isMixedUp || next.state != world.state
                }
                result.append(("\(request.isHeard ? "answer" : "late answer"): \(answer.rawValue)", next))
            }
        }
        let events: [(String, Event)] = Order.allCases.map { ("open \($0.rawValue)", .message(.open($0))) }
            + [("confirm", .action(.confirm)), ("cancel", .action(.cancel))]
        for (label, event) in events {
            var next = world
            apply(event, to: &next)
            result.append((label, next))
        }
        return result
    }

    /// Calls the real `update` and notes the effects by their identifiers.
    private func apply(_ event: Event, to world: inout World) {
        for effect in checkout.update(&world.state, event) {
            switch effect {
            case .run: world.requests.append(World.Request())
            case .cancel:
                for index in world.requests.indices {
                    world.requests[index].isHeard = false
                }
            }
        }
    }
}
