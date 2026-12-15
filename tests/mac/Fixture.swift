import Foundation
import CryptoKit

@main
struct Fixture {
    static func main() {
        do {
            let input = FileHandle.standardInput.readDataToEndOfFile()
            let task = try Approval(input)
            let key = P256.Signing.PrivateKey()
            let point = key.publicKey.x963Representation
            var calls = 0
            func sign(_ bytes: Data) throws -> Data {
                calls += 1
                return try SSH.signature(bytes, point: point) { message in
                    try key.signature(for: message).rawRepresentation
                }
            }
            do {
                _ = try task.approve(review: { false }, sign: sign)
                fatalError("cancel accepted")
            } catch { precondition(calls == 0) }
            do {
                _ = try task.approve(review: { true }, sign: { _ in throw Denied.invalid })
                fatalError("failed authentication accepted")
            } catch {}
            var now = Date()
            do {
                _ = try task.approve(review: { now = .distantFuture; return true },
                                     now: { now }, sign: sign)
                fatalError("expired review accepted")
            } catch { precondition(calls == 0) }
            now = Date()
            do {
                _ = try task.approve(review: { true }, now: { now }, sign: {
                    now = .distantFuture
                    return try sign($0)
                })
                fatalError("expired signature accepted")
            } catch { precondition(calls == 1) }
            let result = try task.approve(review: { true }, sign: sign)
            precondition(calls == 2)
            try result.write(to: URL(fileURLWithPath: "signature"))
            try SSH.owner(point).write(to: URL(fileURLWithPath: "owners"))
        } catch { exit(1) }
    }
}
