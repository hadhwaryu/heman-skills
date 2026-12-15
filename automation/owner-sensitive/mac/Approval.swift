import CryptoKit
import Foundation

enum Denied: Error { case invalid }

// Only the fixed P-256 SSHSIG format accepted by the owner workflow.
enum SSH {
    private static let algorithm = "ecdsa-sha2-nistp256"
    private static let namespace = "heman-sensitive-v1"
    private static let magic = Data("SSHSIG".utf8)

    private static func number(_ n: Int) -> Data {
        withUnsafeBytes(of: UInt32(n).bigEndian) { Data($0) }
    }

    private static func field(_ data: Data) -> Data { number(data.count) + data }
    private static func field(_ text: String) -> Data { field(Data(text.utf8)) }

    private static func integer(_ bytes: Data) -> Data {
        let magnitude = bytes.drop(while: { $0 == 0 })
        let prefix = (magnitude.first ?? 0) >= 128 ? Data([0]) : Data()
        return field(prefix + magnitude)
    }

    private static func publicBlob(_ point: Data) -> Data {
        field(algorithm) + field("nistp256") + field(point)
    }

    static func owner(_ point: Data) -> Data {
        let key = publicBlob(point).base64EncodedString()
        return Data("hadhwaryu namespaces=\"\(namespace)\" \(algorithm) \(key)\n".utf8)
    }

    static func signature(_ input: Data, point: Data, sign: (Data) throws -> Data) throws -> Data {
        let key = try P256.Signing.PublicKey(x963Representation: point)
        let header = field(namespace) + field("") + field("sha256")
        let message = magic + header + field(Data(SHA256.hash(data: input)))
        let raw = try sign(message)
        let signature = try P256.Signing.ECDSASignature(rawRepresentation: raw)
        guard key.isValidSignature(signature, for: message) else { throw Denied.invalid }
        let pair = integer(raw.prefix(32)) + integer(raw.suffix(32))
        let blob = magic + number(1) + field(publicBlob(point)) + header
            + field(field(algorithm) + field(pair))
        let body = blob.base64EncodedString(options: [.lineLength64Characters, .endLineWithLineFeed])
        return Data("-----BEGIN SSH SIGNATURE-----\n\(body)\n-----END SSH SIGNATURE-----\n".utf8)
    }
}

struct Approval {
    private struct Proposal: Codable {
        let base_branch, base_commit, mode, repository, scope, session: String
        let eligible_merge: Bool
        let expires_at, issued_at: Int
        let operations, paths: [String]
    }

    let input: Data
    let repository: String
    let expiry: Date
    private let issued: Date

    init(_ data: Data) throws {
        guard (1...16384).contains(data.count) else { throw Denied.invalid }
        let p = try JSONDecoder().decode(Proposal.self, from: data)
        // Round-trip the operator's sorted ASCII JSON. Reject duplicate keys,
        // unknown fields, noncanonical escapes and misleading display controls.
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes, .prettyPrinted]
        // Foundation inserts a space before each key's colon. Match Python's
        // indent=2 output only at top-level field names, never inside values.
        let formatted = String(decoding: try encoder.encode(p), as: UTF8.self)
        let expected = formatted.replacingOccurrences(
            of: #"(?m)^(  "[a-z_]+") : "#, with: "$1: ", options: .regularExpression
        ) + "\n"
        let repos = ["claimiq", "engineering-portfolio", "heman-whisper", "hisaab-ai", "streamops-ai"]
        let prefix = "owner-sensitive-v1 "
        guard Data(expected.utf8) == data,
              repos.contains(where: { p.repository == "hadhwaryu/" + $0 }),
              p.base_branch == "main", p.mode == "autonomous", p.eligible_merge,
              p.operations == ["merge-request", "publish", "remediate"],
              p.base_commit.range(of: #"\A[a-f0-9]{40}\z"#, options: .regularExpression) != nil,
              p.session.range(of: #"\A[a-f0-9]{32}\z"#, options: .regularExpression) != nil,
              p.scope.hasPrefix(prefix), p.scope.utf8.count <= 4000,
              p.scope.utf8.allSatisfy({ (32...126).contains($0) }),
              p.scope.dropFirst(prefix.count).contains(where: { $0 != " " }),
              p.issued_at > 0, p.expires_at > p.issued_at, p.expires_at - p.issued_at <= 86400,
              (1...32).contains(p.paths.count), Set(p.paths).count == p.paths.count
        else { throw Denied.invalid }
        for path in p.paths {
            let pattern = #"\A[A-Za-z0-9_-][A-Za-z0-9_.-]*(/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\z"#
            let excluded = #"policy|operator|approval|workflow|\.env|credential|secret|deploy|signing|migration|infra|AGENTS\.md"#
            guard path.utf8.count <= 220, !path.contains(".."),
                  path.range(of: pattern, options: .regularExpression) != nil,
                  path.range(of: excluded, options: [.regularExpression, .caseInsensitive]) == nil
            else { throw Denied.invalid }
        }
        input = data
        repository = p.repository
        issued = Date(timeIntervalSince1970: Double(p.issued_at))
        expiry = Date(timeIntervalSince1970: Double(p.expires_at))
        try check(Date())
    }

    private func check(_ date: Date) throws {
        guard issued <= date, date < expiry else { throw Denied.invalid }
    }

    func approve(review: () -> Bool, now: () -> Date = Date.init,
                 sign: (Data) throws -> Data) throws -> Data {
        try check(now())
        guard review() else { throw Denied.invalid }
        try check(now())
        let result = try sign(input)
        try check(now())
        return result
    }
}
