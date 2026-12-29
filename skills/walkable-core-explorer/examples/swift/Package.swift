// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "checkout-walk",
    products: [.executable(name: "walk", targets: ["walk"])],
    targets: [
        .target(name: "Checkout"),
        .executableTarget(name: "walk", dependencies: ["Checkout"]),
        .testTarget(name: "CheckoutTests", dependencies: ["Checkout"]),
    ]
)
