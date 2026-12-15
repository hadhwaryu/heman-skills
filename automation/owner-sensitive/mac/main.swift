import AppKit
import CryptoKit
import LocalAuthentication
import Security

let tag = Data("heman.owner-sensitive-v1.signing".utf8)
let lookup: [CFString: Any] = [
    kSecClass: kSecClassKey, kSecAttrKeyClass: kSecAttrKeyClassPrivate,
    kSecAttrKeyType: kSecAttrKeyTypeECSECPrimeRandom, kSecAttrApplicationTag: tag,
    kSecAttrTokenID: kSecAttrTokenIDSecureEnclave, kSecUseDataProtectionKeychain: true
]

func enroll() throws -> SecKey {
    guard SecItemCopyMatching(lookup as CFDictionary, nil) == errSecItemNotFound,
          let acl = SecAccessControlCreateWithFlags(nil, kSecAttrAccessibleWhenUnlockedThisDeviceOnly,
                                                    [.userPresence, .privateKeyUsage], nil)
    else { throw Denied.invalid }
    let attributes: [CFString: Any] = [
        kSecAttrKeyType: kSecAttrKeyTypeECSECPrimeRandom, kSecAttrKeySizeInBits: 256,
        kSecAttrTokenID: kSecAttrTokenIDSecureEnclave, kSecUseDataProtectionKeychain: true,
        kSecPrivateKeyAttrs: [kSecAttrIsPermanent: true, kSecAttrApplicationTag: tag,
                              kSecAttrAccessControl: acl] as [CFString: Any]
    ]
    guard let key = SecKeyCreateRandomKey(attributes as CFDictionary, nil) else { throw Denied.invalid }
    return key
}

func existing(_ context: LAContext) throws -> SecKey {
    var query = lookup
    query[kSecUseAuthenticationContext] = context
    query[kSecReturnRef] = true
    var value: CFTypeRef?
    guard SecItemCopyMatching(query as CFDictionary, &value) == errSecSuccess,
          let value, CFGetTypeID(value) == SecKeyGetTypeID() else { throw Denied.invalid }
    return value as! SecKey
}

func point(_ key: SecKey) throws -> Data {
    guard let publicKey = SecKeyCopyPublicKey(key),
          let data = SecKeyCopyExternalRepresentation(publicKey, nil) else { throw Denied.invalid }
    return try P256.Signing.PublicKey(x963Representation: data as Data).x963Representation
}

func review(_ approval: Approval, digest: String) -> Bool {
    let app = NSApplication.shared
    app.setActivationPolicy(.accessory)
    app.activate(ignoringOtherApps: true)
    let alert = NSAlert()
    alert.messageText = "Authorize protected delivery to \(approval.repository) on main?"
    alert.informativeText = """
    Review the complete task and file list below. This allows publication, corrections and protected merge.
    Expires \(approval.expiry.formatted(date: .abbreviated, time: .standard))
    Proposal ID \(digest)
    """
    let scroll = NSScrollView(frame: NSRect(x: 0, y: 0, width: 540, height: 300))
    scroll.hasVerticalScroller = true
    let text = NSTextView(frame: NSRect(origin: .zero, size: scroll.contentSize))
    text.isEditable = false
    text.isVerticallyResizable = true
    text.textContainer?.widthTracksTextView = true
    text.font = .monospacedSystemFont(ofSize: 13, weight: .regular)
    text.string = String(decoding: approval.input, as: UTF8.self)
    scroll.documentView = text
    alert.accessoryView = scroll
    alert.addButton(withTitle: "Cancel")
    alert.addButton(withTitle: "Authenticate to sign")
    return alert.runModal() == .alertSecondButtonReturn
}

func run() throws -> Data {
    guard CommandLine.arguments.count == 2 else { throw Denied.invalid }
    let context = LAContext()
    defer { context.invalidate() }
    context.touchIDAuthenticationAllowableReuseDuration = 0
    switch CommandLine.arguments[1] {
    case "enroll": return try SSH.owner(point(enroll()))
    case "public": return try SSH.owner(point(existing(context)))
    case "sign":
        var input = Data()
        while input.count <= 16384 {
            let chunk = try FileHandle.standardInput.read(upToCount: 16385 - input.count)
            guard let chunk, !chunk.isEmpty else { break }
            input.append(chunk)
        }
        let task = try Approval(input)
        let digest = SHA256.hash(data: input).prefix(8).map { String(format: "%02x", $0) }.joined()
        return try task.approve(review: { review(task, digest: digest) }) { bytes in
            context.localizedReason = "Sign \(digest) for \(task.repository) protected merge"
            let key = try existing(context)
            return try SSH.signature(bytes, point: point(key)) { message in
                guard let der = SecKeyCreateSignature(key, .ecdsaSignatureMessageX962SHA256,
                                                      message as CFData, nil) else { throw Denied.invalid }
                return try P256.Signing.ECDSASignature(derRepresentation: der as Data).rawRepresentation
            }
        }
    default: throw Denied.invalid
    }
}

do {
    try FileHandle.standardOutput.write(contentsOf: run())
} catch {
    FileHandle.standardError.write(Data("Owner approval unavailable or cancelled.\n".utf8))
    exit(1)
}
