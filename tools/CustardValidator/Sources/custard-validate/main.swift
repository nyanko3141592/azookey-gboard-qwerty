import Foundation
#if canImport(CustardKit)
import CustardKit
#endif

// custard-validate: decode azooKey custard JSON files with CustardKit's own
// Codable types (Custard / [Custard]) - the closest-to-official decode check,
// since CustardKit CI is just `swift build` + `swift test` on these types.
// Usage: custard-validate <file.json> [more.json ...]
// A file whose top level is a JSON array is decoded as [Custard],
// otherwise as a single Custard. Exit 1 if any file fails.

var failures = 0
let args = Array(CommandLine.arguments.dropFirst())
if args.isEmpty {
    FileHandle.standardError.write("usage: custard-validate <file.json> [...]\n".data(using: .utf8)!)
    exit(2)
}
for path in args {
    let url = URL(fileURLWithPath: path)
    do {
        let data = try Data(contentsOf: url)
        let trimmed = data.drop(while: { $0 == 0x20 || $0 == 0x0A || $0 == 0x0D || $0 == 0x09 })
        let decoder = JSONDecoder()
        if trimmed.first == 0x5B { // '['
            let custards = try decoder.decode([Custard].self, from: data)
            for c in custards {
                print("PASS \(path) [array element] identifier=\(c.identifier) display_name=\(c.metadata.display_name) keys=\(c.interface.keys.count)")
            }
        } else {
            let c = try decoder.decode(Custard.self, from: data)
            print("PASS \(path) identifier=\(c.identifier) display_name=\(c.metadata.display_name) keys=\(c.interface.keys.count)")
        }
    } catch {
        failures += 1
        print("FAIL \(path): \(error)")
    }
}
if failures > 0 {
    print("SUMMARY: \(failures) file(s) FAILED")
    exit(1)
}
print("SUMMARY: ALL PASS")
