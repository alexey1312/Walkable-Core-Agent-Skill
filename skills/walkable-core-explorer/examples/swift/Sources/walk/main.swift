import Checkout

// Usage: walk buggy|fixed
let version = CommandLine.arguments.dropFirst().first.flatMap(Checkout.Version.init) ?? .buggy
let report = CheckoutWalk(version).walker().walk(from: World())
let trace = report.trace.map { "\"\($0)\"" }.joined(separator: ", ")
let rule = report.rule.map { "\"\($0)\"" } ?? "null"
print("{\"states\": \(report.nodes), \"complete\": \(report.isComplete), \"rule\": \(rule), \"trace\": [\(trace)]}")
