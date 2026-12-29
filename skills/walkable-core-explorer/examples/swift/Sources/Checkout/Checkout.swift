/// The screen that sends one order. This file is the code under test, not a model of it.
public enum Order: String, Hashable, Sendable, CaseIterable {
    case a = "A", b = "B"
}

/// What the app knows after a request.
public enum Answer: String, Hashable, Sendable, CaseIterable {
    case accepted, rejected
    /// No connection or a timeout. The server can have the order.
    case none = "no answer"
}

public struct State: Hashable, Sendable {
    public enum Notice: Hashable, Sendable {
        case sent, rejected
        /// The app warns the person: the server can have the order.
        case unknown
    }

    public var order: Order?
    public var isSending = false
    public var notice: Notice?

    public init() {}
}

/// What a person does.
public enum Action: Hashable, Sendable {
    case confirm, cancel
}

/// What the app receives: an answer, or a request from a different screen or a link.
public enum Message: Hashable, Sendable {
    case open(Order)
    case answer(Answer)
}

public enum Event: Hashable, Sendable {
    case action(Action)
    case message(Message)
}

/// Work that the runtime does after the state change. The closure is opaque: a test sees only the identifier.
public enum Effect: Sendable {
    case run(id: String, work: @Sendable () async -> Message)
    case cancel(id: String)
}

public struct Checkout: Sendable {
    public enum Version: String, Sendable {
        case buggy, fixed
    }

    let version: Version
    let send: @Sendable (Order) async -> Answer

    public init(_ version: Version, send: @escaping @Sendable (Order) async -> Answer = { _ in .none }) {
        self.version = version
        self.send = send
    }

    /// The only function that changes the state.
    public func update(_ state: inout State, _ event: Event) -> [Effect] {
        switch event {
        case let .message(.open(order)):
            guard state.order != order else { return [] }
            // The server can have the order already. A cancel stops only the wait for the answer.
            if version == .fixed, state.isSending { return [] }
            state = State()
            state.order = order
            return [.cancel(id: "send")]
        case .action(.confirm):
            guard let order = state.order, !state.isSending else { return [] }
            state.isSending = true
            state.notice = nil
            return [.run(id: "send") { [send] in await .answer(send(order)) }]
        case .action(.cancel):
            guard !state.isSending else { return [] }
            state = State()
        case .message(.answer(.accepted)):
            state = State()
            state.notice = .sent
        case .message(.answer(.rejected)):
            state.isSending = false
            state.notice = .rejected
        case .message(.answer(.none)):
            state.isSending = false
            state.notice = .unknown
        }
        return []
    }
}
