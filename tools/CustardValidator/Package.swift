// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "CustardValidator",
    platforms: [.macOS(.v13)],
    dependencies: [
        .package(url: "https://github.com/azooKey/CustardKit.git", revision: "7bddc14eb3f8f0145c6f3a4fea20cf394f8104e8")
    ],
    targets: [
        .executableTarget(
            name: "custard-validate",
            dependencies: [.product(name: "CustardKit", package: "CustardKit")],
            path: "Sources/custard-validate"
        )
    ]
)
